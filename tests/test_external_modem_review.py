"""Regression controls for the reviewed process and serial lifecycle defects."""
import asyncio
import json
import math
import os
from pathlib import Path
import random
import socket
import struct
import sys
import tempfile
import unittest
from collections import deque
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get("COINLINE_REVIEW_SOURCE_ROOT", ROOT))
sys.path.insert(0, str(SOURCE / "tools/windows/portable"))
sys.path.insert(0, str(SOURCE / "tools/modem-bridge"))
import modem_serial
from modem_bridge import configuration
from modem_minimodem import Minimodem
from modem_sip import CarrierObserver, SipMinimodemEndpoint, alaw_decode, alaw_encode, mulaw_decode, mulaw_encode
from modem_protocol import CallFailed


class DecoderLossClassificationTests(unittest.IsolatedAsyncioTestCase):
    def endpoint(self):
        endpoint=SipMinimodemEndpoint({"sip_peer_host":"127.0.0.1","sip_peer_port":5060,"sip_targets":{"ncc":"fixture"}})
        mark=[int(10000*math.sin(math.tau*1200*i/8000)) for i in range(160)]
        return endpoint,mark

    async def test_decoder_loss_requires_fresh_confirmed_idle_and_never_masks_child_failure(self):
        for mode in ("no-mark","stale-mark","child-failed"):
            with self.subTest(mode=mode):
                endpoint,mark=self.endpoint()
                if mode!="no-mark":
                    for _ in range(3):endpoint.observe_carrier(mark)
                if mode=="stale-mark":await asyncio.sleep(.11)
                endpoint.modem.no_carrier.set()
                if mode=="child-failed":endpoint.modem.failure.set()
                with self.assertRaises(CallFailed):await asyncio.wait_for(endpoint.modem_failure(),1)

    async def test_idle_mark_does_not_allow_unlocked_broadband_noise_to_hold_carrier(self):
        endpoint,mark=self.endpoint()
        for _ in range(3):endpoint.observe_carrier(mark)
        endpoint.modem.no_carrier.set();monitor=asyncio.create_task(endpoint.modem_failure())
        try:
            async with asyncio.timeout(1):
                while not endpoint.observations.get("decoder_frame_sync_losses_during_idle_mark"):await asyncio.sleep(0)
            self.assertFalse(monitor.done())
            source=random.Random(5210)
            for _ in range(9):endpoint.observe_carrier([source.randrange(-16000,16001) for _ in range(160)])
            with self.assertRaises(CallFailed) as caught:
                endpoint.observe_carrier([source.randrange(-16000,16001) for _ in range(160)])
            self.assertEqual(str(caught.exception),"minimodem_unsynchronized_media")
        finally:
            monitor.cancel();await asyncio.gather(monitor,return_exceptions=True)


class ConfigurationReviewTests(unittest.TestCase):
    def test_long_call_default_is_finite_and_not_five_minutes(self):
        folder = Path(tempfile.mkdtemp(prefix="coinline-reviewed-config-"))
        file = folder / "settings.json"
        file.write_text(json.dumps({"backend": "serial-at", "serial_device": "/dev/ttyS0", "dial_numbers": {"ncc": "123"}}))
        self.assertEqual(configuration(file)["session_seconds"], 7200)

    def test_child_environment_excludes_unrelated_credentials(self):
        from modem_environment import child_environment
        source = {"PATH": "fixture-path", "SystemRoot": "fixture-system", "LD_LIBRARY_PATH": "fixture-library",
                  "COINLINE_SIP_PASSWORD": "fixture-canary", "GH_TOKEN": "fixture-canary", "DATABASE_PASSWORD": "fixture-canary"}
        value = child_environment(source)
        self.assertEqual(value["PATH"], "fixture-path")
        self.assertEqual(value["SystemRoot"], "fixture-system")
        self.assertEqual(value["LD_LIBRARY_PATH"], "fixture-library")
        self.assertTrue(all("PASSWORD" not in key and "TOKEN" not in key for key in value))

    def test_custom_initialization_cannot_remove_dcd_and_dtr_hangup_policy(self):
        self.assertEqual(modem_serial.initialization_commands({"serial_init": ["AT", "AT&D0"]}),
                         ["AT", "AT&D0", "AT&C1&D2"])

    def test_carrier_acquisition_requires_mark_not_space_or_dial_tone(self):
        for frequency in (440, 2200):
            observer = CarrierObserver()
            tone = [int(10000 * math.sin(math.tau * frequency * i / 8000)) for i in range(160)]
            for _ in range(5):
                self.assertIsNone(observer.push(tone))
            self.assertFalse(observer.active)


class PortableSerialBindingTests(unittest.IsolatedAsyncioTestCase):
    async def test_windows_and_macos_selection_reaches_data_port_and_settings(self):
        import serial
        for platform, device in (("win32", "COM17"), ("darwin", "/dev/cu.fixture")):
            with self.subTest(platform=platform):
                observed = {}
                class Port:
                    def __init__(self, **kwargs):
                        observed.update(kwargs);self.port=None;self.is_open=False;self.cd=True
                        self.queue=deque();self.pending=b"";self.connected=False
                    @property
                    def in_waiting(self):return sum(map(len,self.queue))
                    @property
                    def out_waiting(self):return 0
                    def open(self):observed["actual_selected_device"]=self.port;self.is_open=True
                    def reset_input_buffer(self):observed["input_flushed"]=True
                    def write(self, data):
                        data=bytes(data)
                        if self.connected:self.queue.append(data)
                        else:
                            self.pending+=data
                            while b"\r" in self.pending:
                                command,self.pending=self.pending.split(b"\r",1)
                                observed.setdefault("commands",[]).append(command)
                                if command.startswith(b"ATDT"):self.connected=True;self.queue.append(b"CONNECT 1200\r\n")
                                else:self.queue.append(b"OK\r\n")
                        return len(data)
                    def read(self, size):
                        if not self.queue:return b""
                        data=self.queue.popleft()
                        if len(data)>size:self.queue.appendleft(data[size:])
                        return data[:size]
                    def flush(self):observed["drained"]=True
                    def close(self):self.is_open=False;observed["closed"]=True
                class Channel:
                    async def answer(self):pass
                    async def carrier_on(self):pass
                value={"serial_device":device,"serial_baud":9600,"rtscts":True,"dial_numbers":{"ncc":"123"}}
                with patch.object(modem_serial, "sys", SimpleNamespace(platform=platform)), patch.object(serial, "Serial", Port):
                    endpoint=modem_serial.SerialEndpoint(value)
                    self.assertIsInstance(endpoint,modem_serial.PortableSerialEndpoint)
                    endpoint.check=lambda:None  # OS catalog and I/O are explicitly fixture-backed here.
                    try:
                        await endpoint.open("ncc","2130706433",Channel())
                        payload=bytes(range(256));await endpoint.write(payload)
                        received=b""
                        while len(received)<len(payload):received+=await endpoint.read(4096)
                        self.assertEqual(received,payload)
                        await endpoint.drain()
                    finally:await endpoint.close()
                self.assertEqual(observed["actual_selected_device"],device)
                self.assertEqual(observed["baudrate"],9600)
                self.assertTrue(observed["rtscts"] and observed["drained"] and observed["closed"])
                self.assertEqual(observed["commands"][-2:],[b"AT&C1&D2",b"ATDT123"])


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux PTY controls required")
class SerialReviewTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        import pty, tty
        asyncio.get_running_loop().set_debug(False)
        self.master, self.slave = pty.openpty()
        tty.setraw(self.slave)
        os.set_blocking(self.master, False)
        self.value = {"serial_device": os.ttyname(self.slave), "dial_numbers": {"ncc": "123"},
                      "fixture_pty": True, "carrier_policy": "connect-result-fixture"}
        self.device = modem_serial.SerialEndpoint(self.value)
        self.peer = None

    async def asyncTearDown(self):
        if self.peer:
            self.peer.cancel()
            await asyncio.gather(self.peer, return_exceptions=True)
        await self.device.close()
        os.close(self.master)
        os.close(self.slave)

    async def connect(self):
        async def respond():
            data = b""
            for command in (b"AT", b"ATE0V1", b"AT&C1&D2", b"ATDT123"):
                while b"\r" not in data:
                    try:
                        data += os.read(self.master, 4096)
                    except BlockingIOError:
                        await asyncio.sleep(.001)
                actual, data = data.split(b"\r", 1)
                self.assertEqual(actual, command)
                os.write(self.master, b"\r\nCONNECT 1200\r\n" if command.startswith(b"ATDT") else b"\r\nOK\r\n")
        class Channel:
            async def answer(self): pass
            async def carrier_on(self): pass
        self.peer = asyncio.create_task(respond())
        await asyncio.wait_for(self.device.open("ncc", "2130706433", Channel()), 3)
        await self.peer

    async def test_stale_no_carrier_is_flushed_before_new_at_dialog(self):
        os.write(self.master, b"\r\nNO CARRIER\r\n")
        await self.connect()
        self.assertTrue(self.device.observations["stale_input_flushed"])

    async def test_buffered_bytes_are_delivered_before_dcd_loss(self):
        await self.connect()
        self.device.value["carrier_policy"] = "dcd"
        self.device.signals = lambda: False
        payload = bytes(range(256))
        os.write(self.master, payload)
        await asyncio.sleep(.01)
        self.assertEqual(await self.device.read(4096), payload)
        self.assertEqual(await self.device.read(4096), b"")
        self.assertTrue(self.device.observations["dcd_lost"])

    async def test_write_progress_can_take_longer_than_stall_deadline(self):
        calls = 0
        async def wait_fd(write=False):
            await asyncio.sleep(.3)
        self.device.wait_fd = wait_fd
        def partial(fd, data):
            nonlocal calls
            calls += 1
            if calls % 2:
                raise BlockingIOError()
            return 1
        with patch.object(modem_serial.os, "write", partial):
            await asyncio.wait_for(self.device.write_all(b"12345678", payload=True), 4)
        self.assertEqual(self.device.observations["serial_tx_data_bytes"], 8)

    async def test_serial_output_is_drained_before_hangup(self):
        await self.connect()
        await self.device.write(b"final bytes")
        await asyncio.wait_for(self.device.drain(), 2)
        self.assertTrue(self.device.observations["serial_drain_completed"])


@unittest.skipUnless(sys.platform.startswith("linux"), "Actual POSIX signal and socket workflow required")
class ServerReviewTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        import pty
        asyncio.get_running_loop().set_debug(False)
        self.master, self.slave = pty.openpty()
        os.set_blocking(self.master, False)
        self.folder = Path(tempfile.mkdtemp(prefix="coinline-reviewed-server-"))
        self.ready, self.report = self.folder / "ready.json", self.folder / "calls.jsonl"
        config = self.folder / "config.json"
        config.write_text(json.dumps({"backend": "serial-at", "serial_device": os.ttyname(self.slave),
            "fixture_pty": True, "carrier_policy": "connect-result-fixture", "dial_numbers": {"ncc": "123"},
            "connect_seconds": 3, "session_seconds": 20}))
        self.log = (self.folder / "console.log").open("wb")
        self.process = await asyncio.create_subprocess_exec(sys.executable,
            str(SOURCE / "tools/modem-bridge/modem_bridge.py"), "--config", str(config),
            "--ready", str(self.ready), "--report", str(self.report), stdout=self.log, stderr=self.log)
        async with asyncio.timeout(5):
            while not self.ready.is_file():
                self.assertIsNone(self.process.returncode)
                await asyncio.sleep(.02)
        self.port = json.loads(self.ready.read_text())["port"]
        self.primary_reader, self.primary_writer = await asyncio.open_connection("127.0.0.1", self.port)
        await asyncio.sleep(.02)

    async def asyncTearDown(self):
        self.primary_writer.close()
        await self.primary_writer.wait_closed()
        if self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 2)
            except TimeoutError:
                self.process.kill()
                await self.process.wait()
        self.log.close()
        os.close(self.master)
        os.close(self.slave)

    async def test_sigterm_with_connected_client_finishes_owned_cleanup(self):
        payload = b"ncc:2130706433"
        self.primary_writer.write(struct.pack("<2sBBH", b"CM", 1, 1, len(payload)) + payload)
        await self.primary_writer.drain()
        actual = b""
        async with asyncio.timeout(2):
            while b"AT\r" not in actual:
                try:
                    actual += os.read(self.master, 4096)
                except BlockingIOError:
                    await asyncio.sleep(.001)
        self.process.terminate()
        await asyncio.wait_for(self.process.wait(), 2)
        self.assertEqual(self.process.returncode, 0)
        report = json.loads(self.report.read_text().splitlines()[0])
        self.assertEqual(report["close_cause"], "owned_shutdown")
        self.assertTrue(report["backend_observations"]["serial_fd_closed"])
        self.assertEqual(await self.primary_reader.read(), b"")

    async def test_reset_busy_clients_do_not_close_listener(self):
        for _ in range(20):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(("127.0.0.1", self.port))
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            sock.close()
            await asyncio.sleep(.005)
        reader, writer = await asyncio.open_connection("127.0.0.1", self.port)
        try:
            raw = await asyncio.wait_for(reader.readexactly(7), 1)
            self.assertEqual(raw, b"CM\x01\x04\x01\x00\x01")
            self.assertIsNone(self.process.returncode)
        finally:
            writer.close()
            await writer.wait_closed()


@unittest.skipUnless(sys.platform.startswith("linux") and os.environ.get("COINLINE_TEST_MINIMODEM"),
                     "An explicit actual minimodem executable is required")
class ToolReviewTests(unittest.IsolatedAsyncioTestCase):
    async def test_actual_frame_loss_during_idle_mark_preserves_next_burst_but_refuses_noise(self):
        asyncio.get_running_loop().set_debug(False)
        for encode,decode in ((mulaw_encode,mulaw_decode),(alaw_encode,alaw_decode)):
            with self.subTest(codec=encode.__name__):
                endpoint=SipMinimodemEndpoint({"sip_peer_host":"127.0.0.1","sip_peer_port":5060,
                    "sip_targets":{"ncc":"fixture"},"minimodem_path":os.environ["COINLINE_TEST_MINIMODEM"]})
                modem=endpoint.modem;pump=monitor=None
                try:
                    async with asyncio.timeout(15):
                        await modem.start();monitor=asyncio.create_task(endpoint.modem_failure())
                        async def transfer():
                            while True:
                                samples=[decode(encode(v)) for v in await modem.transmit_audio()]
                                await modem.receive_audio(samples);endpoint.observe_carrier(samples)
                        pump=asyncio.create_task(transfer())
                        async def exact(count):
                            data=b""
                            while len(data)<count:data+=await modem.read(4096)
                            return data
                        await modem.write(b"ACK123");self.assertEqual(await exact(6),b"ACK123")
                        while not endpoint.observations.get("decoder_frame_sync_losses_during_idle_mark"):
                            if pump.done():await pump
                            if monitor.done():await monitor
                            await asyncio.sleep(.005)
                        self.assertFalse(monitor.done())
                        await modem.write(b"END456");self.assertEqual(await exact(6),b"END456")
                        pump.cancel();await asyncio.gather(pump,return_exceptions=True);pump=None
                        source=random.Random(5210);rejected=False
                        for _ in range(80):
                            samples=[decode(encode(source.randrange(-16000,16001))) for _ in range(160)]
                            await modem.receive_audio(samples)
                            try:endpoint.observe_carrier(samples)
                            except CallFailed:
                                rejected=True;break
                            await asyncio.sleep(.001)
                            if monitor.done():
                                with self.assertRaises(CallFailed):await monitor
                                rejected=True;break
                        self.assertTrue(rejected,"Actual unlocked/noisy media must still fail closed")
                finally:
                    for task in (pump,monitor):
                        if task:task.cancel();await asyncio.gather(task,return_exceptions=True)
                    await modem.close()

    async def test_actual_decoder_reports_loss_on_seeded_noise_after_received_data(self):
        asyncio.get_running_loop().set_debug(False)
        for encode,decode in ((mulaw_encode,mulaw_decode),(alaw_encode,alaw_decode)):
            with self.subTest(codec=encode.__name__):
                modem=Minimodem({"minimodem_path":os.environ["COINLINE_TEST_MINIMODEM"]})
                pump=None
                try:
                    async with asyncio.timeout(10):
                        await modem.start()
                        async def transfer():
                            while True:
                                await modem.receive_audio(await modem.transmit_audio())
                        pump=asyncio.create_task(transfer())
                        await modem.write(b"fixture")
                        received=b""
                        while len(received)<7:received+=await modem.read(4096)
                        self.assertEqual(received,b"fixture")
                        pump.cancel();await asyncio.gather(pump,return_exceptions=True);pump=None
                        observer=CarrierObserver()
                        mark=[int(10000*math.sin(math.tau*1200*i/8000)) for i in range(160)]
                        for _ in range(3):observer.push(mark)
                        self.assertTrue(observer.active)
                        source=random.Random(5210)
                        for _ in range(80):
                            noise=[decode(encode(source.randrange(-16000,16001))) for _ in range(160)]
                            self.assertGreater(sum(v*v for v in noise)/len(noise),250000)
                            # This observer intentionally reports media activity, not FSK lock.
                            self.assertIsNone(observer.push(noise))
                            await modem.receive_audio(noise)
                        self.assertTrue(observer.active)
                        await asyncio.wait_for(modem.no_carrier.wait(),3)
                        self.assertTrue(modem.observations["rx_decoder_frame_sync_lost"])
                finally:
                    if pump:pump.cancel();await asyncio.gather(pump,return_exceptions=True)
                    await modem.close()

    async def test_actual_decoder_reports_loss_after_received_data(self):
        asyncio.get_running_loop().set_debug(False)
        modem = Minimodem({"minimodem_path": os.environ["COINLINE_TEST_MINIMODEM"]})
        pump = None
        try:
            async with asyncio.timeout(10):
                await modem.start()
                async def transfer():
                    while True:
                        await modem.receive_audio(await modem.transmit_audio())
                pump = asyncio.create_task(transfer())
                await modem.write(b"fixture")
                received = b""
                while len(received) < 7:
                    received += await modem.read(4096)
                self.assertEqual(received, b"fixture")
                pump.cancel()
                await asyncio.gather(pump, return_exceptions=True)
                pump = None
                for _ in range(60):
                    await modem.receive_audio([0] * 160)
                await asyncio.wait_for(modem.no_carrier.wait(), 3)
                self.assertTrue(modem.observations["rx_decoder_frame_sync_lost"])
        finally:
            if pump:
                pump.cancel()
                await asyncio.gather(pump, return_exceptions=True)
            await modem.close()

    async def test_owned_temporary_paths_are_removed_after_actual_close(self):
        asyncio.get_running_loop().set_debug(False)
        modem = Minimodem({"minimodem_path": os.environ["COINLINE_TEST_MINIMODEM"]})
        try:
            await modem.start()
        finally:
            await modem.close()
        self.assertFalse(modem.directory.exists())

    async def test_tool_environment_and_owned_temporary_path_cleanup(self):
        asyncio.get_running_loop().set_debug(False)
        modem = Minimodem({"minimodem_path": os.environ["COINLINE_TEST_MINIMODEM"]})
        with patch.dict(os.environ, {"COINLINE_SIP_PASSWORD": "fixture-canary", "GH_TOKEN": "fixture-canary"}):
            try:
                await modem.start()
                for child in modem.children:
                    keys = {item.partition(b"=")[0] for item in Path(f"/proc/{child.pid}/environ").read_bytes().split(b"\0")}
                    self.assertNotIn(b"COINLINE_SIP_PASSWORD", keys)
                    self.assertNotIn(b"GH_TOKEN", keys)
            finally:
                await modem.close()
        self.assertFalse(modem.directory.exists())
        self.assertTrue(modem.observations["temporary_audio_paths_removed"])


if __name__ == "__main__": unittest.main()
