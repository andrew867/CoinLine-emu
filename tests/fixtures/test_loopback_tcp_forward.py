import asyncio
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[2] / "tools/acceptance/loopback_tcp_forward.py"
SPEC = importlib.util.spec_from_file_location("loopback_tcp_forward", TOOL)
FORWARD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FORWARD)


class LoopbackForwardTests(unittest.IsolatedAsyncioTestCase):
    async def check_connection_budget(self, timeout, expect_timeout):
        with tempfile.TemporaryDirectory() as temporary:
            report = Path(temporary) / "connections.jsonl"
            chunks = [f"frame-{index:04d}".encode() for index in range(16)]
            peer_done = asyncio.Event()

            async def peer(reader, writer):
                try:
                    for chunk in chunks:
                        writer.write(chunk)
                        await writer.drain()
                        await asyncio.sleep(.02)
                except ConnectionError:
                    pass
                finally:
                    writer.close()
                    try:
                        await writer.wait_closed()
                    except ConnectionError:
                        pass
                    peer_done.set()

            upstream = await asyncio.start_server(peer, "127.0.0.1", 0)
            relay = await asyncio.start_server(lambda reader, writer: FORWARD.forward_client(
                reader, writer, "127.0.0.1", upstream.sockets[0].getsockname()[1],
                report, session_timeout=timeout), "127.0.0.1", 0)
            writer = None
            try:
                reader, writer = await asyncio.open_connection(
                    "127.0.0.1", relay.sockets[0].getsockname()[1])
                received = await asyncio.wait_for(reader.read(), 3)
                writer.close()
                await writer.wait_closed()
                for _ in range(100):
                    if report.exists():
                        break
                    await asyncio.sleep(.01)
                record = json.loads(report.read_text())
                direction = record["directions"]["host-to-terminal"]
                self.assertEqual(direction["bytes"], len(received))
                self.assertEqual(direction["sha256"], hashlib.sha256(received).hexdigest())
                if expect_timeout:
                    self.assertGreater(len(received), 0)
                    self.assertLess(len(received), len(b"".join(chunks)))
                    self.assertTrue(record["error"].startswith("TimeoutError:"))
                    self.assertFalse(direction["observed_eof"])
                else:
                    self.assertEqual(received, b"".join(chunks))
                    self.assertNotIn("error", record)
                    self.assertTrue(direction["observed_eof"])
            finally:
                if writer is not None:
                    writer.close()
                    await writer.wait_closed()
                relay.close()
                upstream.close()
                await relay.wait_closed()
                await upstream.wait_closed()
                await asyncio.wait_for(peer_done.wait(), 3)

    async def test_connection_budget_expires_even_while_bytes_are_flowing(self):
        await self.check_connection_budget(.06, expect_timeout=True)

    async def test_explicit_larger_connection_budget_preserves_complete_transfer(self):
        await self.check_connection_budget(2, expect_timeout=False)

    async def test_all_bytes_and_reverse_data_after_client_half_close(self):
        with tempfile.TemporaryDirectory() as temporary:
            report = Path(temporary) / "connections.jsonl"
            payload = bytes(range(256)) * 1024
            received = []

            async def peer(reader, writer):
                writer.write(b"FIRST")
                await writer.drain()
                data = await reader.read()
                received.append(data)
                writer.write(b"LAST" + hashlib.sha256(data).digest())
                await writer.drain()
                writer.close()
                await writer.wait_closed()

            upstream = await asyncio.start_server(peer, "127.0.0.1", 0)
            relay = await asyncio.start_server(lambda reader, writer: FORWARD.forward_client(
                reader, writer, "127.0.0.1", upstream.sockets[0].getsockname()[1], report),
                "127.0.0.1", 0)
            try:
                self.assertEqual(received, [])
                reader, writer = await asyncio.open_connection(
                    "127.0.0.1", relay.sockets[0].getsockname()[1])
                self.assertEqual(await reader.readexactly(5), b"FIRST")
                writer.write(payload)
                await writer.drain()
                writer.write_eof()
                result = await asyncio.wait_for(reader.read(), 3)
                self.assertEqual(result, b"LAST" + hashlib.sha256(payload).digest())
                writer.close()
                await writer.wait_closed()
                for _ in range(100):
                    if report.exists():
                        break
                    await asyncio.sleep(.01)
                record = json.loads(report.read_text())
                self.assertNotIn("error", record)
                self.assertEqual(received, [payload])
                self.assertEqual(record["directions"]["terminal-to-host"]["bytes"], len(payload))
                self.assertEqual(record["directions"]["terminal-to-host"]["sha256"],
                                 hashlib.sha256(payload).hexdigest())
                self.assertTrue(all(item["observed_eof"] for item in record["directions"].values()))
            finally:
                relay.close()
                upstream.close()
                await relay.wait_closed()
                await upstream.wait_closed()

    @unittest.skipIf(os.name == "nt", "owned SIGTERM receipt is a POSIX namespace contract")
    async def test_owned_shutdown_preserves_partial_receipt_without_waiting_for_peer_eof(self):
        with tempfile.TemporaryDirectory() as temporary:
            report = Path(temporary) / "connections.jsonl"
            ready = Path(temporary) / "ready.json"
            payload = bytes(range(256))
            seen = asyncio.Event()

            async def peer(reader, writer):
                self.assertEqual(await reader.readexactly(len(payload)), payload)
                seen.set()
                await reader.read()
                writer.close()
                await writer.wait_closed()

            upstream = await asyncio.start_server(peer, "127.0.0.1", 0)
            child = await asyncio.create_subprocess_exec(
                sys.executable, str(TOOL), "--peer", "127.0.0.1", "--peer-port",
                str(upstream.sockets[0].getsockname()[1]), "--port", "0",
                "--report", str(report), "--ready", str(ready))
            writer = None
            try:
                for _ in range(500):
                    if ready.exists():
                        break
                    await asyncio.sleep(.01)
                self.assertTrue(ready.exists())
                _, writer = await asyncio.open_connection(
                    "127.0.0.1", json.loads(ready.read_text())["port"])
                writer.write(payload)
                await writer.drain()
                await asyncio.wait_for(seen.wait(), 2)
                child.terminate()
                self.assertEqual(await asyncio.wait_for(child.wait(), 3), 0)
                record = json.loads(report.read_text())
                self.assertTrue(record["owned_shutdown"])
                direction = record["directions"]["terminal-to-host"]
                self.assertEqual(direction["bytes"], len(payload))
                self.assertEqual(direction["sha256"], hashlib.sha256(payload).hexdigest())
                self.assertFalse(direction["observed_eof"])
            finally:
                if child.returncode is None:
                    child.kill()
                    await child.wait()
                if writer is not None:
                    writer.close()
                    await writer.wait_closed()
                upstream.close()
                await upstream.wait_closed()
