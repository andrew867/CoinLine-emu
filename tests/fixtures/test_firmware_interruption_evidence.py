# SPDX-License-Identifier: GPL-2.0-or-later
"""Synthetic validator controls, never native recovery acceptance."""

from copy import deepcopy
import binascii
import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/acceptance"))
from firmware_upgrade_evidence import IMAGE_BYTES, digest, summarize
from firmware_interruption_evidence import interruption_qualification, wire_matches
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


def prefix_fixture():
    args = fixture()
    def packet(sequence, payload):
        return (bytes((2, sequence, sequence ^ 255)) + payload
                + binascii.crc_hqx(payload, 0).to_bytes(2, "big"))
    socket = b"CC\x06\x06" + packet(1, bytes(range(256)) * 4) + packet(2, bytes(range(255, -1, -1)) * 4)
    uart = socket[:4 + 1029 + 114]
    row = args["first_records"][0]
    row.update(rx_bytes=len(socket), rx_sha256=digest(socket), uart_rx_bytes=len(uart), uart_rx_sha256=digest(uart))
    args["first_byte_proof"] = {"socket_rx": socket, "uart_rx": uart,
                                "socket_origin": "captured", "uart_origin": "recovered-log"}
    return args


@pytest.mark.parametrize("origin", ["captured", "derived"])
def test_interrupted_prefix_requires_independent_bytes_and_preserves_roles(origin):
    args = prefix_fixture()
    proof = args["first_byte_proof"]
    proof["socket_origin"] = origin
    if origin == "derived":
        proof["socket_derivation_sha256"] = digest(b"explicit synthetic derivation record")
    report = interruption_qualification(**args)
    assert report["qualified"]
    byte_report = report["first_interrupted_byte_proof"]
    assert byte_report["qualified"] and all(byte_report["checks"].values())
    assert byte_report["socket_origin"] == origin
    assert byte_report["control_prefix_bytes"] == 4
    assert byte_report["incomplete_second_packet_bytes"] == 114
    assert byte_report["second_packet_complete"] is False


@pytest.mark.parametrize("mutation", ["missing", "boolean", "missing_uart", "socket_bytes", "uart_bytes",
    "socket_count", "uart_count", "not_prefix", "bad_crc", "wrong_sequence", "bad_complement",
    "bad_second_crc", "wrong_second_sequence",
    "incomplete_first", "incomplete_socket", "extra_packet", "unknown_role", "derived_without_record",
    "captured_with_derivation", "wrong_close", "truncated"])
def test_rejects_unproved_or_corrupt_interrupted_prefix(mutation):
    args = prefix_fixture()
    proof = args["first_byte_proof"]
    row = args["first_records"][0]
    def socket(data):
        proof["socket_rx"] = data
        row.update(rx_bytes=len(data), rx_sha256=digest(data))
    def uart(data):
        proof["uart_rx"] = data
        row.update(uart_rx_bytes=len(data), uart_rx_sha256=digest(data))
    if mutation == "missing": del args["first_byte_proof"]
    elif mutation == "boolean": args["first_byte_proof"] = True
    elif mutation == "missing_uart": del proof["uart_rx"]
    elif mutation == "socket_bytes": proof["socket_rx"] = b"\0" + proof["socket_rx"][1:]
    elif mutation == "uart_bytes": proof["uart_rx"] = b"\0" + proof["uart_rx"][1:]
    elif mutation == "socket_count": row["rx_bytes"] += 1
    elif mutation == "uart_count": row["uart_rx_bytes"] -= 1
    elif mutation == "not_prefix": uart(b"\0" + proof["uart_rx"][1:])
    elif mutation in ("bad_crc", "wrong_sequence", "bad_complement", "bad_second_crc", "wrong_second_sequence"):
        data = bytearray(proof["socket_rx"])
        data[{"bad_crc": 1032, "wrong_sequence": 5, "bad_complement": 6,
              "bad_second_crc": 2061, "wrong_second_sequence": 1034}[mutation]] ^= 1
        socket(bytes(data))
        uart(bytes(data[:len(proof["uart_rx"])]))
    elif mutation == "incomplete_first": uart(proof["uart_rx"][:1032])
    elif mutation == "incomplete_socket": socket(proof["socket_rx"][:-1])
    elif mutation == "extra_packet": socket(proof["socket_rx"] + proof["socket_rx"][-1029:])
    elif mutation == "unknown_role": proof["uart_origin"] = "inferred"
    elif mutation == "derived_without_record": proof["socket_origin"] = "derived"
    elif mutation == "captured_with_derivation": proof["socket_derivation_sha256"] = "a" * 64
    elif mutation == "wrong_close": row["close_cause"] = "emulator_shutdown"
    elif mutation == "truncated": row["truncated"] = True
    report = interruption_qualification(**args)
    assert report["checks"]["first_wire_correlated"] is False
    assert report["qualified"] is False


def test_prefix_proof_cannot_relax_flash_host_ack_or_retained_complete_receipt():
    args = prefix_fixture()
    args["interrupted"] = b"\x01" + args["before"][1:]
    report = interruption_qualification(**args)
    assert report["checks"]["first_wire_correlated"]
    assert not report["checks"]["intermediate_active_unchanged"] and not report["qualified"]
    args = prefix_fixture()
    args["evidence"]["first"]["acknowledgedPackets"] = 2
    assert not interruption_qualification(**args)["qualified"]
    args = prefix_fixture()
    partial = args["first_records"][0]
    assert not wire_matches(partial, [partial], interrupted=False, byte_proof=args["first_byte_proof"])
    assert not wire_matches(partial, [partial], interrupted=False)
    args["retained_records"][0]["uart_rx_bytes"] -= 1
    report = interruption_qualification(**args)
    assert not report["checks"]["retained_wire_correlated"] and not report["qualified"]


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


@pytest.mark.parametrize("byte_origin", [None, "captured", "derived"])
def test_cli_requires_complete_interruption_inputs_and_rejects_failed_correlation(tmp_path, byte_origin):
    args = prefix_fixture() if byte_origin else fixture()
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
    if byte_origin:
        socket_file = write("socket.bin", args["first_byte_proof"]["socket_rx"])
        uart_file = write("uart.bin", args["first_byte_proof"]["uart_rx"])
        incomplete = subprocess.run([*base, *inputs, "--interrupted-socket-rx", socket_file,
            "--output", str(tmp_path / "incomplete-bytes.json")], capture_output=True, text=True)
        assert incomplete.returncode == 2 and not (tmp_path / "incomplete-bytes.json").exists()
        inputs += ["--interrupted-socket-rx", socket_file, "--interrupted-uart-rx", uart_file,
                   "--interrupted-socket-origin", byte_origin, "--interrupted-uart-origin", "recovered-log"]
        if byte_origin == "derived":
            inputs += ["--interrupted-socket-derivation", record("derivation.json", {"synthetic": True})]
    good = subprocess.run([*base, *inputs, "--output", str(tmp_path / "good.json")], capture_output=True, text=True)
    assert good.returncode == 0, good.stderr
    assert json.loads((tmp_path / "good.json").read_text())["interruption_recovery_qualified"]
    args["evidence"]["retained"]["requestReason"] = 1
    files["interruption.json"].write_text(json.dumps(args["evidence"]))
    bad = subprocess.run([*base, *inputs, "--output", str(tmp_path / "bad.json")], capture_output=True, text=True)
    assert bad.returncode == 1
    assert not json.loads((tmp_path / "bad.json").read_text())["qualified"]
