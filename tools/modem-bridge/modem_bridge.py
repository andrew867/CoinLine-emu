#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Run one explicitly configured external modem backend for native UART calls."""
from __future__ import annotations

import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import signal

from modem_protocol import CallFailed, Channel, Kind, ProtocolError, parse_dial, read_frame


def deadline(value, name, maximum=7200):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= maximum:
        raise ValueError(f"{name} must be finite, positive and at most {maximum} seconds")
    return float(value)


def configuration(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("backend") not in ("serial-at", "sip-minimodem"):
        raise ValueError("Select serial-at or sip-minimodem explicitly")
    value = dict(value)
    common = {"backend", "session_seconds", "connect_seconds", "peer_role"}
    backend_keys = ({"serial_device", "serial_baud", "fixture_pty", "carrier_policy", "dial_numbers", "serial_init", "rtscts"}
                    if value["backend"] == "serial-at" else
                    {"sip_peer_host", "sip_peer_port", "sip_bind_host", "sip_advertise_host", "sip_targets", "fsk_mode", "minimodem_path"})
    if set(value) - common - backend_keys:
        raise ValueError("Unknown modem configuration key")
    if not isinstance(value.get("peer_role", "configured-external-endpoint"), str):
        raise ValueError("peer_role must describe the configured endpoint")
    value["session_seconds"] = deadline(value.get("session_seconds", 7200), "session_seconds")
    value["connect_seconds"] = deadline(value.get("connect_seconds", 45), "connect_seconds", 120)
    if value["connect_seconds"] >= value["session_seconds"]:
        raise ValueError("Session bound must include connect and cleanup time")
    if value["backend"] == "serial-at":
        from modem_serial import validate_settings
    else:
        from modem_sip import validate_settings
    validate_settings(value)
    return value


def endpoint(value):
    if value["backend"] == "serial-at":
        from modem_serial import SerialEndpoint
        return SerialEndpoint(value)
    from modem_sip import SipMinimodemEndpoint
    return SipMinimodemEndpoint(value)


class Journal:
    def __init__(self, path, maximum=2 * 1024 * 1024):
        self.stream = Path(path).open("xb")
        self.maximum = maximum
        self.bytes = 0

    def append(self, report):
        raw = (json.dumps(report, sort_keys=True) + "\n").encode()
        if self.bytes + len(raw) > self.maximum:
            raise RuntimeError("Modem report budget exceeded")
        self.stream.write(raw)
        self.stream.flush()
        self.bytes += len(raw)

    def close(self):
        self.stream.close()


async def session(reader, writer, value, journal, endpoint_factory=endpoint):
    channel = Channel(writer)
    device = None
    hashes = {key: hashlib.sha256() for key in ("to_modem", "from_modem")}
    counts = {key: 0 for key in hashes}
    ready = asyncio.Event()
    tasks = []
    report = {"started_at": datetime.now(timezone.utc).isoformat(), "backend": value["backend"],
              "peer_role": value.get("peer_role", "configured-external-endpoint"),
              "external_transport_qualified": False, "physical_hardware_qualified": False}

    async def native_bytes():
        while True:
            frame = await read_frame(reader)
            if frame is None:
                return "native_eof"
            kind, data = frame
            if kind != Kind.DATA or not data or not channel.carrier:
                raise ProtocolError("Native data before external carrier or invalid event")
            await ready.wait()
            await device.write(data)
            hashes["to_modem"].update(data)
            counts["to_modem"] += len(data)

    async def modem_bytes(route, alias):
        await asyncio.wait_for(device.open(route, alias, channel), value["connect_seconds"])
        if not channel.carrier:
            raise ProtocolError("Backend returned without confirmed carrier")
        ready.set()
        while True:
            data = await device.read(4096)
            if not data:
                return "external_eof"
            await channel.data(data)
            hashes["from_modem"].update(data)
            counts["from_modem"] += len(data)

    try:
        device = endpoint_factory(value)
        async with asyncio.timeout(value["session_seconds"]):
            frame = await read_frame(reader)
            if frame is None or frame[0] != Kind.DIAL:
                raise ProtocolError("First event must be a dial")
            route, alias = parse_dial(frame[1])
            report.update(route=route, dial_alias_sha256=hashlib.sha256(alias.encode()).hexdigest())
            tasks = [asyncio.create_task(native_bytes()), asyncio.create_task(modem_bytes(route, alias))]
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            # Inspect every already-finished task, so concurrent EOF cannot
            # hide a transport error from the other direction.
            causes = [task.result() for task in tasks if task in done]
            report["close_cause"] = causes[0]
            if report["close_cause"] == "native_eof" and ready.is_set() and hasattr(device, "drain"):
                await device.drain()
                report["output_drained_before_hangup"] = True
    except asyncio.CancelledError:
        report["close_cause"] = "owned_shutdown"
        raise
    except Exception as error:
        report.update(close_cause=getattr(error, "cause", type(error).__name__),
                      error_class=type(error).__name__)
        if value["backend"] == "serial-at" and isinstance(error, OSError):
            from serial_ports import error_status
            status, message = error_status(error)
            report.update(close_cause="serial_" + status, serial_status=status, message=message)
        try:
            await channel.send(Kind.FAILURE, bytes([error.code if isinstance(error, CallFailed) else 4]))
        except (ConnectionError, OSError, TimeoutError):
            pass
    finally:
        for task in tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        try:
            if device is not None: await asyncio.wait_for(device.close(), 5)
        except Exception as error:
            report["cleanup_error_class"] = type(error).__name__
        writer.close()
        try:
            await asyncio.wait_for(writer.wait_closed(), 2)
        except (ConnectionError, OSError, TimeoutError):
            pass
        report.update(ended_at=datetime.now(timezone.utc).isoformat(), external_carrier_observed=channel.carrier,
                      backend_observations=device.observations if device is not None else {},
                      directions={k: {"bytes": counts[k], "sha256": hashes[k].hexdigest()} for k in hashes})
        journal.append(report)


async def serve(value, port, ready_path, report_path):
    stopped = asyncio.Event()
    active = set()
    journal = Journal(report_path)
    failed = []

    def finished(task):
        active.discard(task)
        if not task.cancelled() and task.exception() is not None:
            failed.append(task.exception())
            stopped.set()

    async def busy(writer):
        try:
            await Channel(writer).send(Kind.FAILURE, b"\x01")
        except (ConnectionError, OSError, TimeoutError):
            # One refused caller cannot stop the listener for another call.
            pass
        finally:
            writer.close()
            try:
                await asyncio.wait_for(writer.wait_closed(), 2)
            except (ConnectionError, OSError, TimeoutError):
                pass

    def accept(reader, writer):
        if stopped.is_set():
            writer.close()
            return
        task = asyncio.create_task(busy(writer) if active else session(reader, writer, value, journal))
        active.add(task)
        task.add_done_callback(finished)

    server = await asyncio.start_server(accept, "127.0.0.1", port)
    try:
        loop = asyncio.get_running_loop()
        for number in (signal.SIGTERM, signal.SIGINT):
            if os.name != "nt": loop.add_signal_handler(number, stopped.set)
        with Path(ready_path).open("x", encoding="utf-8") as stream:
            json.dump({"listen": "127.0.0.1", "port": server.sockets[0].getsockname()[1],
                       "backend": value["backend"], "local_boundary": "CM-v1", "not_a_transport_acceptance_result": True}, stream)
        await stopped.wait()
    finally:
        server.close()
        sessions = list(active)
        for task in sessions:
            task.cancel()
        await asyncio.gather(*sessions, return_exceptions=True)
        try:
            await asyncio.wait_for(server.wait_closed(), 3)
        finally:
            journal.close()
    if failed: raise failed[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--ready", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        value = configuration(args.config)
        endpoint(value).check()
        if not 0 <= args.port <= 65535: raise ValueError("Invalid local bridge port")
        if args.check:
            print(json.dumps({"configuration_valid": True, "backend": value["backend"], "runtime_started": False}))
            return
        asyncio.run(serve(value, args.port, args.ready, args.report))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
