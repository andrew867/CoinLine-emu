#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Generate a deterministic, non-network 8 kHz CAS/CONNECT line stimulus."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct


RATE = 8000
CONNECT = bytes.fromhex("84 05 01 8E 00 86 00 62")
REGISTERED_FRAME_MANIFEST = (Path(__file__).resolve().parents[2]
                             / "fixtures" / "adsi" / "registered-frames.json")


def registered_frames(path=REGISTERED_FRAME_MANIFEST):
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if document.get("schema") != "coinline.adsi.registered-frames.v1":
        raise ValueError("unsupported registered ADSI frame manifest")
    frames = {}
    for name, record in document.get("frames", {}).items():
        if not isinstance(name, str) or not isinstance(record, dict):
            raise ValueError("invalid registered ADSI frame record")
        try:
            frame = bytes.fromhex(record["hex"])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"invalid registered ADSI frame bytes: {name}") from error
        if (type(record.get("bytes")) is not int or record["bytes"] != len(frame)
                or len(frame) < 3 or frame[0] != 0x84 or frame[1] + 3 != len(frame)
                or sum(frame) % 256 != 0
                or record.get("sha256") != hashlib.sha256(frame).hexdigest()):
            raise ValueError(f"registered ADSI frame integrity mismatch: {name}")
        frames[name] = frame
    if not frames or frames.get("connect") != CONNECT:
        raise ValueError("registered ADSI CONNECT frame is missing or changed")
    return frames


def bell202(frame):
    if len(frame) < 3 or frame[0] != 0x84 or frame[1] + 3 != len(frame) or sum(frame) % 256:
        raise ValueError("ADSI frame length or checksum is invalid")
    symbols = [1] * 180
    for octet in frame:
        symbols.extend([0, *((octet >> bit) & 1 for bit in range(8)), 1])
    symbols.extend([1] * 12)
    phase = 0.0
    samples = []
    for i in range((len(symbols) * RATE + 1199) // 1200):
        phase += math.tau * (1200 if symbols[i * 1200 // RATE] else 2200) / RATE
        samples.append(round(3800 * math.sin(phase)))
    return samples


def transfer_samples(frame, gap_ms=320):
    if not 0 <= gap_ms <= 2000:
        raise ValueError("gap must be between zero and 2000 ms")
    samples = [round(2600 * (math.sin(math.tau * 2130 * i / RATE) +
                             math.sin(math.tau * 2750 * i / RATE))) for i in range(680)]
    samples.extend([0] * (gap_ms * 8))
    samples.extend(bell202(frame))
    return samples


def conversation(frames, gap_ms=320, inter_transfer_ms=2000):
    if not frames:
        raise ValueError("select at least one registered ADSI frame")
    if not 500 <= inter_transfer_ms <= 5000:
        raise ValueError("inter-transfer gap must be between 500 and 5000 ms")
    samples = [0] * RATE
    events = []
    for index, frame in enumerate(frames):
        start = len(samples)
        samples.extend(transfer_samples(frame, gap_ms))
        events.append({
            "ordinal": index + 1,
            "frame_bytes": len(frame),
            "frame_sha256": hashlib.sha256(frame).hexdigest(),
            "transfer_start": start,
            "transfer_end": len(samples),
        })
        samples.extend([0] * (inter_transfer_ms * 8))
    raw = struct.pack(f"<{len(samples)}h", *samples)
    return raw, {
        "sample_rate": RATE,
        "samples": len(samples),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "events": events,
    }


def stimulus(gap_ms=320, connect_pcm=None, frame=CONNECT):
    if not 0 <= gap_ms <= 2000:
        raise ValueError("gap must be between zero and 2000 ms")
    samples = [0] * RATE
    cas_start = len(samples)
    samples.extend(round(2600 * (math.sin(math.tau * 2130 * i / RATE) +
                                 math.sin(math.tau * 2750 * i / RATE))) for i in range(680))
    cas_end = len(samples)
    samples.extend([0] * (gap_ms * 8))
    fsk_start = len(samples)
    if connect_pcm is None:
        samples.extend(bell202(frame))
    else:
        if frame != CONNECT:
            raise ValueError("captured PCM cannot be combined with a different ADSI frame")
        if not connect_pcm or len(connect_pcm) % 2 or len(connect_pcm) > 4 * RATE:
            raise ValueError("captured CONNECT must contain up to two seconds of signed 8 kHz PCM")
        samples.extend(value[0] for value in struct.iter_unpack("<h", connect_pcm))
    fsk_end = len(samples)
    samples.extend([0] * (2 * RATE))
    raw = struct.pack(f"<{len(samples)}h", *samples)
    return raw, {"sample_rate": RATE, "samples": len(samples), "cas_start": cas_start,
                 "cas_end": cas_end, "fsk_segment_start": fsk_start,
                 "fsk_segment_end": fsk_end, "sha256": hashlib.sha256(raw).hexdigest(),
                 "frame_bytes": len(frame), "frame_sha256": hashlib.sha256(frame).hexdigest(),
                 "connect_source": "captured PCM" if connect_pcm is not None else "synthetic Bell 202"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gap-ms", type=int, default=320)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--connect-pcm", type=Path,
                        help="optional local captured CONNECT segment, including any silence")
    source.add_argument("--registered-frame", choices=sorted(registered_frames()), default="connect",
                        help="integrity-checked ADSI frame to encode")
    source.add_argument("--registered-sequence",
                        help="comma-separated registered frames with real CAS/FSK gaps")
    args = parser.parse_args()
    registry = registered_frames()
    if args.registered_sequence:
        names = args.registered_sequence.split(",")
        if any(name not in registry for name in names):
            parser.error("--registered-sequence contains an unknown frame")
        raw, report = conversation([registry[name] for name in names], args.gap_ms)
        report["registered_sequence"] = names
    else:
        name = args.registered_frame if not args.connect_pcm else "connect"
        raw, report = stimulus(args.gap_ms,
                               args.connect_pcm.read_bytes() if args.connect_pcm else None,
                               registry[name])
        report["registered_frame"] = name
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as out:
        out.write(raw)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
