# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise real native-worker ownership across sequential direct SIP calls."""
import os
from pathlib import Path
import socket
import time
import unittest
from unittest.mock import patch

import central_office as office
from test_connected_dtmf_sip_loopback import LoopbackPeer, pyVoIP


WORKER = Path(os.environ.get("COINLINE_MEDIA_WORKER_TEST", ""))


@unittest.skipUnless(pyVoIP is not None and WORKER.is_file(), "requires the SIP runtime and built native helper")
class NativeDirectCallsTest(unittest.TestCase):
    def test_each_dialog_owns_and_stops_its_actual_native_worker(self):
        peer = LoopbackPeer(send_audio=True)
        route = office.LocalVoiceRoute(("2374",), "2374", peer.port)
        # Install the shared SIP hooks before a later call supplies its jack.
        earlier = office.SipSide(office.PcmBridge(), direct=route)
        try:
            earlier.start()
            earlier.stop()
            with socket.socket() as listener, socket.socket() as jack_client:
                listener.bind(("127.0.0.1", 0))
                listener.listen(1)
                jack_client.connect(listener.getsockname())
                jack_server, _ = listener.accept()
                with jack_server, patch.dict(os.environ, {"COINLINE_MEDIA_WORKER": str(WORKER.resolve())}):
                    jack_server.settimeout(2)
                    jack = office.JackTransport(jack_client)
                    workers = []
                    pending = b""
                    for _ in range(2):
                        side = office.SipSide(office.PcmBridge(), direct=route, jack=jack)
                        try:
                            side.start()
                            side.dial(route.target)
                            until = time.monotonic() + 3
                            while side._media_worker is None and time.monotonic() < until:
                                time.sleep(.01)
                            self.assertIsNotNone(side._media_worker,
                                f"worker belongs to the current call; peer_alive={peer.worker.is_alive()} "
                                f"peer_error={getattr(peer, 'receive_error', None)} seen={peer.seen if hasattr(peer, 'seen') else 'unrecorded'}")
                            worker = side._media_worker
                            workers.append(worker)
                            peer.wait_request(b"ACK")
                            jack.sendall(b"B1\n")
                            current_control = current_pcm = False
                            until = time.monotonic() + 2
                            while not current_pcm and time.monotonic() < until:
                                pending += jack_server.recv(8192)
                                while b"\n" in pending:
                                    line, pending = pending.split(b"\n", 1)
                                    if line == b"B1":
                                        current_control = True
                                    elif line.startswith(b"W") and current_control:
                                        self.assertEqual(len(line), 641)
                                        current_pcm = True
                            self.assertTrue(current_control)
                            self.assertTrue(current_pcm, "new PCM must follow this call's B1")
                            side.hangup()
                            peer.wait_request(b"BYE")
                            self.assertEqual(worker.last_returncode, 0)
                            self.assertIsNone(jack._worker)
                        finally:
                            side.stop()
                    self.assertIsNot(workers[0], workers[1])
                    self.assertIsNone(earlier._media_worker)
        finally:
            earlier.stop()
            peer.close()
