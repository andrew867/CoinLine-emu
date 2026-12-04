# SPDX-License-Identifier: GPL-2.0-or-later
"""Bounded minimodem subprocesses with streamable AU audio FIFOs on POSIX."""
from __future__ import annotations

import asyncio
import hashlib
import os
from pathlib import Path
import shutil
import stat
import struct
import tempfile
from modem_environment import child_environment

from modem_protocol import CallFailed

AU = struct.Struct(">6I")
SAMPLE_RATE = 8000
TX_SAMPLE_RATE = 48000


def au_header():
    return AU.pack(0x2e736e64, 24, 0xffffffff, 3, SAMPLE_RATE, 1)


def parse_au_header(raw, expected_rate=SAMPLE_RATE):
    if len(raw) != AU.size:
        raise ValueError("Incomplete AU header")
    magic, offset, size, encoding, rate, channels = AU.unpack(raw)
    if magic != 0x2e736e64 or not 24 <= offset <= 4096 or encoding != 3 or rate != expected_rate or channels != 1:
        raise ValueError("Minimodem audio requires the declared mono signed 16-bit AU rate")
    return offset, size


class Minimodem:
    def __init__(self, value):
        self.value = value
        self.children = []
        self.tasks = []
        self.tx_fd = self.rx_fd = None
        self.tx = self.rx = None
        self.failure = asyncio.Event()
        self.no_carrier = asyncio.Event()
        self.decoder_locked = asyncio.Event()
        self.tx_finished = asyncio.Event()
        self.audio_drained = asyncio.Event()
        self.draining = False
        self.observations = {"implementation": "external-minimodem", "mode": "Bell202-FSK-1200",
                             "bell212a_dpsk_interoperability_qualified": False,
                             "audio_tx_bytes": 0, "audio_rx_bytes": 0,
                             "tx_input_bytes": 0, "rx_output_bytes": 0}

    def check(self):
        if os.name != "posix" or not hasattr(os, "mkfifo"):
            raise ValueError("The live minimodem FIFO adapter requires POSIX")
        path = self.value.get("minimodem_path", "minimodem")
        if not isinstance(path, str) or not path or "\x00" in path:
            raise ValueError("minimodem_path must name an executable")
        resolved = shutil.which(path)
        if not resolved:
            raise ValueError("Install minimodem or configure its explicit executable path")
        self.executable = resolved

    async def wait_fd(self, fd, writing=False):
        loop = asyncio.get_running_loop();ready = loop.create_future()
        def wake():
            if not ready.done(): ready.set_result(None)
        add = loop.add_writer if writing else loop.add_reader
        remove = loop.remove_writer if writing else loop.remove_reader
        add(fd, wake)
        try: await ready
        finally: remove(fd)

    async def exact(self, size):
        result = bytearray()
        while len(result) < size:
            if self.failure.is_set(): raise CallFailed("minimodem_child_failed")
            try: raw = os.read(self.tx_fd, size - len(result))
            except BlockingIOError:
                await self.wait_fd(self.tx_fd)
                continue
            if not raw:
                if self.draining:
                    return bytes(result)
                raise CallFailed("minimodem_audio_eof")
            result.extend(raw)
        return bytes(result)

    async def audio_write(self, data):
        pending = memoryview(data)
        while pending:
            if self.failure.is_set(): raise CallFailed("minimodem_child_failed")
            try: count = os.write(self.rx_fd, pending)
            except BlockingIOError:
                await asyncio.wait_for(self.wait_fd(self.rx_fd, writing=True), 1)
                continue
            if count <= 0: raise CallFailed("minimodem_audio_write_closed")
            self.observations["audio_rx_bytes"] += count
            pending = pending[count:]

    async def stderr(self, process, label):
        content = bytearray()
        pending = bytearray()
        while True:
            raw = await process.stderr.read(1024)
            if not raw: break
            if len(content) + len(raw) > 65536:
                self.observations[label + "_stderr_budget_exceeded"] = True
                self.failure.set()
                return
            content.extend(raw)
            pending.extend(raw)
            while b"\n" in pending:
                line, _, suffix = pending.partition(b"\n")
                pending = bytearray(suffix)
                if label == "rx" and line.startswith(b"### CARRIER "):
                    self.decoder_locked.set()
                if label == "rx" and line.startswith(b"### NOCARRIER "):
                    # This tool reports failed asynchronous frame searches,
                    # including normal mark between bursts, not physical DCD.
                    self.observations["rx_decoder_frame_sync_lost"] = True
                    self.observations["rx_decoder_frame_sync_losses"] = self.observations.get("rx_decoder_frame_sync_losses", 0) + 1
                    self.decoder_locked.clear()
                    self.no_carrier.set()
        self.observations[label + "_stderr_sha256"] = hashlib.sha256(content).hexdigest()
        self.observations[label + "_stderr_bytes"] = len(content)

    async def exited(self, process, label):
        code = await process.wait()
        self.observations[label + "_exit"] = code
        if label == "tx" and code == 0 and self.draining:
            self.tx_finished.set()
        else:
            self.failure.set()

    async def start(self):
        self.check()
        environment = child_environment(os.environ)
        version = await asyncio.create_subprocess_exec(self.executable, "--version", env=environment,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try: stdout, stderr = await asyncio.wait_for(version.communicate(), 3)
        except BaseException:
            if version.returncode is None: version.kill()
            await version.wait()
            raise
        if version.returncode != 0 or len(stdout) + len(stderr) > 65536:
            raise CallFailed("minimodem_version_failed")
        lines=stdout.decode("utf-8", "replace").splitlines()
        if not lines or not lines[0].startswith("minimodem "):
            raise CallFailed("minimodem_version_identity_mismatch")
        self.observations["tool_version"] = lines[0]
        self.observations["tool_executable_sha256"] = hashlib.sha256(Path(self.executable).read_bytes()).hexdigest()
        self.directory = Path(tempfile.mkdtemp(prefix="coinline-modem-"))
        tx_path, rx_path = self.directory / "transmit.au", self.directory / "receive.au"
        self.fifo_paths = (tx_path, rx_path)
        os.mkfifo(tx_path, 0o600);os.mkfifo(rx_path, 0o600)
        # Retain our own ends during startup so either child can open safely.
        self.tx_fd = os.open(tx_path, os.O_RDWR | os.O_NONBLOCK)
        self.rx_fd = os.open(rx_path, os.O_RDWR | os.O_NONBLOCK)
        # The transmitter rounds samples per bit. 48000 / 1200 is exact;
        # 8000 / 1200 is not. Decimate its waveform to the RTP clock below.
        self.tx = await asyncio.create_subprocess_exec(self.executable, "--tx", "--tx-carrier", "--ascii", "--samplerate", str(TX_SAMPLE_RATE),
            "--file", str(tx_path), "1200", stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE, env=environment)
        self.children.append(self.tx)
        self.rx = await asyncio.create_subprocess_exec(self.executable, "--rx", "--ascii", "--samplerate", str(SAMPLE_RATE),
            "--file", str(rx_path), "1200", stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, env=environment)
        self.children.append(self.rx)
        self.tx.stdin.transport.set_write_buffer_limits(high=8192, low=4096)
        for label, process in (("tx", self.tx), ("rx", self.rx)):
            self.tasks.extend([asyncio.create_task(self.stderr(process, label)),
                               asyncio.create_task(self.exited(process, label))])
        # AU's unknown data length permits continuous audio without seeking.
        await self.audio_write(au_header())
        offset, _ = parse_au_header(await asyncio.wait_for(self.exact(AU.size), 5), TX_SAMPLE_RATE)
        if offset > AU.size:
            await asyncio.wait_for(self.exact(offset - AU.size), 1)
        self.observations["au_stream_header_validated"] = True
        # The child now owns its writer. A read-only descriptor lets its real
        # EOF mark the end of a deliberate transmitter drain.
        reader = os.open(tx_path, os.O_RDONLY | os.O_NONBLOCK)
        os.close(self.tx_fd)
        self.tx_fd = reader
        self.observations.update(tx_sample_rate=TX_SAMPLE_RATE, rx_sample_rate=SAMPLE_RATE,
                                 media_sample_rate=SAMPLE_RATE, tx_decimation=6)

    async def transmit_audio(self, samples=160):
        raw = await self.exact(samples * 6 * 2)
        if not raw and self.draining:
            self.audio_drained.set()
            return None
        self.observations["audio_tx_bytes"] += len(raw)
        if len(raw) < samples * 6 * 2:
            if len(raw) % 2:
                raise CallFailed("minimodem_incomplete_audio_sample")
            padding = samples * 6 * 2 - len(raw)
            self.observations["final_audio_padding_bytes"] = padding
            raw += bytes(padding)
        return struct.unpack(">" + "h" * (samples * 6), raw)[::6]

    async def receive_audio(self, samples):
        await self.audio_write(struct.pack(">" + "h" * len(samples), *samples))

    async def write(self, data):
        if self.failure.is_set(): raise CallFailed("minimodem_child_failed")
        self.tx.stdin.write(data)
        drain = asyncio.create_task(self.tx.stdin.drain())
        loop = asyncio.get_running_loop()
        previous = (self.tx.stdin.transport.get_write_buffer_size(), self.observations["audio_tx_bytes"])
        stalled = loop.time()
        try:
            while not drain.done():
                await asyncio.wait((drain,), timeout=.05)
                current = (self.tx.stdin.transport.get_write_buffer_size(), self.observations["audio_tx_bytes"])
                if current[0] < previous[0] or current[1] > previous[1]:
                    stalled = loop.time()
                previous = current
                if loop.time() - stalled > 2:
                    raise CallFailed("minimodem_input_stalled")
            await drain
        finally:
            if not drain.done():
                drain.cancel()
                await asyncio.gather(drain, return_exceptions=True)
        self.observations["tx_input_bytes"] += len(data)

    async def read(self, maximum):
        raw = await self.rx.stdout.read(maximum)
        self.observations["rx_output_bytes"] += len(raw)
        return raw

    async def drain(self):
        self.draining = True
        self.tx.stdin.close()
        await self.tx.stdin.wait_closed()
        await self.tx_finished.wait()
        await self.audio_drained.wait()
        self.observations["transmitter_eof_drained"] = True

    async def close(self):
        for process in self.children:
            if process.returncode is None:
                try: process.terminate()
                except ProcessLookupError: pass
        if self.children:
            try: await asyncio.wait_for(asyncio.gather(*(p.wait() for p in self.children)), 1)
            except TimeoutError:
                for process in self.children:
                    if process.returncode is None:
                        try: process.kill()
                        except ProcessLookupError: pass
                await asyncio.wait_for(asyncio.gather(*(p.wait() for p in self.children)), 1)
        for task in self.tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
        for fd in (self.tx_fd, self.rx_fd):
            if fd is not None: os.close(fd)
        self.tx_fd = self.rx_fd = None
        self.observations["children_stopped"] = all(p.returncode is not None for p in self.children)
        self.observations["fifo_descriptors_closed"] = True
        for path in getattr(self, "fifo_paths", ()):
            if path.exists():
                if not stat.S_ISFIFO(path.lstat().st_mode):
                    raise RuntimeError("Owned modem FIFO was replaced; refusing cleanup")
                path.unlink()
        directory = getattr(self, "directory", None)
        if directory is not None and directory.exists():
            directory.rmdir()
        self.observations["temporary_audio_paths_removed"] = directory is None or not directory.exists()
