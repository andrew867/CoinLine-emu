"""Local control, SIP media fixture and Linux PTY checks, without hardware claims."""
import asyncio
import hashlib
import math
import os
from pathlib import Path
import random
import socket
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/modem-bridge"))
from modem_protocol import Channel, Kind, ProtocolError, CallFailed, encode, parse_dial, read_frame
from modem_bridge import session, configuration
from modem_serial import SerialEndpoint, result_line, validate_settings as serial_settings
from modem_minimodem import au_header, parse_au_header
from modem_sip import (CarrierObserver, SipMinimodemEndpoint, alaw_decode, alaw_encode,
                       audio_answer, mulaw_decode, mulaw_encode, rtp_audio, sip_message,
                       validate_settings as sip_settings)


class ParserTests(unittest.TestCase):
    def test_configuration_deadlines_and_unknown_keys(self):
        import json
        root=Path(tempfile.mkdtemp(prefix="coinline-modem-settings-test-"))
        good={"backend":"serial-at","serial_device":"/dev/ttyS0","dial_numbers":{"ncc":"123"}}
        for i,change in enumerate(({"connect_seconds":300},{"session_seconds":float("nan")},
                                   {"connect_seconds":0},{"serial_buad":1200},{"session_seconds":True})):
            file=root/f"invalid-{i}.json";file.write_text(json.dumps(good|change))
            with self.subTest(change=change),self.assertRaises(ValueError):configuration(file)

    def test_exact_dial(self):
        self.assertEqual(parse_dial(b"ncc:2130706433"), ("ncc", "2130706433"))
        for raw in (b"ncc:123", b"sip:2130706433", b"code:2130706433\n", b"ncc:2130706433\0"):
            with self.subTest(raw=raw), self.assertRaises(ProtocolError): parse_dial(raw)

    def test_serial_result_boundary(self):
        self.assertEqual(result_line(b"CONNECT 1200/V42", b"ATDT1"), "connect")
        self.assertIsNone(result_line(b"payload CONNECT 1200", b"ATDT1"))
        self.assertIsNone(result_line(b"CONNECT 1200\0", b"ATDT1"))
        for raw, code in ((b"BUSY",1),(b"NO ANSWER",2),(b"NO CARRIER",3),(b"ERROR",4)):
            with self.assertRaises(CallFailed) as caught: result_line(raw,b"AT")
            self.assertEqual(caught.exception.code,code)

    def test_serial_configuration_refuses_injection_and_fixture_claim(self):
        good={"serial_device":"/dev/ttyS0", "dial_numbers":{"ncc":"123"}}
        serial_settings(good)
        for change in ({"serial_device":"ttyS0"},{"dial_numbers":{"ncc":"1\rATH"}},
                       {"serial_init":["AT\rATH"]},{"serial_baud":True},
                       {"carrier_policy":"connect-result-fixture"}):
            with self.subTest(change=change), self.assertRaises(ValueError):serial_settings(good|change)

    def test_sip_configuration_refuses_implicit_peer_and_unsupported_mode(self):
        good={"sip_peer_host":"127.0.0.1","sip_targets":{"ncc":"fixture"}}
        sip_settings(good)
        for change in ({"sip_peer_host":"0.0.0.0"},{"sip_peer_host":"hostname"},
                       {"sip_targets":{"ncc":"a\r\nb"}},{"fsk_mode":"bell212"},{"minimodem_path":[]}):
            with self.subTest(change=change),self.assertRaises(ValueError):sip_settings(good|change)

    def test_au_header_requires_actual_format(self):
        self.assertEqual(parse_au_header(au_header()),(24,0xffffffff))
        values=list(struct.unpack(">6I",au_header()))
        for at,value in ((0,0),(1,16),(1,8192),(3,2),(4,48000),(5,2)):
            bad=values.copy();bad[at]=value
            with self.subTest(at=at,value=value),self.assertRaises(ValueError):parse_au_header(struct.pack(">6I",*bad))

    def test_g711_reference_codes_and_quantization(self):
        self.assertEqual([mulaw_decode(v) for v in (0,128,127,255)],[-32124,32124,0,0])
        self.assertEqual([alaw_decode(v) for v in (0x00,0x80,0x55,0xd5)],[-5504,5504,-8,8])
        self.assertEqual(mulaw_encode(0),255);self.assertEqual(alaw_encode(0),0xd5)
        for sample in range(-32000,32001,257):
            self.assertLessEqual(abs(mulaw_decode(mulaw_encode(sample))-sample),1100)
            self.assertLessEqual(abs(alaw_decode(alaw_encode(sample))-sample),1100)

    def test_sip_content_length_and_duplicate_refusals(self):
        self.assertEqual(sip_message(b"SIP/2.0 200 OK\r\nContent-Length: 1\r\n\r\nx")[2],b"x")
        for raw in (b"SIP/2.0 200 OK\r\nContent-Length: 0\r\n\r\nx",
                    b"SIP/2.0 200 OK\r\nContent-Length: 0\r\nContent-Length: 0\r\n\r\n",
                    b"SIP/2.0 200 OK\r\n folded: x\r\n\r\n"):
            with self.assertRaises(ValueError):sip_message(raw)

    def test_sdp_codec_and_rtp_integrity(self):
        body=b"v=0\r\nc=IN IP4 127.0.0.1\r\nm=audio 10000 RTP/AVP 0\r\na=ptime:20\r\n"
        self.assertEqual(audio_answer(body),("127.0.0.1",10000,0))
        for bad in (body.replace(b"RTP/AVP",b"UDP/TLS/RTP/SAVP"),body.replace(b"ptime:20",b"ptime:30"),
                    body+b"a=rtpmap:0 opus/48000\r\n"):
            with self.assertRaises(ValueError):audio_answer(bad)
        packet=struct.pack("!BBHII",128,0,65535,123,12)+b"\xff"*160
        seq,stamp,ssrc,samples=rtp_audio(packet,0)
        self.assertEqual((seq,stamp,ssrc),(65535,123,12));self.assertEqual(samples,[0]*160)
        for bad in (packet[:-1],bytes([64])+packet[1:],packet[:1]+b"\x08"+packet[2:]):
            with self.assertRaises(ValueError):rtp_audio(bad,0)

    def test_carrier_requires_media_and_silence_loses_it(self):
        observer=CarrierObserver()
        for _ in range(5):self.assertIsNone(observer.push([0]*160))
        tone=[int(10000*math.sin(math.tau*1200*i/8000)) for i in range(160)]
        self.assertIsNone(observer.push(tone));self.assertIsNone(observer.push(tone))
        self.assertEqual(observer.push(tone),"carrier")
        # Ordinary modulation must not be mistaken for an idle-mark failure.
        self.assertIsNone(observer.push([10000,-10000]*80))
        for _ in range(9):self.assertIsNone(observer.push([0]*160))
        self.assertEqual(observer.push([0]*160),"lost")


class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_fragmented_frames_and_binary_payload(self):
        reader=asyncio.StreamReader();payload=bytes(range(256))*16
        task=asyncio.create_task(read_frame(reader))
        for part in (encode(Kind.DATA,payload)[:3],encode(Kind.DATA,payload)[3:17],encode(Kind.DATA,payload)[17:]):
            reader.feed_data(part);await asyncio.sleep(0)
        self.assertEqual(await task,(Kind.DATA,payload));reader.feed_eof();self.assertIsNone(await read_frame(reader))

    async def test_malformed_and_partial_refusals(self):
        cases=(b"X",b"XX\x01\x02\x00\x00",b"CM\x02\x02\x00\x00",b"CM\x01\x63\x00\x00",
               b"CM\x01\x02\x01\x10",encode(Kind.DATA,b"ab")[:-1])
        for raw in cases:
            with self.subTest(raw=raw):
                reader=asyncio.StreamReader();reader.feed_data(raw);reader.feed_eof()
                with self.assertRaises(ProtocolError):await read_frame(reader)

    async def test_channel_order(self):
        class Writer:
            def write(self,raw):pass
            async def drain(self):pass
        channel=Channel(Writer())
        with self.assertRaises(ProtocolError):await channel.carrier_on()
        with self.assertRaises(ProtocolError):await channel.data(b"x")
        await channel.answer();await channel.carrier_on()
        with self.assertRaises(ProtocolError):await channel.answer()
        with self.assertRaises(ProtocolError):await channel.carrier_on()


class MemoryJournal:
    def __init__(self):self.rows=[]
    def append(self,row):self.rows.append(row)


class EchoEndpoint:
    def __init__(self,value):self.queue=asyncio.Queue();self.observations={};self.closed=False
    async def open(self,route,alias,channel):
        await channel.answer();await channel.carrier_on()
    async def write(self,data):await self.queue.put(data)
    async def read(self,size):return await self.queue.get()
    async def close(self):self.closed=True


class SessionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().set_debug(False)
        self.journal=MemoryJournal();self.devices=[];self.tasks=[]
        def endpoint(value):
            device=EchoEndpoint(value);self.devices.append(device);return device
        def accept(reader,writer):
            self.tasks.append(asyncio.create_task(session(reader,writer,
                {"backend":"serial-at","connect_seconds":.5,"session_seconds":2},self.journal,endpoint)))
        self.server=await asyncio.start_server(accept,"127.0.0.1",0)
        self.port=self.server.sockets[0].getsockname()[1]

    async def asyncTearDown(self):
        self.server.close();await self.server.wait_closed()
        await asyncio.gather(*self.tasks)

    async def test_actual_loopback_binary_and_eof_cleanup(self):
        reader,writer=await asyncio.open_connection("127.0.0.1",self.port)
        writer.write(encode(Kind.DIAL,b"ncc:2130706433"));await writer.drain()
        self.assertEqual(await read_frame(reader),(Kind.ANSWERED,b""))
        self.assertEqual(await read_frame(reader),(Kind.CARRIER,b"\x01"))
        data=bytes(range(256))*4;writer.write(encode(Kind.DATA,data));await writer.drain()
        self.assertEqual(await read_frame(reader),(Kind.DATA,data))
        writer.close();await writer.wait_closed();await self.tasks[0]
        self.assertTrue(self.devices[0].closed)
        self.assertEqual(self.journal.rows[0]["directions"]["to_modem"],{"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})

    async def test_invalid_first_message_fails_without_opening_carrier(self):
        reader,writer=await asyncio.open_connection("127.0.0.1",self.port)
        writer.write(encode(Kind.DATA,b"not a dial"));await writer.drain()
        self.assertEqual(await read_frame(reader),(Kind.FAILURE,b"\x04"))
        self.assertIsNone(await read_frame(reader));writer.close();await writer.wait_closed()
        await self.tasks[0];self.assertTrue(self.devices[0].closed)

    async def test_session_timeout_is_finite(self):
        reader,writer=await asyncio.open_connection("127.0.0.1",self.port)
        self.assertEqual(await read_frame(reader),(Kind.FAILURE,b"\x04"))
        self.assertIsNone(await read_frame(reader));writer.close();await writer.wait_closed()


@unittest.skipUnless(sys.platform.startswith("linux"),"Linux termios PTY workflow required")
class PtyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):asyncio.get_running_loop().set_debug(False)

    async def test_actual_pty_at_connect_binary_and_restoration(self):
        import pty,termios
        master,slave=pty.openpty();os.set_blocking(master,False)
        original=termios.tcgetattr(slave);device=SerialEndpoint({"serial_device":os.ttyname(slave),
             "dial_numbers":{"ncc":"123"},"fixture_pty":True,"carrier_policy":"connect-result-fixture"})
        class Sink:
            def __init__(self):self.answered=self.carrier=False
            async def answer(self):self.answered=True
            async def carrier_on(self):self.carrier=True
        channel=Sink();payload=bytes(range(256))+b"\r\nNO CARRIER\r\n"
        async def peer():
            pending=b""
            for expected in (b"AT",b"ATE0V1",b"AT&C1&D2",b"ATDT123"):
                while b"\r" not in pending:
                    try:pending+=os.read(master,4096)
                    except BlockingIOError:await asyncio.sleep(.001)
                command,pending=pending.split(b"\r",1);self.assertEqual(command,expected)
                os.write(master,b"\r\nCONNECT 1200\r\n"+payload if command.startswith(b"ATDT") else b"\r\nOK\r\n")
            received=b""
            while len(received)<256:
                try:received+=os.read(master,4096)
                except BlockingIOError:await asyncio.sleep(.001)
            return received
        task=asyncio.create_task(peer())
        try:
            async with asyncio.timeout(5):
                await device.open("ncc","2130706433",channel)
                self.assertTrue(channel.carrier);self.assertFalse(device.observations["dcd_observed"])
                self.assertEqual(await device.read(4096),payload)
                await device.write(bytes(range(256)));self.assertEqual(await task,bytes(range(256)))
                await device.close();self.assertTrue(device.observations["serial_fd_closed"])
                self.assertEqual(termios.tcgetattr(slave),original)
        finally:
            task.cancel();await asyncio.gather(task,return_exceptions=True)
            await device.close();os.close(master);os.close(slave)

    async def test_packaged_process_launcher_real_pty_and_owned_stop(self):
        import json,pty,shutil
        sys.path.insert(0,str(ROOT/"tools/windows/portable"))
        from modem_launcher import ExternalModem, selected_modem
        master,slave=pty.openpty();os.set_blocking(master,False)
        root=Path(tempfile.mkdtemp(prefix="coinline-modem-launch-test-"));app=root/"app";app.mkdir();run=root/"run";run.mkdir()
        for source in (ROOT/"tools/modem-bridge").glob("*.py"):shutil.copyfile(source,app/source.name)
        config={"backend":"serial-at","serial_device":os.ttyname(slave),"fixture_pty":True,
             "carrier_policy":"connect-result-fixture","dial_numbers":{"ncc":"123"},"session_seconds":10,"connect_seconds":3}
        (root/"modem.json").write_text(json.dumps(config))
        value=selected_modem({"mode":"serial-at","config":"modem.json"},root)
        env=dict(os.environ);env["PYTHONDONTWRITEBYTECODE"]="1";external=ExternalModem(value,root,run,env)
        peer=None
        async def respond():
            data=b""
            for expected in (b"AT",b"ATE0V1",b"AT&C1&D2",b"ATDT123"):
                while b"\r" not in data:
                    try:data+=os.read(master,4096)
                    except BlockingIOError:await asyncio.sleep(.001)
                command,data=data.split(b"\r",1);self.assertEqual(command,expected)
                os.write(master,b"\r\nCONNECT 1200\r\n" if command.startswith(b"ATDT") else b"\r\nOK\r\n")
            received=b""
            while len(received)<256:
                try:received+=os.read(master,4096)
                except BlockingIOError:await asyncio.sleep(.001)
            self.assertEqual(received,bytes(range(256)));os.write(master,received)
        child=root/"client.py"
        child.write_text('''import os,socket,struct
s=socket.create_connection(("127.0.0.1",int(os.environ["COINLINE_MODEM_BRIDGE_PORT"])),3);s.settimeout(3)
def frame(kind,data=b""):s.sendall(struct.pack("<2sBBH",b"CM",1,kind,len(data))+data)
def exact(n):
 data=b""
 while len(data)<n:
  chunk=s.recv(n-len(data));assert chunk;data+=chunk
 return data
def read():
 magic,version,kind,n=struct.unpack("<2sBBH",exact(6));assert (magic,version)==(b"CM",1)
 return kind,exact(n)
frame(1,b"ncc:2130706433");assert read()==(5,b"");assert read()==(3,b"\\x01")
payload=bytes(range(256));frame(2,payload);received=b""
while len(received)<len(payload):
 kind,data=read();assert kind==2;received+=data
assert received==payload;s.close()
''')
        try:
            async with asyncio.timeout(15):
                await asyncio.to_thread(external.__enter__)
                self.assertEqual(env["COINLINE_MODEM_TRANSPORT"],"bridge-v1")
                peer=asyncio.create_task(respond())
                result=await asyncio.to_thread(external.run,[sys.executable,str(child)],cwd=root,env=env)
                self.assertEqual(result.returncode,0);await peer
                # Wait for the actual session report before releasing the process.
                report=run/"modem-calls.jsonl"
                while not report.is_file() or not report.stat().st_size:await asyncio.sleep(.01)
                row=json.loads(report.read_text().splitlines()[0])
                self.assertEqual(row["directions"]["to_modem"]["bytes"],256)
                self.assertEqual(row["directions"]["from_modem"]["bytes"],256)
                self.assertTrue(row["backend_observations"]["serial_fd_closed"])
                self.assertFalse(row["physical_hardware_qualified"])
        finally:
            await asyncio.to_thread(external.__exit__)
            if peer:peer.cancel();await asyncio.gather(peer,return_exceptions=True)
            os.close(master);os.close(slave)
        self.assertIsNotNone(external.process.returncode)

    async def test_pty_failure_hangup_and_next_dial(self):
        import pty
        master,slave=pty.openpty();os.set_blocking(master,False)
        value={"serial_device":os.ttyname(slave),"dial_numbers":{"ncc":"123"},"fixture_pty":True,
               "carrier_policy":"connect-result-fixture","serial_init":["AT"]}
        class Sink:
            def __init__(self):self.carrier=False
            async def answer(self):pass
            async def carrier_on(self):self.carrier=True
        async def peer(result):
            data=b""
            for expected,reply in ((b"AT",b"OK"),(b"AT&C1&D2",b"OK"),(b"ATDT123",result)):
                while b"\r" not in data:
                    try:data+=os.read(master,4096)
                    except BlockingIOError:await asyncio.sleep(.001)
                command,data=data.split(b"\r",1);self.assertEqual(command,expected);os.write(master,b"\r\n"+reply+b"\r\n")
        try:
            for result,code in ((b"BUSY",1),(b"NO ANSWER",2),(b"NO CARRIER",3),(b"ERROR",4),(b"CONNECT 1200",None)):
                device=SerialEndpoint(value);sink=Sink();task=asyncio.create_task(peer(result))
                try:
                    async with asyncio.timeout(3):
                        if code is None:
                            await device.open("ncc","2130706433",sink);self.assertTrue(sink.carrier)
                        else:
                            with self.assertRaises(CallFailed) as caught:await device.open("ncc","2130706433",sink)
                            self.assertEqual(caught.exception.code,code);self.assertFalse(sink.carrier)
                        await task
                finally:
                    task.cancel();await asyncio.gather(task,return_exceptions=True);await device.close()
        finally:os.close(master);os.close(slave)


class FakeMinimodem:
    """Lifecycle fixture only, provides no FSK byte interoperability evidence."""
    def __init__(self):
        self.failure=asyncio.Event();self.no_carrier=asyncio.Event();self.decoder_locked=asyncio.Event();self.decoder_locked.set()
        self.queue=asyncio.Queue();self.observations={};self.closed=False
    def check(self):pass
    async def start(self):pass
    async def transmit_audio(self):return [0]*160
    async def receive_audio(self,audio):pass
    async def write(self,data):await self.queue.put(data)
    async def read(self,size):return await self.queue.get()
    async def close(self):self.closed=True


class SipFixtureTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # Match the production loop. Asyncio debug traceback collection on a
        # mounted source tree can itself exceed the real 20 ms media budget.
        asyncio.get_running_loop().set_debug(False)
        self.signal=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);self.signal.setblocking(False);self.signal.bind(("127.0.0.1",0))
        self.media=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);self.media.setblocking(False);self.media.bind(("127.0.0.1",0))
        self.ep=SipMinimodemEndpoint({"sip_peer_host":"127.0.0.1","sip_peer_port":self.signal.getsockname()[1],"sip_targets":{"ncc":"fixture"}})
        self.ep.modem=FakeMinimodem();self.events=[];self.peer_tasks=[]
        outer=self
        class Sink:
            async def answer(self):outer.events.append("answered")
            async def carrier_on(self):outer.events.append("carrier")
        self.channel=Sink()

    async def asyncTearDown(self):
        await self.ep.close()
        for task in self.peer_tasks:task.cancel()
        await asyncio.gather(*self.peer_tasks,return_exceptions=True)
        self.signal.close();self.media.close()

    def response(self,h,status,body=b""):
        return (f"SIP/2.0 {status}\r\n"+"\r\n".join(f"{k}: {h[k]}"+(";tag=fixture" if k=="to" else "") for k in ("via","from","to","call-id","cseq"))+
          f"\r\nContact: <sip:answer@127.0.0.1:{self.signal.getsockname()[1]}>\r\nContent-Type: application/sdp\r\nContent-Length: {len(body)}\r\n\r\n").encode()+body

    async def receive(self):
        raw,address=await asyncio.wait_for(asyncio.get_running_loop().sock_recvfrom(self.signal,65535),2)
        return (*sip_message(raw),address)

    async def answered_peer(self,send_media=True):
        loop=asyncio.get_running_loop();line,h,body,client=await self.receive();self.assertTrue(line.startswith("INVITE "))
        host,port,_=audio_answer(body)
        sdp=f"v=0\r\nc=IN IP4 127.0.0.1\r\nm=audio {self.media.getsockname()[1]} RTP/AVP 0\r\na=ptime:20\r\n".encode()
        await loop.sock_sendto(self.signal,self.response(h,"200 OK",sdp),client)
        line,_,_,_=await self.receive();self.assertTrue(line.startswith("ACK sip:answer@"))
        if send_media:
            tone=bytes(mulaw_encode(int(10000*math.sin(math.tau*1200*i/8000))) for i in range(160))
            for seq in range(6):
                await loop.sock_sendto(self.media,struct.pack("!BBHII",128,0,seq,seq*160,111)+tone,(host,port));await asyncio.sleep(.02)
        return client,h

    async def test_real_udp_answer_carrier_gate_and_binary_fixture(self):
        task=asyncio.create_task(self.answered_peer());self.peer_tasks.append(task)
        await asyncio.wait_for(self.ep.open("ncc","2130706433",self.channel),2)
        self.assertEqual(self.events,["answered","carrier"])
        await self.ep.write(bytes(range(256)));self.assertEqual(await self.ep.read(4096),bytes(range(256)))
        client,h=await task
        # Remote BYE uses the actual dialog tags, unrelated traffic is ignored.
        bye=("BYE sip:modem@127.0.0.1 SIP/2.0\r\nVia: SIP/2.0/UDP 127.0.0.1;branch=z9hG4bKpeer\r\n"
             +f"From: {h['to']};tag=fixture\r\nTo: {h['from']}\r\nCall-ID: {h['call-id']}\r\nCSeq: 2 BYE\r\nContent-Length: 0\r\n\r\n").encode()
        await asyncio.get_running_loop().sock_sendto(self.signal,bye,client)
        self.assertEqual(await asyncio.wait_for(self.ep.read(4096),1),b"")
        line,_,_,_=await self.receive();self.assertEqual(line,"SIP/2.0 200 OK")
        await self.ep.close();self.assertTrue(self.ep.modem.closed)

    async def test_sip_200_without_audio_never_asserts_carrier(self):
        task=asyncio.create_task(self.answered_peer(False));self.peer_tasks.append(task)
        with self.assertRaises(CallFailed):await asyncio.wait_for(self.ep.open("ncc","2130706433",self.channel),2)
        self.assertEqual(self.events,["answered"])
        await task

    async def test_seeded_broadband_noise_over_rtp_does_not_acquire_carrier(self):
        async def peer():
            loop=asyncio.get_running_loop()
            line,h,body,client=await self.receive();self.assertTrue(line.startswith("INVITE "))
            host,port,_=audio_answer(body)
            sdp=f"v=0\r\nc=IN IP4 127.0.0.1\r\nm=audio {self.media.getsockname()[1]} RTP/AVP 0\r\na=ptime:20\r\n".encode()
            await loop.sock_sendto(self.signal,self.response(h,"200 OK",sdp),client)
            line,_,_,_=await self.receive();self.assertTrue(line.startswith("ACK "))
            source=random.Random(5210)
            for seq in range(30):
                noise=[source.randrange(-16000,16001) for _ in range(160)]
                self.assertGreater(sum(v*v for v in noise)/len(noise),250000)
                payload=bytes(mulaw_encode(v) for v in noise)
                await loop.sock_sendto(self.media,struct.pack("!BBHII",128,0,seq,seq*160,111)+payload,(host,port))
                await asyncio.sleep(.02)
        task=asyncio.create_task(peer());self.peer_tasks.append(task)
        with self.assertRaises(CallFailed) as caught:
            await asyncio.wait_for(self.ep.open("ncc","2130706433",self.channel),3)
        await task
        self.assertEqual(str(caught.exception),"sip_rtp_timeout")
        self.assertEqual(self.ep.observations["rtp_rx_packets"],30)
        self.assertEqual(self.events,["answered"])

    async def test_busy_maps_to_busy_without_carrier(self):
        async def peer():
            _,h,_,client=await self.receive()
            await asyncio.get_running_loop().sock_sendto(self.signal,self.response(h,"486 Busy Here"),client)
            line,_,_,_=await self.receive();self.assertTrue(line.startswith("ACK "))
        task=asyncio.create_task(peer());self.peer_tasks.append(task)
        with self.assertRaises(CallFailed) as error:await asyncio.wait_for(self.ep.open("ncc","2130706433",self.channel),2)
        self.assertEqual(error.exception.code,1);self.assertEqual(self.events,[]);await task

    async def test_response_identity_is_exact(self):
        self.ep.local_tag="known";self.ep.branch="z9hG4bKknown"
        h={"call-id":self.ep.call_id,"cseq":"1 INVITE","from":"<sip:x>;tag=known","via":"SIP/2.0/UDP x;branch=z9hG4bKknown;rport"}
        self.assertTrue(self.ep.matching_response(h,"1 INVITE"))
        self.assertFalse(self.ep.matching_response(h|{"from":"<sip:x>;tag=knownextra"},"1 INVITE"))
        self.assertFalse(self.ep.matching_response(h|{"via":h["via"].replace("known;","knownextra;")},"1 INVITE"))

    async def test_cancel_unanswered_call_and_ack_final_response(self):
        received=asyncio.Event()
        async def peer():
            line,h,_,client=await self.receive();self.assertTrue(line.startswith("INVITE "))
            await asyncio.get_running_loop().sock_sendto(self.signal,self.response(h,"180 Ringing"),client)
            received.set()
            line,_,_,_=await self.receive();self.assertTrue(line.startswith("CANCEL "))
            await asyncio.get_running_loop().sock_sendto(self.signal,self.response(h,"487 Request Terminated"),client)
            line,_,_,_=await self.receive();self.assertTrue(line.startswith("ACK "))
        task=asyncio.create_task(peer());self.peer_tasks.append(task)
        opened=asyncio.create_task(self.ep.open("ncc","2130706433",self.channel))
        await asyncio.wait_for(received.wait(),1);opened.cancel();await asyncio.gather(opened,return_exceptions=True)
        await self.ep.close();await task
        self.assertEqual(self.events,[]);self.assertTrue(self.ep.observations["cancel_sent"])

    async def test_rtp_gap_fails_with_missing_packet(self):
        # Exercise actual UDP input without substituting a completed byte stream.
        self.ep.media=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.ep.media.setblocking(False);self.ep.media.bind(("127.0.0.1",0))
        self.ep.remote_audio_host,self.ep.remote_audio_port=self.media.getsockname();self.ep.codec=0
        task=asyncio.create_task(self.ep.receive_media(self.channel))
        for seq in (0,2):
            packet=struct.pack("!BBHII",128,0,seq,seq*160,111)+b"\xff"*160
            await asyncio.get_running_loop().sock_sendto(self.media,packet,self.ep.media.getsockname())
        with self.assertRaises(CallFailed) as error:await asyncio.wait_for(task,1)
        self.assertEqual(error.exception.cause,"sip_rtp_sequence_gap")


@unittest.skipUnless(sys.platform.startswith("linux") and os.environ.get("COINLINE_TEST_MINIMODEM"),
                     "An explicit real minimodem executable is required")
class ActualMinimodemTests(unittest.IsolatedAsyncioTestCase):
    async def test_actual_binary_through_pcmu_and_pcma(self):
        from modem_minimodem import Minimodem
        asyncio.get_running_loop().set_debug(False)
        for codec,encode_sample,decode_sample in (("PCMU",mulaw_encode,mulaw_decode),("PCMA",alaw_encode,alaw_decode)):
            with self.subTest(codec=codec):
                modem=Minimodem({"minimodem_path":os.environ["COINLINE_TEST_MINIMODEM"]})
                transfer=None
                try:
                    async with asyncio.timeout(15):
                        await modem.start();payload=bytes(range(256))*2
                        async def pump():
                            for _ in range(20):
                                audio=await modem.transmit_audio()
                                await modem.receive_audio([decode_sample(encode_sample(v)) for v in audio])
                            await modem.write(payload)
                            while True:
                                audio=await modem.transmit_audio()
                                await modem.receive_audio([decode_sample(encode_sample(v)) for v in audio])
                        transfer=asyncio.create_task(pump());received=b""
                        while len(received)<len(payload):received+=await modem.read(4096)
                        self.assertEqual(received,payload)
                finally:
                    if transfer:
                        transfer.cancel();await asyncio.gather(transfer,return_exceptions=True)
                    await modem.close()
                self.assertTrue(modem.observations["children_stopped"])
                self.assertTrue(modem.observations["fifo_descriptors_closed"])
                self.assertTrue(modem.observations["temporary_audio_paths_removed"])


@unittest.skipUnless(sys.platform.startswith("linux") and os.environ.get("COINLINE_TEST_MINIMODEM"),
                     "An explicit real minimodem executable is required")
class ActualSipMinimodemTests(unittest.IsolatedAsyncioTestCase):
    async def test_actual_sip_pcmu_fsk_binary_and_local_bye(self):
        from modem_minimodem import Minimodem
        asyncio.get_running_loop().set_debug(False)
        loop=asyncio.get_running_loop();signal=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        media=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        for sock in (signal,media):sock.setblocking(False);sock.bind(("127.0.0.1",0))
        executable=os.environ["COINLINE_TEST_MINIMODEM"]
        endpoint=SipMinimodemEndpoint({"sip_peer_host":"127.0.0.1","sip_peer_port":signal.getsockname()[1],
             "sip_targets":{"ncc":"fixture"},"minimodem_path":executable})
        peer=Minimodem({"minimodem_path":executable});tasks=[];events=[];bye_seen=asyncio.Event();phases=[]
        outgoing=bytes(range(256));incoming=bytes(reversed(range(256)))
        class Sink:
            async def answer(self):events.append("answered")
            async def carrier_on(self):events.append("carrier")
        async def serve():
            phases.append(("peer_wait_invite",loop.time()))
            raw,client=await loop.sock_recvfrom(signal,65535);line,h,body=sip_message(raw)
            self.assertTrue(line.startswith("INVITE "));host,port,_=audio_answer(body)
            sdp=f"v=0\r\nc=IN IP4 127.0.0.1\r\nm=audio {media.getsockname()[1]} RTP/AVP 0\r\na=ptime:20\r\n".encode()
            response=("SIP/2.0 200 OK\r\n"+"\r\n".join(f"{k}: {h[k]}"+(";tag=actual-fixture" if k=="to" else "") for k in ("via","from","to","call-id","cseq"))+
                 f"\r\nContact: <sip:fixture@127.0.0.1:{signal.getsockname()[1]}>\r\nContent-Type: application/sdp\r\nContent-Length: {len(sdp)}\r\n\r\n").encode()+sdp
            await peer.start();phases.append(("peer_modem_started",loop.time()))
            first_audio=await peer.transmit_audio();phases.append(("peer_first_audio",loop.time()))
            await loop.sock_sendto(signal,response,client)
            raw,_=await loop.sock_recvfrom(signal,65535);self.assertTrue(sip_message(raw)[0].startswith("ACK "))
            phases.append(("peer_received_ack",loop.time()))
            async def tx():
                seq=0;due=loop.time()
                while True:
                    audio=first_audio if seq==0 else await peer.transmit_audio()
                    await loop.sock_sendto(media,struct.pack("!BBHII",128,0,seq,seq*160,222)+bytes(mulaw_encode(v) for v in audio),(host,port))
                    seq+=1;due+=.02;await asyncio.sleep(max(0,due-loop.time()))
            async def rx():
                while True:
                    raw,_=await loop.sock_recvfrom(media,2048)
                    _,_,_,audio=rtp_audio(raw,0);await peer.receive_audio(audio)
            tasks.extend([asyncio.create_task(tx()),asyncio.create_task(rx())])
            await asyncio.sleep(.4);await peer.write(incoming)
            while True:
                raw,_=await loop.sock_recvfrom(signal,65535);line,headers,_=sip_message(raw)
                if line.startswith("BYE "):
                    reply=("SIP/2.0 200 OK\r\n"+"\r\n".join(f"{k}: {headers[k]}" for k in ("via","from","to","call-id","cseq"))+"\r\nContent-Length: 0\r\n\r\n").encode()
                    await loop.sock_sendto(signal,reply,client);bye_seen.set();return
        server=asyncio.create_task(serve())
        try:
            async with asyncio.timeout(20):
                await endpoint.open("ncc","2130706433",Sink());self.assertEqual(events,["answered","carrier"])
                await endpoint.write(outgoing)
                a=b"";b=b""
                while len(a)<len(incoming):a+=await endpoint.read(4096)
                while len(b)<len(outgoing):b+=await peer.read(4096)
                self.assertEqual(a,incoming);self.assertEqual(b,outgoing)
                await endpoint.drain()
                self.assertTrue(endpoint.modem.observations["transmitter_eof_drained"])
                await endpoint.close();await bye_seen.wait();await server
                self.assertTrue(endpoint.observations["local_bye_acknowledged"])
        except BaseException:
            import json
            path=ROOT/"build-modem-transports/actual-sip-failure-v1.json"
            if path.parent.is_dir():
                path.write_text(json.dumps({"phases":phases,"events":events,"endpoint":endpoint.observations,
                  "peer":peer.observations,"server_error":repr(server.exception()) if server.done() and not server.cancelled() else None,
                  "task_errors":[repr(t.exception()) for t in tasks if t.done() and not t.cancelled()]},indent=2))
            raise
        finally:
            server.cancel()
            for task in tasks:task.cancel()
            await asyncio.gather(server,*tasks,return_exceptions=True)
            await endpoint.close();await peer.close();signal.close();media.close()
        self.assertTrue(endpoint.modem.observations["children_stopped"])
        self.assertTrue(peer.observations["children_stopped"])


if __name__ == "__main__":unittest.main()
