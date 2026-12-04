# SPDX-License-Identifier: GPL-2.0-or-later
"""Discover serial devices on the adapter process host, without opening them."""
import errno
import os
import platform
import re
import socket
import sys


def device_name(value, system=None):
    system = system or sys.platform
    if not isinstance(value, str) or "\x00" in value:
        return False
    if system == "win32":
        return re.fullmatch(r"COM[1-9][0-9]*", value, re.IGNORECASE) is not None
    if system == "darwin":
        return value.startswith(("/dev/cu.", "/dev/tty.")) and "/" not in value[5:]
    return value.startswith("/dev/") and not any(part in (".", "..") for part in value.split("/"))


def error_status(error):
    context = error
    seen = set()
    while id(context) not in seen:
        seen.add(id(context))
        if getattr(context, "errno", None) is not None or getattr(context, "winerror", None) is not None:
            error = context
            break
        context = context.__cause__ or context.__context__
        if context is None:
            break
    code = getattr(error, "winerror", None)
    if code is None and getattr(error, "errno", None) is None and sys.platform == "win32":
        import ctypes
        code = ctypes.get_last_error()
    if code == 5 or (sys.platform == "win32" and getattr(error, "errno", None) == errno.EACCES):
        return "access_denied_or_in_use", "Access denied or port already in use."
    if code in (32, 33) or getattr(error, "errno", None) in (errno.EBUSY, errno.EAGAIN):
        return "in_use", "The port is already in use."
    if getattr(error, "errno", None) in (errno.EACCES, errno.EPERM):
        return "permission_denied", "The data process does not have permission to use this port."
    if code in (2, 3) or getattr(error, "errno", None) in (errno.ENOENT, errno.ENODEV, errno.ENXIO):
        return "unavailable", "The port is no longer available."
    return "error", "The port could not be opened or configured."


def discover():
    report = {"system": platform.system(), "process_host": socket.gethostname(),
              "source": "pyserial-native", "opens_devices": False, "ports": []}
    try:
        from serial.tools import list_ports
        for port in sorted(list_ports.comports(), key=lambda item: item.device):
            if not device_name(port.device):
                continue
            permitted = sys.platform == "win32" or os.access(port.device, os.R_OK | os.W_OK)
            report["ports"].append({"device": port.device, "description": port.description or "Serial port",
                "status": "present_unchecked" if permitted else "permission_denied",
                "message": "Discovered, access and ownership have not been tested." if permitted else
                           "The data process does not have read/write permission.", "fixture_pty": False})
        report["status"] = "ok"
    except ImportError:
        report.update(status="dependency_missing", message="Install the packaged serial runtime before discovering ports.")
    except Exception as error:
        report.update(status="discovery_error", message="Serial discovery failed on the data-process host.", error_class=type(error).__name__)
    return report


def check_access(device, baud=1200, rtscts=False):
    """Explicit user operation. Opening a port can change its control lines."""
    if not device_name(device):
        return {"status": "unavailable", "message": "The selected device name does not belong to this process host."}
    try:
        import serial
    except ImportError:
        return {"status": "dependency_missing", "message": "The serial runtime is not installed."}
    port = serial.Serial(port=None, baudrate=baud, bytesize=8, parity="N", stopbits=1,
                         timeout=.1, write_timeout=1, rtscts=rtscts,
                         exclusive=True if os.name == "posix" else None)
    try:
        port.dtr = False
        port.rts = False
        port.port = device
        port.open()
        return {"status": "available", "message": "The data process opened and closed this port. No bytes were sent."}
    except (OSError, serial.SerialException) as error:
        status, message = error_status(error)
        return {"status": status, "message": message, "error_class": type(error).__name__}
    finally:
        port.close()


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    value = discover()
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2)
    print(json.dumps({"system": value["system"], "status": value["status"], "port_count": len(value["ports"]),
                      "opens_devices": value["opens_devices"]}))
    raise SystemExit(0 if value["status"] == "ok" else 1)
