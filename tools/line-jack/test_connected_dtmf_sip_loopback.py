# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise connected DTMF through a real SIP dialog and its loopback RTP socket."""

import hashlib
import math
import queue
import re
import socket
import struct
import threading
import time
import unittest
from unittest.mock import patch

import central_office as office

try:
    import pyVoIP  # noqa: F401
except ImportError:
    pyVoIP = None


class LoopbackPeer:
    def __init__(self, telephone_event=False, info=False, send_audio=False,
                 authentication=None, proxy=False, algorithm="MD5", duplicate_challenge=False, scheme="Digest"):
        self.telephone_event = telephone_event
        self.info = info
        self.send_audio = send_audio
        self.authentication = authentication
        self.proxy = proxy
        self.algorithm = algorithm
        self.scheme = scheme
        self.duplicate_challenge = duplicate_challenge
        self.seen = []
        self.admitted = 0
        self.receive_error = None
        self.remote_rtp = None
        self.audio_worker = None
        self.udp_resets = 0
        self.sip = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sip.bind(("127.0.0.1", 0))
        self.sip.settimeout(0.1)
        self.rtp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rtp.bind(("127.0.0.1", 0))
        self.rtp.settimeout(0.1)
        self.requests = queue.Queue()
        self.stop = threading.Event()
        self.worker = threading.Thread(target=self.run, daemon=True)
        self.worker.start()

    @property
    def port(self):
        return self.sip.getsockname()[1]

    def authenticated(self, headers, uri):
        value = headers.get(b"proxy-authorization" if self.proxy else b"authorization", b"").decode()
        fields = {key: val.strip('"') for key, val in
                  re.findall(r'(\w+)=("[^"]*"|[^,\s]+)', value)}
        if (not value.startswith("Digest ") or fields.get("username") != self.authentication[0]
                or fields.get("realm") != "loopback" or fields.get("nonce") != "fixture-nonce"
                or fields.get("uri") != uri or fields.get("algorithm") != self.algorithm
                or fields.get("qop") != "auth" or fields.get("nc") != "00000001"
                or not fields.get("cnonce")):
            return False
        digest = hashlib.md5 if self.algorithm == "MD5" else hashlib.sha256
        first = digest(f"{self.authentication[0]}:loopback:{self.authentication[1]}".encode()).hexdigest()
        second = digest(f"INVITE:{uri}".encode()).hexdigest()
        expected = digest(f"{first}:fixture-nonce:00000001:{fields['cnonce']}:auth:{second}".encode()).hexdigest()
        return fields.get("response") == expected

    def run(self):
        while not self.stop.is_set():
            try:
                packet, peer = self.sip.recvfrom(32768)
            except socket.timeout:
                continue
            except ConnectionResetError:
                # A late response to a closed client can produce a Windows
                # UDP reset. Keep the peer available for the next dialog.
                self.udp_resets += 1
                continue
            except OSError as exc:
                self.receive_error = repr(exc)
                break
            head, _, body = packet.partition(b"\r\n\r\n")
            first, *lines = head.split(b"\r\n")
            method = first.split(b" ", 1)[0]
            headers = {key.lower(): value.strip() for line in lines if b":" in line
                       for key, value in [line.split(b":", 1)]}
            self.requests.put((method, headers, body))
            self.seen.append(method)
            if method == b"ACK":
                if self.send_audio and self.remote_rtp is not None and self.audio_worker is None:
                    self.audio_worker = threading.Thread(target=self.transmit_audio, daemon=True)
                    self.audio_worker.start()
                continue
            if method == b"SIP/2.0":
                continue
            if method not in (b"REGISTER", b"INVITE", b"INFO", b"BYE"):
                continue
            result = b""
            challenge = None
            status = b"SIP/2.0 200 OK"
            if (method == b"INVITE" and self.authentication is not None
                    and not self.authenticated(headers, first.split()[1].decode())):
                status = b"SIP/2.0 407 Proxy Authentication Required" if self.proxy else b"SIP/2.0 401 Unauthorized"
                challenge = ((b"Proxy-Authenticate" if self.proxy else b"WWW-Authenticate") +
                             f': {self.scheme} realm="loopback", nonce="fixture-nonce", algorithm={self.algorithm}, qop="auth"'.encode())
            elif method == b"INVITE":
                self.admitted += 1
                if port := re.search(rb"(?m)^m=audio (\d+) RTP/AVP ", body):
                    self.remote_rtp = ("127.0.0.1", int(port[1]))
                result = (b"v=0\r\no=lab 1 1 IN IP4 127.0.0.1\r\ns=Loopback\r\nc=IN IP4 127.0.0.1\r\nt=0 0\r\n"
                          + f"m=audio {self.rtp.getsockname()[1]} RTP/AVP 0".encode()
                          + (b" 101" if self.telephone_event else b"") + b"\r\na=rtpmap:0 PCMU/8000\r\n"
                          + (b"a=rtpmap:101 telephone-event/8000\r\na=fmtp:101 0-15\r\n" if self.telephone_event else b"")
                          + b"a=sendrecv\r\n")
            to = headers[b"to"]
            if b";tag=" not in to:
                to += b";tag=loopback-peer"
            fields = [status, b"Via: " + headers[b"via"], b"From: " + headers[b"from"],
                      b"To: " + to, b"Call-ID: " + headers[b"call-id"], b"CSeq: " + headers[b"cseq"],
                      f"Contact: <sip:lab@127.0.0.1:{self.port}>".encode(), b"Expires: 300",
                      b"Allow: INVITE, ACK, BYE, INFO"]
            if self.info:
                fields.append(b"Accept: application/sdp, application/dtmf-relay")
            if challenge:
                fields.append(challenge)
            if result:
                fields.append(b"Content-Type: application/sdp")
            fields.append(b"Content-Length: " + str(len(result)).encode())
            response = b"\r\n".join(fields) + b"\r\n\r\n" + result
            self.sip.sendto(response, peer)
            if challenge and self.duplicate_challenge and not any(b"authorization" in key for key in headers):
                self.sip.sendto(response, peer)

    def transmit_audio(self):
        """Provide real far-end PCMU after answer in native firmware probes."""
        sequence, timestamp = 1, 0
        next_packet = time.monotonic()
        while not self.stop.is_set():
            payload = bytes(office.mulaw_encode(round(4000 * math.sin(math.tau * 440 * (timestamp + i) / 8000)))
                            for i in range(160))
            packet = struct.pack("!BBHII", 0x80, 0, sequence, timestamp, 1234) + payload
            try:
                self.rtp.sendto(packet, self.remote_rtp)
            except OSError:
                break
            sequence = (sequence + 1) & 0xffff
            timestamp = (timestamp + 160) & 0xffffffff
            next_packet += 0.020
            self.stop.wait(max(0.0, next_packet - time.monotonic()))

    def close(self):
        self.stop.set()
        self.worker.join(timeout=1)
        if self.audio_worker is not None:
            self.audio_worker.join(timeout=1)
        self.sip.close()
        self.rtp.close()

    def wait_request(self, method, timeout=5):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                item = self.requests.get(timeout=0.1)
            except queue.Empty:
                continue
            if item[0] == method:
                return item
        raise AssertionError(f"Did not observe {method!r} in the loopback dialog")


@unittest.skipIf(pyVoIP is None, "optional SIP runtime is not installed")
class ConnectedDtmfLoopbackTest(unittest.TestCase):
    def test_direct_digest_challenges_and_duplicate_response(self):
        for proxy, algorithm, duplicate in ((False, "MD5", False), (True, "SHA-256", True)):
            with self.subTest(proxy=proxy, algorithm=algorithm, duplicate=duplicate):
                peer = LoopbackPeer(authentication=("lab", "digest-fixture"), proxy=proxy,
                                    algorithm=algorithm, duplicate_challenge=duplicate, send_audio=True)
                route = office.LocalVoiceRoute.from_mapping({"digits": ["6508"], "target": "6508",
                    "port": peer.port, "username": "lab", "password_env": "COINLINE_TEST_SERVICE_PASSWORD"})
                side = office.SipSide(office.PcmBridge(), direct=route)
                with patch.dict(office.os.environ, {"COINLINE_TEST_SERVICE_PASSWORD": "digest-fixture"}):
                    try:
                        side.start()
                        side.dial(route.target)
                        _, original, _ = peer.wait_request(b"INVITE")
                        _, retry, body = peer.wait_request(b"INVITE")
                        peer.wait_request(b"ACK")
                        until = time.monotonic() + 2
                        while not side.answered() and time.monotonic() < until:
                            time.sleep(.01)
                        self.assertTrue(side.answered())
                        self.assertGreaterEqual(peer.admitted, 1)
                        self.assertNotIn(b"REGISTER", peer.seen)
                        self.assertEqual(int(retry[b"cseq"].split()[0]), int(original[b"cseq"].split()[0]) + 1)
                        self.assertNotEqual(retry[b"via"], original[b"via"])
                        self.assertRegex(body, rb"(?m)^m=audio \d+ RTP/AVP 0\r$")
                        self.assertNotIn(b"telephone-event", body)
                        self.assertEqual(side.send_dtmf("A"), "inband")
                        until = time.monotonic() + 2
                        while time.monotonic() < until:
                            if any(abs(v) > 100 for v in side.pcm.take_to_phone_i16(160)):
                                break
                            time.sleep(.01)
                        else:
                            self.fail("Authenticated real RTP audio did not reach the CO")
                        side.hangup()
                        peer.wait_request(b"BYE")
                    finally:
                        side.stop()
                        peer.close()

    def test_direct_digest_missing_or_wrong_credentials_do_not_retry_forever(self):
        for authenticated, password, algorithm, scheme, invites in (
                (False, "wrong-fixture", "MD5", "Digest", 1),
                (True, "wrong-fixture", "MD5", "Digest", 2),
                (True, "digest-fixture", "SHA-512", "Digest", 1),
                (True, "digest-fixture", "MD5", "Basic", 1)):
            with self.subTest(credentials_configured=authenticated, algorithm=algorithm, scheme=scheme):
                peer = LoopbackPeer(authentication=("lab", "digest-fixture"), algorithm=algorithm, scheme=scheme)
                value = {"digits": ["6508"], "target": "6508", "port": peer.port}
                if authenticated:
                    value.update(username="lab", password_env="COINLINE_TEST_SERVICE_PASSWORD")
                side = office.SipSide(office.PcmBridge(), direct=office.LocalVoiceRoute.from_mapping(value))
                with patch.dict(office.os.environ, {"COINLINE_TEST_SERVICE_PASSWORD": password}):
                    try:
                        side.start()
                        side.dial("6508")
                        peer.wait_request(b"INVITE")
                        if invites == 2:
                            peer.wait_request(b"INVITE")
                        time.sleep(.3)
                        self.assertFalse(side.answered())
                        self.assertEqual(peer.admitted, 0)
                        self.assertEqual(peer.seen.count(b"INVITE"), invites)
                        self.assertNotIn(b"REGISTER", peer.seen)
                    finally:
                        side.stop()
                        peer.close()

    def test_direct_service_invite_no_registration_and_pcmu(self):
        peer = LoopbackPeer(send_audio=True)
        pcm = office.PcmBridge()
        route = office.LocalVoiceRoute(("6501", "7095550161"), "6501", peer.port)
        side = office.SipSide(pcm, direct=route)
        try:
            side.start()
            side.dial(route.target)
            method, headers, body = peer.requests.get(timeout=5)
            self.assertEqual(method, b"INVITE")  # direct service has no REGISTER/Digest exchange
            self.assertIn(b"sip:6501@", headers[b"to"])
            self.assertRegex(body, rb"(?m)^m=audio \d+ RTP/AVP 0\r$")
            self.assertNotIn(b"telephone-event", body)
            peer.wait_request(b"ACK")
            until = time.monotonic() + 2
            while not side.answered() and time.monotonic() < until:
                time.sleep(.01)
            self.assertTrue(side.answered())
            self.assertEqual(side.send_dtmf("A"), "inband")
            heard, received = False, False
            until = time.monotonic() + 2
            while time.monotonic() < until and not (heard and received):
                try:
                    packet, source = peer.rtp.recvfrom(4096)
                    decoded = office.pcmu_rtp_payload(packet)
                    if decoded and any(abs(office.mulaw_decode(v)) > 100 for v in decoded[1]):
                        heard = True
                except socket.timeout:
                    pass
                received = received or any(abs(v) > 100 for v in pcm.take_to_phone_i16(160))
            self.assertTrue(heard and received)
            side.hangup()
            peer.wait_request(b"BYE")
        finally:
            side.stop()
            peer.close()

    def run_dialog(self, telephone_event, info, verify):
        peer = LoopbackPeer(telephone_event, info)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.bind(("127.0.0.1", 0))
            bind_port = probe.getsockname()[1]
        env = {"COINLINE_SIP_HOST": "127.0.0.1", "COINLINE_SIP_PORT": str(peer.port),
               "COINLINE_SIP_USER": "lab", "COINLINE_SIP_PASSWORD": "loopback-fixture",
               "COINLINE_SIP_MY_IP": "127.0.0.1", "COINLINE_SIP_LOCAL_PORT": str(bind_port),
               "COINLINE_SIP_PUBLIC_IP": "", "COINLINE_SIP_RTP_PORT": "0",
               "COINLINE_SIP_PEER_ONLY": "0", "COINLINE_SIP_DTMF_MODE": "auto"}
        pcm = office.PcmBridge()
        with patch.dict(office.os.environ, env), patch.object(office, "SIP_DEST", ""):
            side = office.SipSide(pcm)
            try:
                side.start()
                side.dial("1234")
                peer.wait_request(b"INVITE")
                peer.wait_request(b"ACK")
                end = time.monotonic() + 3
                while not side.answered() and time.monotonic() < end:
                    time.sleep(0.02)
                self.assertTrue(side.answered())
                verify(side, peer)
                side.hangup()
                peer.wait_request(b"BYE")
            finally:
                side.stop()
                peer.close()

    def test_negotiated_rtp_events(self):
        def verify(side, peer):
            self.assertEqual(side.send_dtmf("5"), "rtp-event")
            events = []
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline and len(events) < 7:
                try:
                    packet, _ = peer.rtp.recvfrom(8192)
                except socket.timeout:
                    continue
                if len(packet) == 16 and packet[1] & 0x7f == 101:
                    events.append(packet)
            self.assertEqual(len(events), 7)
            self.assertEqual([item[1] for item in events], [0x80 | 101] + [101] * 6)
            self.assertTrue(all(item[4:8] == events[0][4:8] for item in events))
            self.assertEqual([struct.unpack("!BBH", item[12:]) for item in events],
                             [(5, 10, 160), (5, 10, 320), (5, 10, 480), (5, 10, 640),
                              (5, 0x8a, 720), (5, 0x8a, 720), (5, 0x8a, 720)])
        self.run_dialog(True, True, verify)

    def test_explicit_legacy_info_support(self):
        def verify(side, peer):
            self.assertEqual(side.send_dtmf("#"), "info")
            _, headers, body = peer.wait_request(b"INFO")
            self.assertEqual(headers[b"content-type"], b"application/dtmf-relay")
            self.assertEqual(body, b"Signal=#\r\nDuration=90\r\n")
        self.run_dialog(False, True, verify)

    def test_inband_pcm_fallback(self):
        def verify(side, peer):
            self.assertEqual(side.send_dtmf("5"), "inband")
            samples = []
            end = time.monotonic() + 1.2
            while time.monotonic() < end:
                try:
                    packet, _ = peer.rtp.recvfrom(8192)
                except socket.timeout:
                    continue
                if (decoded := office.pcmu_rtp_payload(packet)) is not None:
                    samples.extend(office.mulaw_decode(sample) for sample in decoded[1])
            self.assertGreater(sum(abs(sample) for sample in samples), 100000)
            def power(hz):
                return sum(sample * math.cos(math.tau * hz * i / 8000) for i, sample in enumerate(samples))**2 + \
                       sum(sample * math.sin(math.tau * hz * i / 8000) for i, sample in enumerate(samples))**2
            self.assertGreater(power(770), 10 * power(697))
            self.assertGreater(power(1336), 10 * power(1477))
        self.run_dialog(False, False, verify)


if __name__ == "__main__":
    unittest.main()
