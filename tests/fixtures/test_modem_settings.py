import errno
import json
import os
from pathlib import Path
import sys
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/windows/portable"))
sys.path.insert(0, str(ROOT / "tools/modem-bridge"))
from modem_settings import ModemSettings, SettingsError, edit_lock, replace_section, server_for
from serial_ports import device_name, error_status


def inventory(device="COM17", status="present_unchecked"):
    return {"system": "Fixture host", "process_host": "fixture", "status": "ok", "source": "fixture",
            "opens_devices": False, "ports": [{"device": device, "description": "Fixture serial device",
            "status": status, "message": "Fixture inventory only", "fixture_pty": False}]}


def values(state, **changes):
    return {"revision": state["revision"], "mode": "serial-at", "serial_device": "COM17", "serial_baud": 1200,
        "rtscts": False, "ncc_number": "123", "code_number": "", "serial_init": ["AT", "ATE0V1", "AT&C1&D2"],
        "connect_seconds": 45, "session_seconds": 300, **changes}


def test_platform_names_and_usb_paths():
    assert device_name("COM17", "win32")
    assert device_name("/dev/ttyUSB0", "linux")
    assert device_name("/dev/ttyACM0", "linux")
    assert device_name("/dev/cu.usbserial-fixture", "darwin")
    assert device_name("/dev/tty.usbmodem-fixture", "darwin")
    for value, system in (("COM0", "win32"), ("/dev/ttyS0", "win32"), ("COM3", "darwin"),
                          ("/dev/../private", "linux"), ("/dev/cu.x/extra", "darwin")):
        assert not device_name(value, system)


def test_error_categories_do_not_invent_access_or_ownership():
    assert error_status(OSError(errno.EBUSY, "fixture"))[0] == "in_use"
    if sys.platform != "win32":
        assert error_status(OSError(errno.EACCES, "fixture"))[0] == "permission_denied"
    assert error_status(OSError(errno.ENOENT, "fixture"))[0] == "unavailable"
    error = OSError("fixture")
    error.winerror = 5
    assert error_status(error)[0] == "access_denied_or_in_use"


def test_save_reload_binds_actual_device_and_preserves_other_ini_bytes(tmp_path):
    before = b"[line]\r\nncc_port = 4000\r\n# retain comment\r\n\r\n[sip]\r\nusername = fixture\r\n"
    (tmp_path / "coinline.ini").write_bytes(before)
    settings = ModemSettings(tmp_path, lambda: inventory())
    state = settings.state("oem")
    after = settings.save("oem", values(state, serial_baud=9600, rtscts=True))
    assert after["settings"]["serial_device"] == "COM17"
    assert after["settings"]["serial_baud"] == 9600
    assert after["settings"]["rtscts"] is True
    assert after["settings"]["carrier_policy"] == "dcd"
    assert (tmp_path / "coinline.ini").read_bytes().startswith(before)
    assert list(tmp_path.glob("coinline.ini.before-modem-*"))[0].read_bytes() == before
    assert settings.snapshot("oem")[2] == after["settings"]
    assert settings.state("graphical")["mode"] == "tcp"


def test_unavailable_permission_and_stale_revision_leave_saved_settings_intact(tmp_path):
    active = inventory()
    settings = ModemSettings(tmp_path, lambda: active)
    initial = settings.save("oem", values(settings.state("oem")))
    raw = (tmp_path / "coinline.ini").read_bytes()
    active["ports"].clear()
    state = settings.state("oem")
    assert state["settings"]["serial_device"] == "COM17"
    assert state["selected_status"] == "unavailable"
    with pytest.raises(SettingsError, match="unavailable"):
        settings.save("oem", values(state))
    active["ports"] = inventory(status="permission_denied")["ports"]
    with pytest.raises(SettingsError, match="permission"):
        settings.save("oem", values(state))
    active["ports"] = inventory()["ports"]
    with pytest.raises(SettingsError, match="changed"):
        settings.save("oem", values(initial, revision="wrong"))
    assert (tmp_path / "coinline.ini").read_bytes() == raw


def test_running_profile_refuses_save_and_selected_probe(tmp_path):
    settings = ModemSettings(tmp_path, lambda: inventory(), lambda *_: pytest.fail("probe must not run"))
    state = settings.state("oem")
    with edit_lock(tmp_path, "oem"):
        assert settings.state("oem")["running"]
        with pytest.raises(SettingsError, match="running"):
            settings.save("oem", values(state))
        with pytest.raises(SettingsError, match="running"):
            settings.probe("oem", values(state))
    assert not settings.state("oem")["running"]


def test_passive_refresh_and_explicit_probe_only_selected_port(tmp_path):
    calls = []
    settings = ModemSettings(tmp_path, lambda: inventory(), lambda *args: calls.append(args) or {"status": "in_use", "message": "Fixture busy"})
    state = settings.state("oem")
    settings.state("oem")
    assert calls == []
    assert settings.probe("oem", values(state))["status"] == "in_use"
    assert calls == [("COM17", 1200, False)]


def test_latest_actual_call_status_is_visible_without_payload_or_credentials(tmp_path):
    folder = tmp_path / "data/oem/logs/20261204T000000Z"
    folder.mkdir(parents=True)
    (folder / "modem-calls.jsonl").write_text(json.dumps({"close_cause": "serial_in_use", "message": "The port is already in use.",
        "backend_observations": {"serial_device": "COM17"}, "ended_at": "2026-12-04T00:00:00Z", "payload": "not-for-ui"}) + "\n")
    value = ModemSettings(tmp_path, lambda: inventory()).state("oem")["last_call"]
    assert value["device"] == "COM17" and value["close_cause"] == "serial_in_use"
    assert "payload" not in value


def test_section_replacement_preserves_other_sections_and_bom():
    before = b"\xef\xbb\xbf[line]\r\na = b\r\n[modem]\r\nmode = tcp\r\nconfig =\r\n[audio]\r\nc = d\r\n"
    after = replace_section(before, "serial-at", "modem/example.json")
    assert after.startswith(b"\xef\xbb\xbf[line]\r\na = b\r\n")
    assert after.endswith(b"[audio]\r\nc = d\r\n")
    assert after.count(b"[modem]") == 1


def test_actual_http_boundaries_save_and_reload(tmp_path):
    settings = ModemSettings(tmp_path, lambda: inventory())
    server, url, token = server_for(settings)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        page = urlopen(url).read().decode()
        assert "Data modem settings" in page and "__INITIAL_PROFILE__" not in page
        state = json.load(urlopen(url + "api/oem"))
        body = values(state)
        for origin, header in (("http://wrong.invalid", token), (url.rstrip("/"), "wrong")):
            request = Request(url + "api/oem", json.dumps(body).encode(), headers={
                "Content-Type": "application/json", "Origin": origin, "X-Modem-Settings": header})
            with pytest.raises(HTTPError) as error:
                urlopen(request)
            assert error.value.code == 403
        origin = url.split("/", 3)[0] + "//" + url.split("/", 3)[2]
        request = Request(url + "api/oem", json.dumps(body).encode(), headers={
            "Content-Type": "application/json", "Origin": origin, "X-Modem-Settings": token})
        saved = json.load(urlopen(request))
        assert saved["settings"]["serial_device"] == "COM17"
        assert json.load(urlopen(url + "api/oem"))["revision"] == saved["revision"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
