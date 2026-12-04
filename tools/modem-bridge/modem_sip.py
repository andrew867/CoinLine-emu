# SPDX-License-Identifier: GPL-2.0-or-later
"""Direct-peer SIP/G.711 with an external Bell 202 minimodem process pair."""
from __future__ import annotations

import asyncio
import ipaddress
import math
import re
import secrets
import socket
import struct
import time

from modem_minimodem import Minimodem
from modem_protocol import CallFailed


def validate_settings(value):
    path = value.get("minimodem_path", "minimodem")
    if not isinstance(path, str) or not path or "\x00" in path:
        raise ValueError("minimodem_path must name an executable")
    for key in ("sip_peer_host", "sip_bind_host", "sip_advertise_host"):
        address = value.get(key, "127.0.0.1" if key != "sip_peer_host" else "")
        try: parsed = ipaddress.IPv4Address(address)
        except (ipaddress.AddressValueError, TypeError) as error:
            raise ValueError(f"{key} must explicitly name an IPv4 address") from error
        if parsed.is_unspecified or parsed.is_multicast:
            raise ValueError(f"{key} cannot be unspecified or multicast")
    port = value.get("sip_peer_port", 5060)
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid SIP peer port")
    targets = value.get("sip_targets")
    if (not isinstance(targets, dict) or "ncc" not in targets or set(targets) - {"ncc", "code"}
            or any(not isinstance(v, str) or not re.fullmatch(r"[A-Za-z0-9_.!~*'()+-]{1,64}", v) for v in targets.values())):
        raise ValueError("sip_targets requires explicit safe ncc and optional code user parts")
    if value.get("fsk_mode", "bell202-1200") != "bell202-1200":
        raise ValueError("This adapter implements Bell 202 FSK only, not Bell 212A DPSK")


def mulaw_decode(value):
    value = (~value) & 255
    sample = (((value & 15) << 3) + 132) << ((value >> 4) & 7)
    return 132 - sample if value & 128 else sample - 132


def mulaw_encode(sample):
    sign = 128 if sample < 0 else 0
    value = min(32635, abs(int(sample))) + 132
    exponent = 7
    while exponent > 0 and not value & (1 << (exponent + 7)): exponent -= 1
    return (~(sign | exponent << 4 | ((value >> (exponent + 3)) & 15))) & 255


def alaw_decode(value):
    value ^= 0x55
    segment = (value >> 4) & 7
    sample = (value & 15) << 4
    sample += 8 if segment == 0 else 264
    if segment > 1: sample <<= segment - 1
    return sample if value & 128 else -sample


def alaw_encode(sample):
    value = int(sample) >> 3
    mask = 0xd5 if value >= 0 else 0x55
    if value < 0: value = -value - 1
    segment = next((i for i, end in enumerate((31,63,127,255,511,1023,2047,4095)) if value <= end), 8)
    if segment == 8: return 0x7f ^ mask
    return (segment << 4 | ((value >> (1 if segment < 2 else segment)) & 15)) ^ mask


def sip_message(raw):
    if len(raw) > 65535 or b"\r\n\r\n" not in raw:
        raise ValueError("Invalid SIP message boundary")
    head, body = raw.split(b"\r\n\r\n", 1)
    lines = head.decode("ascii").split("\r\n")
    headers = {}
    for line in lines[1:]:
        if not line or line[0].isspace() or ":" not in line:
            raise ValueError("Unsupported folded or malformed SIP header")
        key, value = line.split(":", 1);key = key.lower().strip()
        if key in headers: raise ValueError("Duplicate SIP header")
        headers[key] = value.strip()
    length = headers.get("content-length", "0")
    if not length.isdecimal() or int(length) != len(body) or len(body) > 16384:
        raise ValueError("SIP content length mismatch")
    return lines[0], headers, body


def audio_answer(body):
    lines = body.decode("ascii").replace("\r", "").splitlines()
    media = [i for i, line in enumerate(lines) if line.startswith("m=audio ")]
    if len(media) != 1: raise ValueError("Exactly one audio media section is required")
    at = media[0];end = next((i for i in range(at + 1, len(lines)) if lines[i].startswith("m=")),len(lines))
    section = lines[at:end]
    fields = section[0].split()
    if len(fields) < 4 or fields[2] != "RTP/AVP" or not fields[1].isdecimal():
        raise ValueError("Direct modem audio requires RTP/AVP")
    port = int(fields[1]);payload = next((int(p) for p in fields[3:] if p in ("0", "8")),None)
    if not 1 <= port <= 65535 or payload is None: raise ValueError("A negotiated G.711 codec is required")
    address = next((l[9:] for l in section if l.startswith("c=IN IP4 ")),None)
    if address is None: address = next((l[9:] for l in lines[:at] if l.startswith("c=IN IP4 ")),None)
    parsed = ipaddress.IPv4Address(address)
    if parsed.is_unspecified or parsed.is_multicast: raise ValueError("Invalid audio peer address")
    expected = "PCMU" if payload == 0 else "PCMA"
    mappings = [l for l in section if l.lower().startswith(f"a=rtpmap:{payload} ")]
    if mappings and any(l.split(None,1)[1].upper() not in (expected+"/8000",expected+"/8000/1") for l in mappings):
        raise ValueError("G.711 payload number has a conflicting mapping")
    if any(l.startswith("a=ptime:") and l != "a=ptime:20" for l in section):
        raise ValueError("The current modem media path requires 20 ms packets")
    return str(parsed), port, payload


def rtp_audio(packet, payload_type):
    if len(packet) < 12 or packet[0] >> 6 != 2 or packet[1] & 127 != payload_type:
        raise ValueError("Unexpected RTP header or codec")
    at = 12 + (packet[0] & 15) * 4
    if at > len(packet): raise ValueError("Incomplete RTP CSRC list")
    if packet[0] & 16:
        if at + 4 > len(packet): raise ValueError("Incomplete RTP extension")
        at += 4 + int.from_bytes(packet[at+2:at+4],"big") * 4
        if at > len(packet): raise ValueError("Incomplete RTP extension data")
    end = len(packet)
    if packet[0] & 32:
        padding = packet[-1]
        if not 0 < padding <= end - at: raise ValueError("Invalid RTP padding")
        end -= padding
    raw = packet[at:end]
    if len(raw) != 160: raise ValueError("Modem RTP requires 160 G.711 samples")
    sequence,stamp,ssrc = struct.unpack_from("!HII",packet,2)
    decode = mulaw_decode if payload_type == 0 else alaw_decode
    return sequence,stamp,ssrc,[decode(v) for v in raw]


class CarrierObserver:
    """Acquire mark energy, then monitor media activity, not decoder lock."""
    def __init__(self):
        self.good = self.bad = 0
        self.active = False
        self.mark_frames = 0
        self.mark = False

    def push(self, samples):
        total = sum(v*v for v in samples)
        energy = 0.0
        if total:
            for frequency in (1200,):
                real = sum(v*math.cos(math.tau*frequency*i/8000) for i,v in enumerate(samples))
                imaginary = sum(v*math.sin(math.tau*frequency*i/8000) for i,v in enumerate(samples))
                energy += 2*(real*real+imaginary*imaginary)/(len(samples)*total)
        # Acquire on the expected steady mark, then retain through modulated
        # frames while actual media energy continues. Decoded-byte integrity
        # and RTP continuity are separate checks, not inferred from this gate.
        self.mark = bool(samples) and total/len(samples) >= 250000 and energy >= .65
        self.mark_frames = self.mark_frames + 1 if self.mark else 0
        good = bool(samples) and total/len(samples) >= 250000 and (self.active or self.mark)
        self.good = self.good + 1 if good else 0
        self.bad = 0 if good else self.bad + 1
        if not self.active and self.good >= 3: self.active = True;return "carrier"
        if self.active and self.bad >= 10: self.active = False;return "lost"
        return None


class SipMinimodemEndpoint:
    def __init__(self,value):
        validate_settings(value)
        self.value=value;self.modem=Minimodem(value)
        self.signaling=self.media=None;self.tasks=[]
        self.ready=asyncio.Event();self.done=asyncio.Event();self.bye_ack=asyncio.Event()
        self.queue=asyncio.Queue(maxsize=16);self.failure=None;self.closing=False;self.remote_bye=False
        self.call_id=secrets.token_hex(16);self.local_tag=secrets.token_hex(8);self.branch="z9hG4bK"+secrets.token_hex(8)
        self.observations={"backend":"sip-minimodem","modulation":"Bell202-FSK-1200", "bell212a_dpsk_interoperability_qualified":False,
                           "rtp_tx_packets":0,"rtp_rx_packets":0,"rtp_duplicates_or_late":0}
        self.carrier_observer=CarrierObserver();self.last_media_at=None;self.unsynchronized_frames=0

    def check(self): self.modem.check()

    def request(self,method,cseq,body=b"",branch=None):
        target=getattr(self,"remote_uri",self.uri) if method in ("ACK","BYE") else self.uri
        headers=[f"{method} {target} SIP/2.0",f"Via: SIP/2.0/UDP {self.advertise}:{self.signaling.getsockname()[1]};branch={branch or self.branch};rport",
         f"From: <sip:modem@{self.advertise}>;tag={self.local_tag}",f"To: <{self.uri}>"+getattr(self,"remote_tag",""),
         f"Call-ID: {self.call_id}",f"CSeq: {cseq} {method}",f"Contact: <sip:modem@{self.advertise}:{self.signaling.getsockname()[1]}>","Max-Forwards: 70"]
        if body:headers.append("Content-Type: application/sdp")
        headers.append(f"Content-Length: {len(body)}")
        return ("\r\n".join(headers)+"\r\n\r\n").encode("ascii")+body

    def matching_response(self,headers,method):
        return (headers.get("call-id")==self.call_id and headers.get("cseq")==method
                and self.tag(headers.get("from",""))==self.local_tag
                and re.search(r"(?:^|;)branch="+re.escape(self.branch)+r"(?:;|$)",headers.get("via","")) is not None)

    @staticmethod
    def tag(header):
        match=re.search(r"(?:^|;)tag=([^;\s>]+)(?:;|$)",header)
        return match[1] if match else None

    async def signal_send(self,raw):
        await asyncio.get_running_loop().sock_sendto(self.signaling,raw,self.peer)

    async def invite(self):
        body=("v=0\r\n"+f"o=- 1 1 IN IP4 {self.advertise}\r\ns=modem\r\nc=IN IP4 {self.advertise}\r\nt=0 0\r\n"
         +f"m=audio {self.media.getsockname()[1]} RTP/AVP 0 8\r\na=rtpmap:0 PCMU/8000\r\na=rtpmap:8 PCMA/8000\r\na=ptime:20\r\n").encode()
        request=self.request("INVITE",1,body);delay=.5;provisional=False
        self.invite_started=True;self.invite_final=False
        while True:
            if not provisional:await self.signal_send(request)
            try:raw,address=await asyncio.wait_for(asyncio.get_running_loop().sock_recvfrom(self.signaling,65535),delay)
            except TimeoutError:delay=min(4,delay*2);continue
            if address!=self.peer:continue
            line,headers,sdp=sip_message(raw)
            if not self.matching_response(headers,"1 INVITE"):continue
            match=re.fullmatch(r"SIP/2.0 ([1-6][0-9]{2}) .+",line)
            if not match:continue
            status=int(match[1])
            if status<200:provisional=True;continue
            self.invite_final=True
            tag=re.search(r";tag=([^;\s>]+)",headers.get("to",""))
            if tag:self.remote_tag=";tag="+tag[1]
            if status!=200:
                await self.signal_send(self.request("ACK",1))
                raise CallFailed("sip_status_"+str(status),1 if status in (486,600) else (2 if status in (408,480) else 4))
            # A 2xx establishes a dialog even if its media is unusable. ACK it
            # before refusing the media, then close that dialog with BYE.
            self.observations["sip_answered"]=True
            if not tag or headers.get("content-type","").lower().split(";",1)[0]!="application/sdp":
                await self.signal_send(self.request("ACK",1,branch="z9hG4bK"+secrets.token_hex(8)))
                raise CallFailed("sip_invalid_answer")
            if "record-route" in headers:
                await self.signal_send(self.request("ACK",1,branch="z9hG4bK"+secrets.token_hex(8)))
                raise CallFailed("sip_route_set_not_supported")
            if "contact" in headers:
                contact=re.fullmatch(r"<?(sip:[A-Za-z0-9_.!~*'()+-]+@([0-9.]+)(?::([0-9]+))?)>?",headers["contact"])
                if not contact or contact[2]!=self.peer[0] or int(contact[3] or 5060)!=self.peer[1]:
                    await self.signal_send(self.request("ACK",1,branch="z9hG4bK"+secrets.token_hex(8)))
                    raise CallFailed("sip_contact_route_not_supported")
                self.remote_uri=contact[1]
            await self.signal_send(self.request("ACK",1,branch="z9hG4bK"+secrets.token_hex(8)))
            self.remote_audio_host,self.remote_audio_port,self.codec=audio_answer(sdp)
            self.observations.update(sip_answered=True,negotiated_codec="PCMU" if self.codec==0 else "PCMA",media_scope="Direct UDP peer, 8 kHz mono G.711")
            return

    async def guarded(self,operation):
        try:await operation
        except asyncio.CancelledError:raise
        except Exception as error:
            if self.failure is None:self.failure=error
            self.done.set();self.ready.set()

    async def receive_signaling(self):
        loop=asyncio.get_running_loop()
        while True:
            raw,address=await loop.sock_recvfrom(self.signaling,65535)
            if address!=self.peer:continue
            line,h,_=sip_message(raw)
            if h.get("call-id")!=self.call_id:continue
            if line.startswith("BYE "):
                required=("via","from","to","call-id","cseq")
                if any(k not in h for k in required) or not re.fullmatch(r"[1-9][0-9]* BYE",h["cseq"]):continue
                if self.tag(h["to"])!=self.local_tag:continue
                if self.tag(h["from"])!=getattr(self,"remote_tag","").removeprefix(";tag="):continue
                response="SIP/2.0 200 OK\r\n"+"\r\n".join(f"{k}: {h[k]}" for k in required)+"\r\nContent-Length: 0\r\n\r\n"
                await self.signal_send(response.encode("ascii"));self.remote_bye=True;self.done.set();return
            if line.startswith("SIP/2.0 200 ") and h.get("cseq")=="2 BYE" and self.tag(h.get("from",""))==self.local_tag:self.bye_ack.set()
            if line.startswith("SIP/2.0 200 ") and self.matching_response(h,"1 INVITE"):
                await self.signal_send(self.request("ACK",1,branch="z9hG4bK"+secrets.token_hex(8)))

    def observe_carrier(self,audio):
        self.last_media_at=asyncio.get_running_loop().time()
        result=self.carrier_observer.push(audio)
        if self.carrier_observer.active and not self.modem.decoder_locked.is_set() and not self.carrier_observer.mark:
            self.unsynchronized_frames+=1
        else:self.unsynchronized_frames=0
        # The existing ten-frame media-loss bound also limits activity which
        # has neither an idle mark nor actual decoder frame synchronization.
        if self.unsynchronized_frames>=10:raise CallFailed("minimodem_unsynchronized_media",3)
        return result

    async def receive_media(self,channel):
        loop=asyncio.get_running_loop();expected=None;stamp=None;ssrc=None;pending={};gap_at=None
        while True:
            timeout=max(.001,.1-(loop.time()-gap_at)) if gap_at is not None else .5
            try:packet,address=await asyncio.wait_for(loop.sock_recvfrom(self.media,2048),timeout)
            except TimeoutError as error:raise CallFailed("sip_rtp_sequence_gap" if gap_at is not None else "sip_rtp_timeout",3) from error
            if address!=(self.remote_audio_host,self.remote_audio_port):continue
            seq,at,source,samples=rtp_audio(packet,self.codec)
            if expected is None:expected=seq;stamp=at;ssrc=source
            distance=(seq-expected)&65535
            if source!=ssrc:raise CallFailed("sip_rtp_source_changed")
            if distance>=32768 or seq in pending:
                self.observations["rtp_duplicates_or_late"]+=1;continue
            if distance>8 or at!=(stamp+distance*160)&0xffffffff:raise CallFailed("sip_rtp_discontinuity")
            pending[seq]=samples
            while expected in pending:
                audio=pending.pop(expected);self.observations["rtp_rx_packets"]+=1
                await self.modem.receive_audio(audio)
                carrier=self.observe_carrier(audio)
                if carrier=="carrier":
                    await channel.carrier_on()
                    self.observations.update(carrier_source="1200 Hz mark acquisition, then media energy and decoder-loss monitoring",
                        carrier_retention="media-energy-heuristic", modem_training_qualified=False)
                    self.ready.set()
                elif carrier=="lost":raise CallFailed("sip_fsk_carrier_lost",3)
                expected=(expected+1)&65535;stamp=(stamp+160)&0xffffffff;gap_at=None
            if pending:
                if gap_at is None:gap_at=loop.time()
                if loop.time()-gap_at>.1:raise CallFailed("sip_rtp_sequence_gap",3)

    async def transmit_media(self):
        loop=asyncio.get_running_loop();seq=secrets.randbits(16);stamp=secrets.randbits(32);ssrc=secrets.randbits(32);due=loop.time()
        encode=mulaw_encode if self.codec==0 else alaw_encode
        while True:
            samples=await self.modem.transmit_audio()
            if samples is None:
                return
            payload=bytes(encode(s) for s in samples)
            packet=struct.pack("!BBHII",0x80,self.codec,seq,stamp,ssrc)+payload
            await loop.sock_sendto(self.media,packet,(self.remote_audio_host,self.remote_audio_port))
            self.observations["rtp_tx_packets"]+=1
            seq=(seq+1)&65535;stamp=(stamp+160)&0xffffffff;due+=.02
            lag=loop.time()-due
            if lag>.1:raise CallFailed("sip_transmit_audio_deadline")
            await asyncio.sleep(max(0,due-loop.time()))

    async def decoded(self):
        while True:
            data=await self.modem.read(4096)
            if not data:raise CallFailed("minimodem_decoded_eof")
            await asyncio.wait_for(self.queue.put(data),1)

    async def modem_failure(self):
        while not self.closing:
            failure=asyncio.create_task(self.modem.failure.wait())
            loss=asyncio.create_task(self.modem.no_carrier.wait())
            try:
                done,_=await asyncio.wait((failure,loss),return_when=asyncio.FIRST_COMPLETED)
                if self.closing:return
                if failure in done:raise CallFailed("minimodem_child_failed",3)
                observer=self.carrier_observer
                fresh=self.last_media_at is not None and asyncio.get_running_loop().time()-self.last_media_at<=.1
                if not (fresh and observer.active and observer.mark_frames>=3):
                    raise CallFailed("minimodem_decoder_frame_sync_lost",3)
                self.observations["decoder_frame_sync_losses_during_idle_mark"]=self.observations.get("decoder_frame_sync_losses_during_idle_mark",0)+1
                self.modem.no_carrier.clear()
            finally:
                for task in (failure,loss):
                    if not task.done():task.cancel()
                await asyncio.gather(failure,loss,return_exceptions=True)

    async def open(self,route,alias,channel):
        self.check();target=self.value["sip_targets"].get(route)
        if target is None:raise CallFailed("sip_route_not_configured")
        self.peer=(self.value["sip_peer_host"],self.value.get("sip_peer_port",5060))
        self.advertise=self.value.get("sip_advertise_host",self.value.get("sip_bind_host","127.0.0.1"))
        self.uri=f"sip:{target}@{self.peer[0]}:{self.peer[1]}"
        for name in ("signaling","media"):
            sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.setblocking(False)
            sock.bind((self.value.get("sip_bind_host","127.0.0.1"),0));setattr(self,name,sock)
        await self.modem.start()
        await self.invite();await channel.answer()
        for operation in (self.receive_signaling(),self.receive_media(channel),self.transmit_media(),self.decoded(),self.modem_failure()):
            self.tasks.append(asyncio.create_task(self.guarded(operation)))
        await self.ready.wait()
        if self.failure:raise self.failure

    async def read(self,maximum):
        while self.queue.empty():
            if self.done.is_set():
                if self.failure:raise self.failure
                return b""
            get=asyncio.create_task(self.queue.get());end=asyncio.create_task(self.done.wait())
            try:complete,_=await asyncio.wait((get,end),return_when=asyncio.FIRST_COMPLETED)
            finally:
                for task in (get,end):
                    if not task.done():task.cancel()
                await asyncio.gather(get,end,return_exceptions=True)
            if get in complete:return get.result()
        return self.queue.get_nowait()

    async def write(self,data):await self.modem.write(data)

    async def drain(self):
        await self.modem.drain()

    async def close(self):
        self.closing=True
        if self.signaling is not None and getattr(self,"invite_started",False) and not getattr(self,"invite_final",False):
            try:
                await self.signal_send(self.request("CANCEL",1))
                self.observations["cancel_sent"]=True
                async with asyncio.timeout(.5):
                    while True:
                        raw,address=await asyncio.get_running_loop().sock_recvfrom(self.signaling,65535)
                        if address!=self.peer:continue
                        line,headers,_=sip_message(raw)
                        if headers.get("call-id")!=self.call_id or headers.get("cseq")!="1 INVITE":continue
                        tag=re.search(r";tag=([^;\s>]+)",headers.get("to",""))
                        if tag:self.remote_tag=";tag="+tag[1]
                        if line.startswith("SIP/2.0 487 "):
                            await self.signal_send(self.request("ACK",1));break
                        if line.startswith("SIP/2.0 200 "):
                            await self.signal_send(self.request("ACK",1))
                            await self.signal_send(self.request("BYE",2,branch="z9hG4bK"+secrets.token_hex(8)))
                            self.observations["late_answer_hung_up"]=True;break
            except (OSError,TimeoutError,ValueError):pass
        if self.signaling is not None and self.observations.get("sip_answered") and not self.remote_bye:
            try:
                await self.signal_send(self.request("BYE",2,branch="z9hG4bK"+secrets.token_hex(8)))
                await asyncio.wait_for(self.bye_ack.wait(),.5)
                self.observations["local_bye_acknowledged"]=True
            except (OSError,TimeoutError):self.observations["local_bye_acknowledged"]=False
        for task in self.tasks:
            if not task.done():task.cancel()
        await asyncio.gather(*self.tasks,return_exceptions=True)
        for sock in (self.signaling,self.media):
            if sock is not None:sock.close()
        await self.modem.close()
        self.observations.update(minimodem=self.modem.observations,sockets_closed=True,remote_bye=self.remote_bye)
