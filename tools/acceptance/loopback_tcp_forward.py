#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Forward an owned lab TCP endpoint into a POSIX loopback namespace."""

import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal


async def forward_client(reader, writer, peer_host, peer_port, report_path,
                         session_timeout=300):
    report = {"started_at": datetime.now(timezone.utc).isoformat(), "directions": {}}
    peer_writer = None
    tasks = []

    async def copy(source, destination, direction):
        digest = hashlib.sha256()
        count = 0
        eof = False
        try:
            while True:
                data = await source.read(65536)
                if not data:
                    eof = True
                    if destination.can_write_eof():
                        destination.write_eof()
                        await destination.drain()
                    return
                destination.write(data)
                await destination.drain()
                digest.update(data)
                count += len(data)
        finally:
            report["directions"][direction] = {
                "bytes": count, "sha256": digest.hexdigest(), "observed_eof": eof,
            }

    try:
        peer_reader, peer_writer = await asyncio.open_connection(peer_host, peer_port)
        tasks = [asyncio.create_task(copy(reader, peer_writer, "terminal-to-host")),
                 asyncio.create_task(copy(peer_reader, writer, "host-to-terminal"))]
        await asyncio.wait_for(asyncio.gather(*tasks), timeout=session_timeout)
    except asyncio.CancelledError:
        report["owned_shutdown"] = True
        raise
    except Exception as error:
        report["error"] = type(error).__name__ + ": " + str(error)
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        for stream in (writer, peer_writer):
            if stream is not None:
                stream.close()
                try:
                    await stream.wait_closed()
                except OSError:
                    pass
        report["ended_at"] = datetime.now(timezone.utc).isoformat()
        with Path(report_path).open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(report) + "\n")


async def serve(args):
    ready = Path(args.ready)
    if ready.exists():
        raise FileExistsError("Use a new ready-file path for each forwarding run")
    with Path(args.report).open("a", encoding="utf-8"):
        pass
    stopped = asyncio.Event()
    active = set()

    def accept(reader, writer):
        task = asyncio.create_task(forward_client(
            reader, writer, args.peer, args.peer_port, args.report, args.session_timeout))
        active.add(task)
        task.add_done_callback(active.discard)

    server = await asyncio.start_server(accept, "127.0.0.1", args.port)
    try:
        loop = asyncio.get_running_loop()
        for number in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(number, stopped.set)
        with ready.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps({
                "listen": "127.0.0.1", "port": server.sockets[0].getsockname()[1],
                "ready_at": datetime.now(timezone.utc).isoformat(),
            }) + "\n")
        await stopped.wait()
    finally:
        server.close()
        pending = list(active)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        await server.wait_closed()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--peer", required=True)
    parser.add_argument("--peer-port", type=int, default=4000)
    parser.add_argument("--port", type=int, default=4000)
    parser.add_argument("--session-timeout", type=float, default=300)
    parser.add_argument("--report", required=True, help="append-only connection metadata JSONL")
    parser.add_argument("--ready", required=True, help="new readiness file, written after binding")
    args = parser.parse_args()
    if os.name == "nt":
        parser.error("Run this namespace helper on a POSIX host or in the Linux lab container")
    if not 0 <= args.port <= 65535 or not 1 <= args.peer_port <= 65535:
        parser.error("listen port must be 0..65535 and peer port must be 1..65535")
    if args.session_timeout <= 0:
        parser.error("session timeout must be positive")
    asyncio.run(serve(args))


if __name__ == "__main__":
    main()
