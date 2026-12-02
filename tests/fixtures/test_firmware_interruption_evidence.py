# SPDX-License-Identifier: GPL-2.0-or-later
"""Synthetic validator controls, never native recovery acceptance."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/acceptance"))
from firmware_upgrade_evidence import IMAGE_BYTES, digest, summarize
from firmware_interruption_evidence import interruption_qualification
from firmware_download_plan import firmware_applied_target


def fixture():
    before = bytes(IMAGE_BYTES)
    first = {"event": "wire_summary", "route": "code_server", "connection": 1,
             "open_cause": "tcp_connected", "close_cause": "peer_closed", "truncated": False,
             "tx_bytes": 37, "rx_bytes": 2058, "uart_rx_bytes": 2058,
             "tx_sha256": "1" * 64, "rx_sha256": "2" * 64, "uart_rx_sha256": "2" * 64}
    retained = {**first, "connection": 1, "close_cause": "relay_release",
                "tx_bytes": 57, "rx_bytes": 6186, "uart_rx_bytes": 6186,
                "tx_sha256": "3" * 64, "rx_sha256": "4" * 64, "uart_rx_sha256": "4" * 64}
    evidence = {"schema": "coinline.firmware-interruption-evidence.v1", "source": "coinline-production",
                "jobId": "job-a", "firmwareId": "target-a", "sourceSha256": digest(before),
                "artifactSha256": "a" * 64, "requestedBlocks": [0, 1],
                "initialMt94Acknowledged": True, "replacementMt94Count": 0, "sessionCount": 2,
                "configuredInterruptAfterPackets": 2,
                "first": {"sessionId": "session-a", "jobId": "job-a", "requestReason": 1,
                          "requestedBlocks": [0, 1], "deliveredBlocks": [], "success": False,
                          "observedInterruptAfterPackets": 2, "acknowledgedPackets": 1,
                          "xmodemPackets": 2, "wire": first},
                "retained": {"sessionId": "session-b", "jobId": "job-a", "requestReason": 2,
                             "requestedBlocks": [0, 1], "deliveredBlocks": [0, 1], "success": True,
                             "xmodemPackets": 6, "wire": retained}}
    return {"evidence": evidence, "before": before, "interrupted": before,
            "expected_job_id": "job-a", "expected_firmware_id": "target-a",
            "target_sha256": "a" * 64, "requested_blocks": [0, 1],
            "first_records": [first], "retained_records": [retained]}


def test_complete_synthetic_interruption_evidence_matches_raw_summaries():
    report = interruption_qualification(**fixture())
    assert report["qualified"] and all(report["checks"].values())
    assert report["intermediate_active_unchanged"]
    assert report["first_session_id"] != report["retained_session_id"]


@pytest.mark.parametrize("path,value", [
    (("source",), "fixture"), (("jobId",), "other"), (("firmwareId",), "other"),
    (("sourceSha256",), "f" * 64), (("artifactSha256",), "f" * 64),
    (("initialMt94Acknowledged",), False), (("replacementMt94Count",), 1),
    (("replacementMt94Count",), False), (("sessionCount",), 3),
    (("configuredInterruptAfterPackets",), 3),
    (("first", "sessionId"), "session-b"), (("first", "jobId"), "other"),
    (("first", "requestReason"), True), (("first", "requestReason"), 2),
    (("first", "observedInterruptAfterPackets"), 1), (("first", "acknowledgedPackets"), 2),
    (("first", "success"), True), (("retained", "requestReason"), 1),
    (("retained", "requestedBlocks"), [0]), (("retained", "requestedBlocks"), [0, 1, 1]),
    (("retained", "deliveredBlocks"), [0]), (("retained", "success"), False),
    (("retained", "xmodemPackets"), 0),
])
def test_rejects_incomplete_or_conflicting_backend_evidence(path, value):
    args = fixture()
    node = args["evidence"]
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    assert not interruption_qualification(**args)["qualified"]


@pytest.mark.parametrize("mutation", ["changed_flash", "missing_first", "missing_retained",
    "duplicate_summary", "truncated", "wrong_hash", "missing_uart", "wrong_close", "missing_evidence"])
def test_rejects_unproved_intermediate_state_or_wire(mutation):
    args = deepcopy(fixture())
    if mutation == "changed_flash":
        args["interrupted"] = b"\x01" + args["before"][1:]
    elif mutation == "missing_first": args["first_records"] = []
    elif mutation == "missing_retained": args["retained_records"] = []
    elif mutation == "duplicate_summary": args["first_records"] *= 2
    elif mutation == "truncated": args["first_records"][0]["truncated"] = True
    elif mutation == "wrong_hash": args["retained_records"][0]["rx_sha256"] = "f" * 64
    elif mutation == "missing_uart": del args["retained_records"][0]["uart_rx_sha256"]
    elif mutation == "wrong_close": args["first_records"][0]["close_cause"] = "emulator_shutdown"
    elif mutation == "missing_evidence": args["evidence"] = {}
    assert not interruption_qualification(**args)["qualified"]


def test_interruption_mode_preserves_every_existing_final_gate():
    seed = bytes(IMAGE_BYTES)
    old = dict(flash_trace={"qualified": True}, wire_trace={"qualified": True}, post_restart=seed,
               boot_ready=True, receiver_ready=True, production_job={"qualified": True, "job_id": "job-a"},
               version_display={"qualified": True})
    assert summarize(seed, seed, seed, seed, [0], **old)["qualified"]
    assert not summarize(seed, seed, seed, seed, [0], **old,
                         require_interruption=True)["qualified"]
    valid = interruption_qualification(**fixture())
    report = summarize(seed, seed, seed, seed, [0], **old,
                       interruption=valid, require_interruption=True)
    assert report["qualified"] and report["interruption_recovery_qualified"]
    for key in old:
        missing = {**old, key: None}
        assert not summarize(seed, seed, seed, seed, [0], **missing,
                             interruption=valid, require_interruption=True)["qualified"]
    other_job = {**old, "production_job": {"qualified": True, "job_id": "other"}}
    assert not summarize(seed, seed, seed, seed, [0], **other_job,
                         interruption=valid, require_interruption=True)["qualified"]


def test_cli_requires_complete_interruption_inputs_and_rejects_failed_correlation(tmp_path):
    args = fixture()
    seed = args["before"]
    target = seed[:4097] + b"\x01" + seed[4098:]
    active = firmware_applied_target(seed, target, [0, 1])
    args["evidence"]["artifactSha256"] = digest(target)
    files = {}
    def write(name, content):
        path = tmp_path / name
        path.write_bytes(content if isinstance(content, bytes) else content.encode())
        files[name] = path
        return str(path)
    def record(name, content): return write(name, json.dumps(content) + "\n")
    seed_file = write("seed.bin", seed)
    target_file = write("target.bin", target)
    interrupted = write("interrupted", digest(seed).encode() + seed)
    after = write("after", digest(seed).encode() + active)
    plan = record("plan.json", {"kind": "registered-image-delta", "source_sha256": digest(seed),
        "target_sha256": digest(target), "expected_active_sha256": digest(active), "requested_blocks": [0, 1]})
    first = write("first.jsonl", "\n".join(json.dumps(r) for r in args["first_records"]) + "\n")
    ncc = {**args["retained_records"][0], "route": "ncc", "connection": 2}
    wire = write("retained.jsonl", "\n".join(json.dumps(r) for r in [ncc, *args["retained_records"]]) + "\n")
    flash = write("flash.jsonl", "\n".join(json.dumps(r) for r in [
        {"event": "erase_begin", "block_4k": 1}, {"event": "erase_complete", "block_4k": 1},
        {"event": "program_begin", "block_4k": 1, "program_error": False},
        {"event": "program_complete", "block_4k": 1},
        {"event": "program_begin", "block_4k": 191, "program_error": False},
        {"event": "program_complete", "block_4k": 191},
        {"event": "summary", "program_begin": 2, "program_complete": 2, "erase_begin": 1, "erase_complete": 1}]) + "\n")
    job = record("job.json", {"source": "coinline-production", "jobId": "job-a", "firmware_id": "target-a",
        "phase": "code-server-transfer-complete", "success": True, "artifactSha256": digest(target),
        "requestedBlocks": [0, 1], "deliveredBlocks": [0, 1], "xmodemPackets": 6})
    boot = record("boot.jsonl", {"milestone": "protocol_ready", "telephony_ready": True, "ready_sequence_completed": True})
    events = write("events.tsv", "1\tinput\thook off\n2\tinput\thook on\n")
    keypad = record("keypad.jsonl", {"event": "tp_key_event_reported_to_cp", "reason": "line_connection"})
    vfd = record("vfd.jsonl", {"text": ["target 2.0", ""]})
    evidence = record("interruption.json", args["evidence"])
    base = [sys.executable, str(Path(__file__).resolve().parents[2] / "tools/acceptance/firmware_upgrade_evidence.py"),
        "--seed", seed_file, "--after", after, "--expected-image", target_file, "--download-plan", plan,
        "--flash-trace", flash, "--modem-wire-trace", wire, "--production-job-evidence", job,
        "--post-restart-flash", after, "--post-restart-boot-trace", boot, "--post-restart-events", events,
        "--post-restart-keypad-trace", keypad, "--post-restart-vfd-snapshots", vfd,
        "--expected-firmware-id", "target-a", "--expected-version", "target 2.0", "--require-interruption-recovery"]
    missing = subprocess.run([*base, "--output", str(tmp_path / "missing.json")], capture_output=True, text=True)
    assert missing.returncode == 2 and not (tmp_path / "missing.json").exists()
    inputs = ["--interruption-evidence", evidence, "--interrupted-flash", interrupted,
              "--interrupted-modem-wire-trace", first, "--expected-job-id", "job-a"]
    good = subprocess.run([*base, *inputs, "--output", str(tmp_path / "good.json")], capture_output=True, text=True)
    assert good.returncode == 0, good.stderr
    assert json.loads((tmp_path / "good.json").read_text())["interruption_recovery_qualified"]
    args["evidence"]["retained"]["requestReason"] = 1
    files["interruption.json"].write_text(json.dumps(args["evidence"]))
    bad = subprocess.run([*base, *inputs, "--output", str(tmp_path / "bad.json")], capture_output=True, text=True)
    assert bad.returncode == 1
    assert not json.loads((tmp_path / "bad.json").read_text())["qualified"]
