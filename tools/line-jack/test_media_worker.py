# SPDX-License-Identifier: GPL-2.0-or-later
import os
import socket
import struct
import time
import unittest
from pathlib import Path

import central_office as office


WORKER = Path(os.environ.get("COINLINE_MEDIA_WORKER_TEST", ""))


def rtp_packet(sequence, timestamp, sample):
    header = struct.pack("!BBHII", 0x80, 0, sequence, timestamp, 0x12345678)
    return header + bytes([office.mulaw_encode(sample)]) * 160


def check_native_worker_preserves_ordered_samples_without_a_second_playout_delay():
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener,
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as jack_client,
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as rtp,
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as peer,
    ):
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        jack_client.connect(listener.getsockname())
        jack_server, _ = listener.accept()
        with jack_server:
            jack_server.settimeout(1.0)
            rtp.bind(("127.0.0.1", 0))
            peer.bind(("127.0.0.1", 0))
            transport = office.JackTransport(jack_client)
            worker = office.NativeMediaWorker(
                WORKER, rtp, transport, "127.0.0.1", peer.getsockname()[1], trace=True
            ).start()
            try:
                transport.sendall(b"B1\n")
                for offset in range(8):
                    peer.sendto(rtp_packet(100 + offset, 1000 + offset * 160, 2000 + offset), rtp.getsockname())

                frames = []
                controls = []
                pending = b""
                deadline = time.monotonic() + 1.0
                while len(frames) < 8 and time.monotonic() < deadline:
                    pending += jack_server.recv(8192)
                    while b"\n" in pending:
                        line, pending = pending.split(b"\n", 1)
                        if line.startswith(b"W"):
                            frames.append(line)
                        else:
                            controls.append(line)
                assert controls == [b"B1"]
                assert len(frames) == 8
                assert all(len(line) == 1 + 160 * 4 for line in frames)
                expected = [office.mulaw_decode(office.mulaw_encode(2000 + offset))
                            for offset in range(8)]
                assert [struct.unpack("<160h", bytes.fromhex(line[1:].decode()))
                        for line in frames] == [tuple([value] * 160) for value in expected]
            finally:
                worker.stop()
            assert worker.last_returncode == 0
            transport.sendall(b"C1\n")
            pending = b""
            deadline = time.monotonic() + 1.0
            restored = False
            while not restored and time.monotonic() < deadline:
                pending += jack_server.recv(8192)
                while b"\n" in pending:
                    line, pending = pending.split(b"\n", 1)
                    if line == b"C1":
                        restored = True
                        break
            assert restored


class NativeMediaWorkerTest(unittest.TestCase):
    @unittest.skipUnless(WORKER.is_file(), "set COINLINE_MEDIA_WORKER_TEST to the built native helper")
    def test_preserves_samples_controls_and_shutdown(self):
        check_native_worker_preserves_ordered_samples_without_a_second_playout_delay()
