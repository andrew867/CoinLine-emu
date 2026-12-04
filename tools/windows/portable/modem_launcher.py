# SPDX-License-Identifier: GPL-2.0-or-later
"""Optional manager-data modem process ownership for the portable launcher."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def selected_modem(settings, root):
    mode = settings.get("mode", "tcp").strip()
    path = settings.get("config", "").strip()
    if mode == "tcp":
        if path:
            raise ValueError("[modem] config requires an explicit external mode")
        return None
    if mode not in ("serial-at", "sip-minimodem") or not path:
        raise ValueError("[modem] requires tcp, or serial-at/sip-minimodem with a config file")
    from modem_bridge import configuration, endpoint
    value = configuration(root / path)
    if value["backend"] != mode:
        raise ValueError("[modem] mode does not match its configuration backend")
    endpoint(value).check()
    return value


def stop_owned(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=7)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=2)


class ExternalModem:
    def __init__(self, value, root, run_dir, env, flags=0):
        self.value, self.root, self.run_dir, self.env, self.flags = value, root, run_dir, env, flags
        self.process = self.log = None

    def __enter__(self):
        if self.value is None:
            return self
        config = self.run_dir / "modem-config.json"
        with config.open("x", encoding="utf-8") as stream:
            json.dump(self.value, stream, sort_keys=True)
        config.chmod(0o600)
        ready = self.run_dir / "modem-ready.json"
        self.log = (self.run_dir / "modem-process.log").open("xb")
        try:
            from modem_environment import child_environment
            self.process = subprocess.Popen([sys.executable, "-u", str(self.root / "app/modem_bridge.py"),
                "--config", str(config), "--ready", str(ready), "--report", str(self.run_dir / "modem-calls.jsonl")],
                cwd=self.root, env=child_environment(self.env), stdout=self.log, stderr=subprocess.STDOUT, creationflags=self.flags)
            deadline = time.monotonic() + 10
            while True:
                if self.process.poll() is not None:
                    raise RuntimeError("The external modem process exited before readiness; see modem-process.log")
                if ready.is_file():
                    try:
                        value = json.loads(ready.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        value = None
                    if value is not None:
                        if (value.get("listen") != "127.0.0.1" or value.get("local_boundary") != "CM-v1"
                                or value.get("backend") != self.value["backend"]
                                or type(value.get("port")) is not int or not 1 <= value["port"] <= 65535):
                            raise RuntimeError("Invalid external modem readiness")
                        self.env.update(COINLINE_MODEM_TRANSPORT="bridge-v1", COINLINE_MODEM_BRIDGE_PORT=str(value["port"]))
                        (self.run_dir / "modem-input.json").write_text(json.dumps({"configuration_sha256":
                            hashlib.sha256(config.read_bytes()).hexdigest(), "backend": self.value["backend"],
                            "boundary": "CM-v1", "transport_qualified": False}, indent=2), encoding="utf-8")
                        return self
                if time.monotonic() >= deadline:
                    raise RuntimeError("External modem readiness timed out")
                time.sleep(.05)
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def run(self, command, **kwargs):
        if self.process is None:
            return subprocess.run(command, **kwargs)
        native = subprocess.Popen(command, **kwargs)
        try:
            while native.poll() is None:
                if self.process.poll() is not None:
                    raise RuntimeError("External modem process stopped during the emulator session")
                time.sleep(.1)
            return subprocess.CompletedProcess(command, native.returncode)
        finally:
            stop_owned(native)

    def __exit__(self, *_):
        try:
            if self.process is not None:
                stop_owned(self.process)
        finally:
            if self.log is not None:
                self.log.close()
