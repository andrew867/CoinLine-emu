# SPDX-License-Identifier: GPL-2.0-or-later
"""Local control boundary, distinct from raw NCC application bytes."""
from __future__ import annotations

import asyncio
from enum import IntEnum
import re
import struct

MAX_PAYLOAD = 4096
HEADER = struct.Struct("<2sBBH")


class Kind(IntEnum):
    DIAL = 1
    DATA = 2
    CARRIER = 3
    FAILURE = 4
    ANSWERED = 5


class ProtocolError(ValueError):
    pass


class CallFailed(Exception):
    def __init__(self, cause: str, code: int = 4):
        super().__init__(cause)
        self.cause = cause
        self.code = code


def encode(kind: Kind, payload: bytes = b"") -> bytes:
    if not isinstance(kind, Kind) or not isinstance(payload, bytes) or len(payload) > MAX_PAYLOAD:
        raise ProtocolError("Invalid bridge frame")
    return HEADER.pack(b"CM", 1, kind, len(payload)) + payload


async def read_frame(reader: asyncio.StreamReader) -> tuple[Kind, bytes] | None:
    try:
        header = await reader.readexactly(HEADER.size)
    except asyncio.IncompleteReadError as error:
        if not error.partial:
            return None
        raise ProtocolError("Incomplete bridge header") from error
    magic, version, number, size = HEADER.unpack(header)
    if magic != b"CM" or version != 1 or size > MAX_PAYLOAD:
        raise ProtocolError("Invalid bridge header or payload bound")
    try:
        kind = Kind(number)
        payload = await reader.readexactly(size)
    except (ValueError, asyncio.IncompleteReadError) as error:
        raise ProtocolError("Invalid kind or incomplete payload") from error
    return kind, payload


def parse_dial(payload: bytes) -> tuple[str, str]:
    match = re.fullmatch(rb"(ncc|code):([0-9]{10})", payload)
    if not match:
        raise ProtocolError("Dial requires a known route and exact outpulsed alias")
    return match[1].decode("ascii"), match[2].decode("ascii")


class Channel:
    def __init__(self, writer: asyncio.StreamWriter):
        self.writer = writer
        self.lock = asyncio.Lock()
        self.answered = False
        self.carrier = False

    async def send(self, kind: Kind, payload: bytes = b"") -> None:
        raw = encode(kind, payload)
        async with self.lock:
            self.writer.write(raw)
            await asyncio.wait_for(self.writer.drain(), 5)

    async def answer(self) -> None:
        if self.answered:
            raise ProtocolError("Duplicate answer")
        self.answered = True
        await self.send(Kind.ANSWERED)

    async def carrier_on(self) -> None:
        if not self.answered or self.carrier:
            raise ProtocolError("Carrier requires a new answered call")
        self.carrier = True
        await self.send(Kind.CARRIER, b"\x01")

    async def data(self, payload: bytes) -> None:
        if not self.carrier or not payload:
            raise ProtocolError("Data requires carrier")
        for at in range(0, len(payload), MAX_PAYLOAD):
            await self.send(Kind.DATA, payload[at:at + MAX_PAYLOAD])
