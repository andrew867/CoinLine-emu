# SPDX-License-Identifier: GPL-2.0-or-later
"""Explicit Linux serial AT dial-out, preserving binary bytes after CONNECT."""
from __future__ import annotations

import array
import asyncio
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

from modem_protocol import CallFailed

try:
    import fcntl
    import termios
except ImportError:
    fcntl = termios = None


def validate_settings(value):
    path = value.get("serial_device")
    if not isinstance(path, str) or not (re.fullmatch(r"COM[1-9][0-9]*", path, re.IGNORECASE)
            or (PurePosixPath(path).is_absolute() and path.startswith("/dev/") and ".." not in PurePosixPath(path).parts)):
        raise ValueError("serial_device must explicitly name a COM port or absolute /dev device")
    if type(value.get("serial_baud", 1200)) is not int or value.get("serial_baud", 1200) not in (300, 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200):
        raise ValueError("Unsupported serial_baud")
    if type(value.get("fixture_pty", False)) is not bool:
        raise ValueError("fixture_pty must be an explicit boolean")
    policy = value.get("carrier_policy", "dcd")
    if policy not in ("dcd", "connect-result-fixture"):
        raise ValueError("Select an explicit supported carrier policy")
    if policy == "connect-result-fixture" and value.get("fixture_pty") is not True:
        raise ValueError("CONNECT-only carrier is available exclusively to explicit PTY fixtures")
    routes = value.get("dial_numbers")
    if not isinstance(routes, dict) or "ncc" not in routes or set(routes) - {"ncc", "code"}:
        raise ValueError("dial_numbers must explicitly map ncc and optionally code")
    if any(not isinstance(number, str) or not re.fullmatch(r"[0-9*#,]{1,32}", number) for number in routes.values()):
        raise ValueError("Serial destinations contain unsupported dial characters")
    commands = value.get("serial_init", ["AT", "ATE0V1", "AT&C1&D2"])
    if (not isinstance(commands, list) or not 1 <= len(commands) <= 8
            or any(not isinstance(c, str) or not re.fullmatch(r"AT[A-Z0-9&= ]{0,60}", c) for c in commands)):
        raise ValueError("serial_init requires bounded single-line AT commands")
    if type(value.get("rtscts", False)) is not bool:
        raise ValueError("rtscts must be boolean")


def result_line(line: bytes, command: bytes):
    """Classify exact verbose result lines, never binary payload substrings."""
    if line in (b"", command): return None
    if line == b"OK": return "ok"
    if re.fullmatch(rb"CONNECT(?: [0-9]+(?:/[A-Z0-9.-]+)*)?", line): return "connect"
    failure = {b"BUSY": ("serial_busy", 1), b"NO ANSWER": ("serial_no_answer", 2),
               b"NO CARRIER": ("serial_no_carrier", 3), b"NO DIALTONE": ("serial_no_dialtone", 3),
               b"NO DIAL TONE": ("serial_no_dialtone", 3), b"ERROR": ("serial_command_error", 4)}
    if line in failure: raise CallFailed(*failure[line])
    return None


def initialization_commands(value):
    commands = list(value.get("serial_init", ["AT", "ATE0V1", "AT&C1&D2"]))
    if commands[-1] != "AT&C1&D2":
        commands.append("AT&C1&D2")
    return commands


class LinuxSerialEndpoint:
    def __init__(self, value):
        validate_settings(value)
        self.value = value
        self.fd = None
        self.original_attributes = None
        self.pending = bytearray()
        self.command_pending = bytearray()
        self.observations = {"backend": "serial-at", "physical_hardware_qualified": False,
                             "serial_tx_data_bytes": 0, "serial_rx_data_bytes": 0}

    def check(self):
        if not sys.platform.startswith("linux") or fcntl is None:
            raise ValueError("The /dev serial backend currently requires Linux termios and modem ioctls")
        path = Path(self.value["serial_device"]).resolve(strict=True)
        if not stat.S_ISCHR(path.stat().st_mode):
            raise ValueError("serial_device is not a character device")
        is_pty = str(path).startswith("/dev/pts/")
        if is_pty != self.value.get("fixture_pty", False):
            raise ValueError("PTY device and explicit fixture_pty classification do not match")
        if not os.access(path, os.R_OK | os.W_OK):
            raise ValueError("Serial device requires read/write permission")

    async def wait_fd(self, write=False):
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        def ready():
            if not future.done(): future.set_result(None)
        add = loop.add_writer if write else loop.add_reader
        remove = loop.remove_writer if write else loop.remove_reader
        fd = self.fd
        add(fd, ready)
        try: await future
        finally: remove(fd)

    async def write_all(self, data, payload=False):
        remaining = memoryview(data)
        while remaining:
            try: count = os.write(self.fd, remaining)
            except BlockingIOError:
                await asyncio.wait_for(self.wait_fd(write=True), 2)
                continue
            if count <= 0: raise CallFailed("serial_write_closed")
            if payload: self.observations["serial_tx_data_bytes"] += count
            remaining = remaining[count:]

    async def bytes(self):
        while True:
            try: return os.read(self.fd, 4096)
            except BlockingIOError: await self.wait_fd()
            except OSError as error: raise CallFailed("serial_read_error") from error

    async def command(self, command, expected):
        await self.write_all(command + b"\r")
        while True:
            while b"\n" in self.command_pending:
                line, _, suffix = self.command_pending.partition(b"\n")
                self.command_pending = bytearray(suffix)
                outcome = result_line(bytes(line).removesuffix(b"\r"), command)
                if outcome == expected:
                    if expected == "connect":
                        self.pending.extend(self.command_pending)
                        self.command_pending.clear()
                    return
                if outcome is not None:
                    raise CallFailed("serial_unexpected_result")
            if len(self.command_pending) > 1024:
                raise CallFailed("serial_result_line_budget")
            data = await self.bytes()
            if not data: raise CallFailed("serial_eof_before_result")
            self.command_pending.extend(data)

    def signals(self):
        flags = array.array("i", [0])
        try:
            fcntl.ioctl(self.fd, termios.TIOCMGET, flags, True)
            bit = getattr(termios, "TIOCM_CAR", None) or getattr(termios, "TIOCM_CD")
            return bool(flags[0] & bit)
        except OSError as error:
            if self.value.get("fixture_pty") is True:
                self.observations["pty_modem_ioctls_unavailable"] = True
                return None
            raise CallFailed("serial_dcd_unavailable") from error

    def set_lines(self, enabled):
        flags = array.array("i", [termios.TIOCM_DTR | termios.TIOCM_RTS])
        try:
            fcntl.ioctl(self.fd, termios.TIOCMBIS if enabled else termios.TIOCMBIC, flags)
            self.observations["dtr_rts_last_requested"] = enabled
        except OSError as error:
            if not self.value.get("fixture_pty"):
                raise CallFailed("serial_control_lines_unavailable") from error
            self.observations["pty_control_lines_unavailable"] = True

    async def open(self, route, alias, channel):
        self.observations["serial_device"] = self.value["serial_device"]
        self.check()
        number = self.value["dial_numbers"].get(route)
        if number is None: raise CallFailed("serial_route_not_configured")
        self.fd = os.open(self.value["serial_device"], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        fcntl.ioctl(self.fd, termios.TIOCEXCL)
        self.original_attributes = termios.tcgetattr(self.fd)
        attributes = termios.tcgetattr(self.fd)
        attributes[0] = attributes[1] = attributes[3] = 0
        attributes[2] = termios.CS8 | termios.CREAD | termios.CLOCAL | termios.HUPCL
        if self.value.get("rtscts"):
            attributes[2] |= termios.CRTSCTS
        baud = getattr(termios, "B" + str(self.value.get("serial_baud", 1200)))
        attributes[4] = attributes[5] = baud
        attributes[6][termios.VMIN] = 1
        attributes[6][termios.VTIME] = 0
        termios.tcsetattr(self.fd, termios.TCSANOW, attributes)
        termios.tcflush(self.fd, termios.TCIFLUSH)
        self.observations["stale_input_flushed"] = True
        self.set_lines(True)
        self.observations.update(serial_device=self.value["serial_device"], baud=self.value.get("serial_baud",1200),
                                 peer_role="pty-fixture" if self.value.get("fixture_pty") else "configured-serial-modem",
                                 carrier_policy=self.value.get("carrier_policy","dcd"))
        for command in initialization_commands(self.value):
            await self.command(command.encode("ascii"), "ok")
        await self.command(b"ATDT" + number.encode("ascii"), "connect")
        self.observations["connect_result_observed"] = True
        await channel.answer()
        if self.value.get("carrier_policy", "dcd") == "dcd":
            while not self.signals(): await asyncio.sleep(.02)
            self.observations["dcd_observed"] = True
        else:
            self.observations["dcd_observed"] = False
            self.observations["carrier_evidence"] = "CONNECT result from explicit PTY fixture only"
        await channel.carrier_on()

    async def read(self, maximum):
        if self.pending:
            data = bytes(self.pending[:maximum]);del self.pending[:maximum]
        else:
            while True:
                try:
                    data = os.read(self.fd, maximum)
                    if data:
                        break
                    return b""
                except BlockingIOError:
                    if self.value.get("carrier_policy", "dcd") == "dcd" and not self.signals():
                        self.observations["dcd_lost"] = True
                        return b""
                    try:
                        await asyncio.wait_for(self.wait_fd(), .1)
                    except TimeoutError:
                        continue
        self.observations["serial_rx_data_bytes"] += len(data)
        return data

    async def write(self, data):
        await self.write_all(data, payload=True)

    async def drain(self):
        loop = asyncio.get_running_loop()
        last = None
        progress = loop.time()
        while True:
            pending = array.array("i", [0])
            fcntl.ioctl(self.fd, termios.TIOCOUTQ, pending, True)
            if pending[0] == 0:
                break
            if last is None or pending[0] < last:
                progress = loop.time()
            elif loop.time() - progress > 2:
                raise CallFailed("serial_drain_stalled")
            last = pending[0]
            await asyncio.sleep(.02)
        await asyncio.wait_for(asyncio.to_thread(termios.tcdrain, self.fd), 2)
        self.observations["serial_drain_completed"] = True

    async def close(self):
        if self.fd is None: return
        try:
            self.set_lines(False)
            await asyncio.sleep(.25)
        finally:
            fd, self.fd = self.fd, None
            try:
                if self.original_attributes is not None:
                    termios.tcsetattr(fd, termios.TCSANOW, self.original_attributes)
            finally:
                try:
                    fcntl.ioctl(fd, termios.TIOCNXCL)
                finally:
                    os.close(fd)
                    self.observations["serial_fd_closed"] = True


class PortableSerialEndpoint(LinuxSerialEndpoint):
    """Windows/macOS device I/O, with the same AT and carrier contract."""
    def __init__(self, value):
        super().__init__(value)
        self.port = None

    def check(self):
        from serial_ports import device_name, discover
        if not device_name(self.value["serial_device"]):
            raise ValueError("Selected serial device does not belong to this process platform")
        if self.value.get("fixture_pty"):
            raise ValueError("The PTY-only carrier policy requires the Linux fixture backend")
        report = discover()
        if report["status"] != "ok":
            raise ValueError(report["message"])
        if self.value["serial_device"].upper() not in {p["device"].upper() for p in report["ports"]}:
            raise ValueError("Selected serial port is unavailable; choose an available port in Data modem settings")

    async def bytes(self):
        while True:
            try:
                data = await asyncio.to_thread(self.port.read, max(1, min(4096, self.port.in_waiting)))
            except OSError as error:
                raise CallFailed("serial_read_error") from error
            if data:
                return data

    async def write_all(self, data, payload=False):
        pending = memoryview(data)
        while pending:
            count = await asyncio.to_thread(self.port.write, pending[:16])
            if not count:
                raise CallFailed("serial_write_closed")
            if payload:
                self.observations["serial_tx_data_bytes"] += count
            pending = pending[count:]

    async def read(self, maximum):
        if self.pending:
            data = bytes(self.pending[:maximum])
            del self.pending[:maximum]
        else:
            while True:
                waiting = self.port.in_waiting
                if not waiting and not self.signals():
                    self.observations["dcd_lost"] = True
                    return b""
                data = await asyncio.to_thread(self.port.read, max(1, min(maximum, waiting)))
                if data:
                    break
        self.observations["serial_rx_data_bytes"] += len(data)
        return data

    def signals(self):
        try:
            return bool(self.port.cd)
        except OSError as error:
            raise CallFailed("serial_dcd_unavailable") from error

    async def open(self, route, alias, channel):
        self.observations["serial_device"] = self.value["serial_device"]
        self.check()
        import serial
        number = self.value["dial_numbers"].get(route)
        if number is None:
            raise CallFailed("serial_route_not_configured")
        self.port = serial.Serial(port=None, baudrate=self.value.get("serial_baud", 1200), bytesize=8,
            parity="N", stopbits=1, timeout=.1, write_timeout=2, rtscts=self.value.get("rtscts", False),
            exclusive=True if os.name == "posix" else None)
        self.port.port = self.value["serial_device"]
        self.port.dtr = self.port.rts = True
        await asyncio.to_thread(self.port.open)
        self.port.reset_input_buffer()
        self.observations["stale_input_flushed"] = True
        self.observations.update(serial_device=self.value["serial_device"], baud=self.value.get("serial_baud", 1200),
            peer_role="configured-serial-modem", implementation="pyserial-native", carrier_policy="dcd")
        for command in initialization_commands(self.value):
            await self.command(command.encode("ascii"), "ok")
        await self.command(b"ATDT" + number.encode("ascii"), "connect")
        self.observations["connect_result_observed"] = True
        await channel.answer()
        while not self.signals():
            await asyncio.sleep(.02)
        self.observations["dcd_observed"] = True
        await channel.carrier_on()

    async def drain(self):
        loop = asyncio.get_running_loop()
        last = None
        progress = loop.time()
        while self.port.out_waiting:
            pending = self.port.out_waiting
            if last is None or pending < last:
                progress = loop.time()
            elif loop.time() - progress > 2:
                raise CallFailed("serial_drain_stalled")
            last = pending
            await asyncio.sleep(.02)
        await asyncio.wait_for(asyncio.to_thread(self.port.flush), 2)
        self.observations["serial_drain_completed"] = True

    async def close(self):
        if self.port is None:
            return
        try:
            if self.port.is_open:
                try:
                    self.port.dtr = self.port.rts = False
                finally:
                    await asyncio.to_thread(self.port.close)
        finally:
            self.observations["serial_fd_closed"] = not self.port.is_open
            self.port = None


def SerialEndpoint(value):
    return LinuxSerialEndpoint(value) if sys.platform.startswith("linux") else PortableSerialEndpoint(value)
