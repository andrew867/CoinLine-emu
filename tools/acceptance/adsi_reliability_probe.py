#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Repeat a native physical-input ADSI bench and retain each independent result."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from adsi_session_evidence import summarize, summarize_guest_reads


def write_new(path, document):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(document, stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True,
                        help="local JSON with session_args and five expected_frame_sha256 values")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeat", type=int, default=10)
    parser.add_argument("--stop-file", type=Path,
                        help="stop at the next call boundary if this local file exists")
    args = parser.parse_args()
    if not 1 <= args.repeat <= 100:
        parser.error("--repeat must be between 1 and 100")
    plan_bytes = args.plan.read_bytes()
    plan = json.loads(plan_bytes)
    session_args = plan.get("session_args")
    expected = plan.get("expected_frame_sha256")
    if (not isinstance(session_args, list) or not all(isinstance(value, str) for value in session_args)
            or any(value == "--output" or value.startswith("--output=") for value in session_args)
            or not isinstance(expected, list) or len(expected) != 5
            or not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
                       for value in expected)):
        parser.error("plan requires session_args without --output and five expected_frame_sha256 values")
    if args.output.exists():
        parser.error("--output must be a new directory")
    args.output.mkdir(parents=True)
    report = {"schema": "coinline.adsi.reliability.v1", "requested_calls": args.repeat,
              "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(), "calls": [],
              "all_transport_and_native_frames_qualified": False, "screen_review_required": True,
              "stopped_at_call_boundary": False}
    first_identity = None
    for index in range(1, args.repeat + 1):
        if args.stop_file and args.stop_file.exists():
            report["stopped_at_call_boundary"] = True
            print("Stop requested; preserving completed calls without launching another emulator", flush=True)
            break
        base = args.output / f"call-{index:02}"
        command = [sys.executable, str(Path(__file__).with_name("graphic_session.py")),
                   *session_args, "--output", str(base)]
        print(f"Starting native ADSI call {index}/{args.repeat}", flush=True)
        result = subprocess.run(command, check=False)
        runs = list(base.iterdir()) if base.exists() else []
        if result.returncode or len(runs) != 1 or not runs[0].is_dir():
            report["calls"].append({"ordinal": index, "process_exit_code": result.returncode,
                                    "transport_and_native_frames_qualified": False})
            break
        run = runs[0]
        identity = json.loads((run / "input.json").read_text())
        if first_identity is None:
            first_identity = identity
        same_inputs = identity == first_identity
        evidence = summarize((run / "mame.log").read_text(errors="replace"),
                             (run / "co.log").read_text(errors="replace"), expected)
        if (run / "adsi-bus.tsv").is_file():
            evidence["guest_consumption"] = summarize_guest_reads(
                (run / "adsi-bus.tsv").read_text(), (run / "mame.log").read_text(errors="replace"))
            evidence["transport_and_native_frames_qualified"] &= evidence[
                "guest_consumption"]["guest_consumption_verified"]
        write_new(run / "native-evidence.json", evidence)
        screens = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in run.glob("*.png")}
        report["calls"].append({"ordinal": index, "run": str(run.relative_to(args.output)),
                                "same_inputs_as_first_call": same_inputs,
                                "input_identity": identity,
                                "transport_and_native_frames_qualified": same_inputs and evidence[
                                    "transport_and_native_frames_qualified"],
                                "screen_sha256": screens})
        print(f"Call {index}: native frames qualified={evidence['transport_and_native_frames_qualified']}",
              flush=True)
        if not same_inputs or not evidence["transport_and_native_frames_qualified"]:
            break
    report["all_transport_and_native_frames_qualified"] = (
        len(report["calls"]) == args.repeat
        and all(call["transport_and_native_frames_qualified"] for call in report["calls"]))
    write_new(args.output / "reliability.json", report)
    return 0 if report["all_transport_and_native_frames_qualified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
