#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Summarize native ADSI frames and transport evidence; screen review is separate."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re


def summarize_guest_reads(trace, mame):
    """Close each pre-read with the next RDR shadow, including final state."""
    rows = list(csv.DictReader(io.StringIO(trace), delimiter="\t"))
    complete = trace.rstrip().endswith("overflow\t0")
    reads = [row for row in rows if row.get("kind") == "rdr-pre"]
    final = [row for row in rows if row.get("kind") == "final"]
    injected = bytes(int(value, 16) for value in re.findall(
        r"ADSI serial RX [0-9.]+ ([0-9A-Fa-f]{2})", mame))
    consumed = b""
    errors = 0
    try:
        if reads and len(final) == 1:
            consumed = bytes(int(row["rdr1_before_internal_read"], 16) for row in reads[1:])
            consumed += bytes([int(final[0]["rdr1_before_internal_read"], 16)])
        errors = sum(bool(int(row["stat1"], 16) & 0x70) for row in reads)
    except (KeyError, ValueError, TypeError):
        complete = False
    return {"complete": complete, "guest_reads": len(reads), "injected_bytes": len(injected),
            "consumed_bytes": len(consumed), "error_status_reads": errors,
            "injected_sha256": hashlib.sha256(injected).hexdigest(),
            "consumed_sha256": hashlib.sha256(consumed).hexdigest(),
            "guest_consumption_verified": (complete and bool(injected) and len(final) == 1
                and len(reads) == len(injected) and consumed == injected and errors == 0)}


def summarize(mame, office, expected_frames):
    serial = [(float(when), int(value, 16)) for when, value in re.findall(
        r"ADSI serial RX ([0-9.]+) ([0-9A-Fa-f]{2})", mame)]
    frames = []
    invalid = 0
    offset = 0
    while offset < len(serial):
        if serial[offset][1] != 0x84 or offset + 1 >= len(serial):
            invalid += 1
            offset += 1
            continue
        length = serial[offset + 1][1] + 3
        if offset + length > len(serial):
            invalid += 1
            break
        raw = bytes(value for _, value in serial[offset:offset + length])
        if sum(raw) % 256:
            invalid += 1
            offset += 1
            continue
        frames.append({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                       "first_byte_s": serial[offset][0],
                       "last_byte_s": serial[offset + length - 1][0]})
        offset += length

    summaries = re.findall(r"media worker summary ([^\r\n]+)", office)
    metrics = [dict((name, int(value)) for name, value in re.findall(r"(\w+)=(\d+)", line))
               for line in summaries]
    zero_fields = ("ingress_rejected", "bad_timestamp", "overflow", "concealed",
                   "starvation", "missed_deadlines")
    worker_clean = (len(metrics) == 1 and metrics[0].get("ingress_packets", 0) > 0
                    and all(metrics[0].get(name) == 0 for name in zero_fields)
                    and metrics[0].get("W_frames") == metrics[0].get("ingress_packets"))
    remote_cleared = office.count("sip remote BYE acknowledged") == 1
    final_hooks = re.findall(r"^result [^\r\n]*\boffhook=(\d+)\b", office, re.MULTILINE)
    final_onhook = final_hooks == ["0"]
    connected = office.split("SIP answered outbound", 1)[-1] if "SIP answered outbound" in office else ""
    connected = connected.split("SIP remote hangup", 1)[0]
    digits = re.findall(r"^jack D([0-9A-D*#])$", connected, re.MULTILINE)
    acknowledgements = 0
    selections = []
    index = 0
    while index < len(digits):
        if digits[index:index + 2] == ["D", "1"]:
            acknowledgements += 1
            index += 2
        else:
            if digits[index].isdigit():
                selections.append(digits[index])
            index += 1

    error_counts = [int(value) for value in re.findall(r"framing_errors=(\d+)", mame)]
    maximum_errors = max(error_counts) if error_counts else None
    active_underruns = len(re.findall(r"ADSI live PCM underrun", mame))
    speed = re.search(r"Average speed: ([0-9.]+)%", mame)
    exact_frames = [frame["sha256"] for frame in frames] == expected_frames and invalid == 0
    return {
        "schema": "coinline.adsi.native-session.v1",
        "frames": frames,
        "invalid_or_incomplete_serial_frames": invalid,
        "maximum_framing_errors": maximum_errors,
        "active_signal_pcm_underruns": active_underruns,
        "worker_sessions": metrics,
        "worker_clean": worker_clean,
        "remote_cleared": remote_cleared,
        "final_onhook": final_onhook,
        "capability_responses": digits.count("A"),
        "acknowledgements": acknowledgements,
        "standalone_selections": selections,
        "emulation_speed_percent": float(speed[1]) if speed else None,
        "transport_and_native_frames_qualified": (
            len(expected_frames) == 5 and exact_frames and worker_clean
            and remote_cleared and final_onhook
            and maximum_errors == 0 and active_underruns == 0 and speed is not None
            and digits.count("A") == 4 and acknowledgements == 5 and selections == ["1", "0", "0"]),
        "screen_review_required": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--expected-frame-sha256", required=True, action="append")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in args.expected_frame_sha256):
        parser.error("frame SHA-256 values must be 64 lowercase hexadecimal characters")
    report = summarize((args.run / "mame.log").read_text(errors="replace"),
                       (args.run / "co.log").read_text(errors="replace"),
                       args.expected_frame_sha256)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    return 0 if report["transport_and_native_frames_qualified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
