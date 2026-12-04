# SPDX-License-Identifier: GPL-2.0-or-later
"""Local settings screen for the emulator-owned data modem process."""
import configparser
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
import webbrowser

from serial_ports import check_access, discover

PROFILES = {"oem": "coinline.ini", "graphical": "coinline-graphical.ini"}


class SettingsError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


@contextmanager
def edit_lock(root, profile):
    folder = root / "data" / profile
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "session.lock").open("a+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise SettingsError("This emulator profile is running. Stop it before changing or checking its modem.", 409) from error
        yield


def running(root, profile):
    file = root / "data" / profile / "session.lock"
    if not file.exists():
        return False
    try:
        with edit_lock(root, profile):
            return False
    except SettingsError:
        return True


def replace_section(raw, mode, config):
    text = raw.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    section = f"[modem]{newline}mode = {mode}{newline}config = {config}{newline}"
    pattern = re.compile(r"(?im)^\[modem\][^\r\n]*\r?\n.*?(?=^\[|\Z)", re.DOTALL)
    if pattern.search(text):
        text = pattern.sub(lambda _: section + newline, text, count=1)
    else:
        text = text.rstrip("\r\n") + newline + newline + section
    return (b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + text.encode("utf-8")


class ModemSettings:
    def __init__(self, root, port_source=discover, access_check=check_access):
        self.root = Path(root)
        self.port_source = port_source
        self.access_check = access_check

    def snapshot(self, profile):
        if profile not in PROFILES:
            raise SettingsError("Unknown emulator profile")
        path = self.root / PROFILES[profile]
        raw = path.read_bytes() if path.is_file() else b""
        ini = configparser.ConfigParser(interpolation=None)
        ini.read_string(raw.decode("utf-8-sig"))
        mode = ini.get("modem", "mode", fallback="tcp").strip()
        name = ini.get("modem", "config", fallback="").strip()
        config_raw = (self.root / name).read_bytes() if name else b""
        value = json.loads(config_raw) if config_raw else {}
        return raw, mode, value, hashlib.sha256(raw + b"\0" + config_raw).hexdigest()

    def state(self, profile):
        _, mode, value, revision = self.snapshot(profile)
        ports = self.port_source()
        device = value.get("serial_device", "")
        selected = next((p for p in ports["ports"] if p["device"] == device), None)
        return {"profile": profile, "mode": mode, "revision": revision, "settings": value,
                "discovery": ports, "selected_status": selected["status"] if selected else
                ("unavailable" if device and ports["status"] == "ok" else "not_selected"),
                "running": running(self.root, profile), "last_call": self.latest_call(profile),
                "apply": "Next launch only; no live modem is changed."}

    def latest_call(self, profile):
        files = sorted((self.root / "data" / profile / "logs").glob("*/modem-calls.jsonl"))
        if not files:
            return None
        try:
            with files[-1].open("rb") as stream:
                stream.seek(0, 2)
                stream.seek(max(0, stream.tell() - 65536))
                report = json.loads(stream.read().splitlines()[-1])
            return {"device": report.get("backend_observations", {}).get("serial_device"),
                    "close_cause": report.get("close_cause"), "ended_at": report.get("ended_at"),
                    "message": report.get("message")}
        except (OSError, ValueError, IndexError):
            return {"message": "The latest call report could not be read."}

    def serial_value(self, body, ports):
        from modem_serial import validate_settings
        from modem_bridge import deadline
        device = body.get("serial_device")
        found = next((p for p in ports["ports"] if p["device"] == device), None)
        if ports["status"] != "ok":
            raise SettingsError(ports.get("message", "Serial discovery is unavailable"), 409)
        if found is None:
            raise SettingsError("The selected port is unavailable on the data-process host. Refresh the list.", 409)
        if found["status"] == "permission_denied":
            raise SettingsError("The data process does not have permission to use this port.", 403)
        routes = {"ncc": body.get("ncc_number", "")}
        if body.get("code_number"):
            routes["code"] = body["code_number"]
        value = {"backend": "serial-at", "serial_device": device,
            "serial_baud": body.get("serial_baud"), "rtscts": body.get("rtscts"),
            "dial_numbers": routes, "serial_init": body.get("serial_init"),
            "connect_seconds": deadline(body.get("connect_seconds"), "connect_seconds", 120),
            "session_seconds": deadline(body.get("session_seconds"), "session_seconds"),
            "fixture_pty": found.get("fixture_pty") is True,
            "carrier_policy": "connect-result-fixture" if found.get("fixture_pty") else "dcd"}
        validate_settings(value)
        if value["connect_seconds"] >= value["session_seconds"]:
            raise SettingsError("Session deadline must be longer than the connect deadline")
        return value

    def save(self, profile, body):
        if profile not in PROFILES or not isinstance(body, dict):
            raise SettingsError("Invalid settings request")
        with edit_lock(self.root, profile):
            raw, current_mode, _, revision = self.snapshot(profile)
            if body.get("revision") != revision:
                raise SettingsError("Settings changed since this screen was loaded. Reload before saving.", 409)
            mode = body.get("mode")
            if mode == "sip-minimodem" and current_mode == mode:
                raise SettingsError("SIP settings remain unchanged. This screen edits serial settings only.")
            if mode not in ("tcp", "serial-at"):
                raise SettingsError("Choose a supported data modem mode")
            config = ""
            if mode == "serial-at":
                value = self.serial_value(body, self.port_source())
                folder = self.root / "modem"
                folder.mkdir(exist_ok=True)
                file = folder / f"{profile}-serial-{secrets.token_hex(8)}.json"
                with file.open("x", encoding="utf-8") as stream:
                    json.dump(value, stream, indent=2)
                file.chmod(0o600)
                config = file.relative_to(self.root).as_posix()
            path = self.root / PROFILES[profile]
            updated = replace_section(raw, mode, config)
            if raw:
                backup = path.with_name(path.name + ".before-modem-" + secrets.token_hex(8))
                with backup.open("xb") as stream:
                    stream.write(raw)
                backup.chmod(0o600)
            with tempfile.NamedTemporaryFile(prefix=path.name + ".new-", dir=self.root, delete=False) as stream:
                stream.write(updated)
                temporary = Path(stream.name)
            os.replace(temporary, path)
        return self.state(profile)

    def probe(self, profile, body):
        with edit_lock(self.root, profile):
            value = self.serial_value(body, self.port_source())
            return self.access_check(value["serial_device"], value["serial_baud"], value["rtscts"])


def server_for(settings, profile="oem", port=0):
    if profile not in PROFILES:
        raise ValueError("Unknown emulator profile")
    token = secrets.token_urlsafe(24)
    prefix = "/" + token + "/"
    page = Path(__file__).with_name("modem_settings.html").read_bytes().replace(b"__INITIAL_PROFILE__", json.dumps(profile).encode())

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, value, content_type="application/json"):
            raw = value if isinstance(value, bytes) else json.dumps(value).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; connect-src 'self'")
            self.end_headers()
            self.wfile.write(raw)

        def route(self):
            if not self.path.startswith(prefix):
                raise SettingsError("Not found", 404)
            route = self.path[len(prefix):]
            if not route:
                return "", profile
            parts = route.split("/")
            if len(parts) != 2 or parts[0] != "api" or parts[1] not in PROFILES:
                raise SettingsError("Not found", 404)
            return "api", parts[1]

        def do_GET(self):
            try:
                if self.path == "/favicon.ico":
                    self.reply(204, b"", "image/x-icon")
                    return
                kind, selected = self.route()
                self.reply(200, page, "text/html; charset=utf-8") if not kind else self.reply(200, settings.state(selected))
            except Exception as error:
                self.reply(getattr(error, "status", 400), {"error": str(error)})

        def do_POST(self):
            try:
                kind, selected = self.route()
                expected = "http://127.0.0.1:" + str(self.server.server_port)
                if not kind or self.headers.get("Origin") != expected or self.headers.get("X-Modem-Settings") != token:
                    raise SettingsError("Invalid settings origin", 403)
                length = int(self.headers.get("Content-Length", "0"))
                if self.headers.get("Content-Type") != "application/json" or not 0 < length <= 32768:
                    raise SettingsError("Invalid settings body")
                body = json.loads(self.rfile.read(length))
                if body.get("action") == "close":
                    self.reply(200, {"closed": True})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                elif body.get("action") == "probe":
                    self.reply(200, settings.probe(selected, body))
                else:
                    self.reply(200, settings.save(selected, body))
            except Exception as error:
                self.reply(getattr(error, "status", 400), {"error": str(error)})

    server = HTTPServer(("127.0.0.1", port), Handler)
    return server, f"http://127.0.0.1:{server.server_port}{prefix}", token


def open_settings(root, profile):
    server, url, _ = server_for(ModemSettings(root), profile)
    print("Data modem settings: " + url, flush=True)
    print("This screen configures the emulator adapter on this host. Close settings when finished.", flush=True)
    timer = threading.Timer(1800, server.shutdown)
    timer.daemon = True
    timer.start()
    try:
        webbrowser.open(url)
        server.serve_forever(poll_interval=.25)
    finally:
        timer.cancel()
        server.server_close()
