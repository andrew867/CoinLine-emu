# SPDX-License-Identifier: GPL-2.0-or-later
"""Synthetic refusal controls for the explicitly approved intermediate mode."""

import binascii
import json
from pathlib import Path
import struct
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/acceptance"))
from firmware_intermediate_evidence import backed_up_sector_qualification, digest, load_recovery_proof, record_crc
from firmware_interruption_evidence import interruption_qualification
from firmware_download_plan import firmware_applied_target
from test_firmware_interruption_evidence import prefix_fixture


def encoded(value):
    return json.dumps(value, sort_keys=True).encode()


def recovery_fixture():
    before = bytes(range(256)) * 4096
    after = b"\xff" * 65536 + before[65536:]
    sram = bytearray(524288)
    sram[65536:131072] = before[:65536]
    working_at = 12000
    critical = bytearray(26)
    critical[:2] = (6).to_bytes(2, "little")
    critical[3] = 1
    critical[24:] = binascii.crc_hqx(critical[:24], 0).to_bytes(2, "little")
    sram[working_at - 26:working_at] = critical
    sram[working_at:working_at + 26] = critical
    records = []
    for kind, at, body, scope in [
            *[(kind, 1000 + kind*16, bytes((kind, 17)), "initialized_configuration_candidate")
              for kind in range(1, 37)],
            (94, 3000, bytes((94,)) + bytes(99), "code_download_reference_only")]:
        sram[at-3] = 128
        sram[at-2:at] = record_crc(body).to_bytes(2, "little")
        sram[at:at + len(body)] = body
        records.append({"type": kind, "body_sram_offset": at, "body_bytes": len(body),
                        "sha256": digest(body), "scope": scope})
    events = [{"event": "erase_begin", "address": 0, "erase_mask": 1, "program_error": False},
              {"event": "erase_complete", "address": 0, "erase_mask": 1, "program_error": False},
              {"event": "summary", "program_begin": 0, "program_complete": 0,
               "erase_begin": 1, "erase_complete": 1}]
    parts = {"battery": b"CLBAT1" + struct.pack("<IIII", 1, 512, 524288, 0) + bytes(512) + sram,
             "nvram": b"synthetic retained EEPROM", "program_flash": digest(before).encode() + after,
             "catalogue": encoded({"compiled_profile_binding": {"program_sha256": digest(before)}, "records": records}),
             "flash_trace": b"\n".join(encoded(event) for event in events),
             "intermediate": encoded({"job": "job-a", "savedBytesModifiedOrReset": False,
                 "retainedOriginalMt94Sha256": records[-1]["sha256"], "retainedBlockNumbers": list(range(208, 240))}),
             "causal": encoded({"sourceSha256": digest(before), "observed": {
                 "exactSourceSectorBackupSramOffset": 65536,
                 "exactSourceSectorBackupSha256": digest(before[:65536]),
                 "criticalState": {"sramOffset": working_at}}, "artifacts": {}}),
             "state_audit": encoded({}), "first_primary": encoded({"artifacts": {}}),
             "approval": encoded({"schema": "coinline.demo.explicit-gate8-criterion-decision.v1", "job": "job-a",
                 "historicalOriginalUnchangedFlashFailurePreserved": True,
                 "qualifiesRecoveryBeforeActualRun": False,
                 "acceptedIntermediateCriteria": [
                     "Only the observed first65536-byte erased sector may differ",
                     "Exact original sector backup is preserved",
                     "Both saved critical state copies are identical and CRC-valid",
                     "No completed replacement block or unexplained programming",
                     "Surrounding flash, all36 configuration records, original MT94 and retained blocks stay intact"],
                 "requiredRemainingCriteria": [
                     "Actual automatic reason2 recovery on same registered job from preserved intermediate state",
                     "No second MT94, replacement job, rearm, reset or manual restoration of pre-interruption state",
                     "Exact approved135-block request and complete transfer with full UART delivery",
                     "Correct NOR erase/program behavior and final active image/container",
                     "Retained blocks unchanged and target version/configuration/default35 verified",
                     "Normal target service and a separate normal warm-start service check",
                     "Final exact Linux source/package/platform pairing",
                     "Strict interrupted-byte evidence qualification, with original validator failure retained"]})}
    proof = {"parts": parts, "proof_manifest_sha256": digest(b"synthetic proof manifest")}
    refresh_fixture_hashes(proof)
    return before, after, proof


def refresh_fixture_hashes(proof):
    """Keep fixture digest links valid so mutations exercise byte-level checks."""
    parts = proof["parts"]
    intermediate = json.loads(parts["intermediate"])
    intermediate["stateFiles"] = {name: {"bytes": len(parts[name]), "sha256": digest(parts[name])}
                                  for name in ("battery", "nvram", "program_flash")}
    parts["intermediate"] = encoded(intermediate)
    causal = json.loads(parts["causal"])
    at = causal["observed"]["criticalState"]["sramOffset"]
    causal["observed"]["criticalState"]["sha256"] = digest(parts["battery"][534 + at:534 + at + 26])
    causal["observed"]["norEvents"] = [json.loads(line) for line in parts["flash_trace"].splitlines()]
    causal["artifacts"]["flash-operations.jsonl"] = {"sha256": digest(parts["flash_trace"])}
    parts["causal"] = encoded(causal)
    parts["state_audit"] = encoded({"catalogue_sha256": digest(parts["catalogue"])})
    parts["first_primary"] = encoded({"artifacts": {"first-saved-state-audit-v1.json": {
        "sha256": digest(parts["state_audit"])}}})
    approval = json.loads(parts["approval"])
    approval.update(preservedIntermediateManifestSha256=digest(parts["intermediate"]),
                    causalAssessmentSha256=digest(parts["causal"]), firstPrimarySha256=digest(parts["first_primary"]))
    parts["approval"] = encoded(approval)
    if approval["schema"] == "coinline.demo.explicit-gate8-criterion-decision.v1":
        parts["original_decision"] = parts["approval"]
        proof["original_decision_sha256"] = digest(parts["original_decision"])


def test_approved_backed_up_sector_preserves_original_failure_and_remaining_gates():
    before, after, proof = recovery_fixture()
    state = backed_up_sector_qualification(before, after, proof, "job-a")
    assert state["qualified"] and all(state["checks"].values())
    assert state["original_intermediate_active_unchanged"] is False
    args = prefix_fixture()
    args.update(before=before, interrupted=after)
    args["evidence"]["sourceSha256"] = digest(before)
    original = interruption_qualification(**args)
    assert not original["qualified"] and original["intermediate_criterion"] == "unchanged"
    args["intermediate_recovery_proof"] = proof
    accepted = interruption_qualification(**args)
    assert accepted["qualified"] and accepted["intermediate_criterion"] == "backed-up-erased-sector"
    assert accepted["intermediate_active_unchanged"] is False
    args["retained_records"] = []
    assert not interruption_qualification(**args)["qualified"]


@pytest.mark.parametrize("criteria", [["anything"], ["unchanged only"], "x", {"a": 1}])
def test_rejects_truthy_unrelated_criterion_with_refreshed_hashes(criteria):
    before, after, proof = recovery_fixture()
    approval = json.loads(proof["parts"]["approval"])
    approval["acceptedIntermediateCriteria"] = criteria
    proof["parts"]["approval"] = encoded(approval)
    refresh_fixture_hashes(proof)
    assert not backed_up_sector_qualification(before, after, proof, "job-a")["qualified"]


@pytest.mark.parametrize("mutation", ["outside_sector", "not_erased", "backup", "critical_mismatch",
    "critical_crc", "dirty_block", "wrong_state", "record_body", "record_uninitialized", "record_crc",
    "new_mt94", "retained_block", "programming", "wrong_erase_mask", "wrong_job", "missing_record",
    "wrong_seed", "unbound_state_file", "wrong_approval_binding", "boolean_proof"])
def test_rejects_corrupt_or_unapproved_intermediate_state(mutation):
    before, after, proof = recovery_fixture()
    parts = proof["parts"]
    battery = bytearray(parts["battery"])
    actual = bytearray(after)
    if mutation == "outside_sector": actual[65536] ^= 1
    elif mutation == "not_erased": actual[0] = 0
    elif mutation == "backup": battery[534 + 65536] ^= 1
    elif mutation == "critical_mismatch": battery[534 + 12000 - 26] ^= 1
    elif mutation == "critical_crc":
        for at in (12000 - 26, 12000): battery[534 + at + 25] ^= 1
    elif mutation in ("dirty_block", "wrong_state"):
        for at in (12000 - 26, 12000):
            offset = 22 if mutation == "dirty_block" else 0
            battery[534 + at + offset] ^= 1
            battery[534 + at + 24:534 + at + 26] = binascii.crc_hqx(battery[534 + at:534 + at + 24], 0).to_bytes(2, "little")
    elif mutation in ("record_body", "record_uninitialized", "record_crc", "new_mt94"):
        at = 3000 if mutation == "new_mt94" else 1016
        length = 100 if mutation == "new_mt94" else 2
        if mutation == "record_uninitialized": battery[534 + at - 3] = 0
        elif mutation == "record_crc": battery[534 + at - 2] ^= 1
        else:
            battery[534 + at + 1] ^= 1
            battery[534 + at - 2:534 + at] = record_crc(battery[534 + at:534 + at + length]).to_bytes(2, "little")
    elif mutation == "retained_block": actual[208*4096] ^= 1
    elif mutation in ("programming", "wrong_erase_mask"):
        events = [json.loads(line) for line in parts["flash_trace"].splitlines()]
        if mutation == "programming": events.insert(2, {"event": "program_begin", "address": 0})
        else: events[0]["erase_mask"] = 2
        parts["flash_trace"] = b"\n".join(encoded(event) for event in events)
    elif mutation == "wrong_job":
        approval = json.loads(parts["approval"]); approval["job"] = "other"; parts["approval"] = encoded(approval)
    elif mutation == "missing_record":
        catalogue = json.loads(parts["catalogue"]); del catalogue["records"][0]; parts["catalogue"] = encoded(catalogue)
    parts["battery"] = bytes(battery)
    parts["program_flash"] = digest(before).encode() + actual
    refresh_fixture_hashes(proof)
    if mutation == "wrong_seed": parts["program_flash"] = b"0" * 64 + actual
    elif mutation == "unbound_state_file": parts["nvram"] += b"changed"
    elif mutation == "wrong_approval_binding":
        approval = json.loads(parts["approval"]); approval["causalAssessmentSha256"] = "0"*64; parts["approval"] = encoded(approval)
    if mutation == "boolean_proof": proof = True
    assert not backed_up_sector_qualification(before, bytes(actual), proof, "job-a")["qualified"]


def test_loader_requires_all_material_hashes_and_the_same_approval(tmp_path):
    before, after, proof = recovery_fixture()
    references = {}
    for role, content in proof["parts"].items():
        path = tmp_path / (role + ".bin")
        path.write_bytes(content)
        references[role] = {"path": path.name, "bytes": len(content), "sha256": digest(content)}
    manifest = tmp_path / "proof.json"
    manifest.write_bytes(encoded({"schema": "coinline.backed-up-sector-proof.v2", "parts": references}))
    original = tmp_path / "original_decision.bin"
    pin = proof["original_decision_sha256"]
    loaded = load_recovery_proof(manifest, tmp_path / "approval.bin", original, pin)
    assert backed_up_sector_qualification(before, after, loaded, "job-a")["qualified"]
    (tmp_path / "battery.bin").write_bytes(b"bad")
    with pytest.raises(ValueError, match="length/hash"):
        load_recovery_proof(manifest, tmp_path / "approval.bin", original, pin)
    (tmp_path / "battery.bin").write_bytes(proof["parts"]["battery"])
    wrong = tmp_path / "wrong-approval.json"; wrong.write_text("{}")
    with pytest.raises(ValueError, match="approval"):
        load_recovery_proof(manifest, wrong, original, pin)
    with pytest.raises(ValueError, match="independent"):
        load_recovery_proof(manifest, tmp_path / "approval.bin")


def test_cli_loads_approved_mode_without_hiding_unfinished_transfer(tmp_path):
    before, after, proof = recovery_fixture()
    def write(name, content):
        path = tmp_path / name
        path.write_bytes(content)
        return str(path)
    refs = {}
    for role, content in proof["parts"].items():
        path = write(role + ".bin", content)
        refs[role] = {"path": Path(path).name, "bytes": len(content), "sha256": digest(content)}
    manifest = write("proof.json", encoded({"schema": "coinline.backed-up-sector-proof.v2", "parts": refs}))
    args = prefix_fixture()
    args["evidence"].update(sourceSha256=digest(before), artifactSha256=digest(before))
    command = [sys.executable, str(Path(__file__).resolve().parents[2] / "tools/acceptance/firmware_upgrade_evidence.py"),
        "--seed", write("seed.bin", before), "--after", str(tmp_path / "program_flash.bin"),
        "--expected-image", str(tmp_path / "seed.bin"),
        "--download-plan", write("plan.json", encoded({"kind": "registered-image-delta",
            "source_sha256": digest(before), "target_sha256": digest(before),
            "expected_active_sha256": digest(firmware_applied_target(before, before, [0, 1])),
            "requested_blocks": [0, 1]})),
        "--interruption-evidence", write("evidence.json", encoded(args["evidence"])),
        "--interrupted-flash", str(tmp_path / "program_flash.bin"),
        "--interrupted-modem-wire-trace", write("first.jsonl", encoded(args["first_records"][0])),
        "--modem-wire-trace", write("retained.jsonl", encoded(args["retained_records"][0])),
        "--expected-job-id", "job-a", "--expected-firmware-id", "target-a",
        "--intermediate-recovery-proof", manifest]
    missing = subprocess.run([*command, "--output", str(tmp_path / "missing.json")], capture_output=True, text=True)
    assert missing.returncode == 2 and not (tmp_path / "missing.json").exists()
    result = subprocess.run([*command, "--intermediate-criterion-approval", str(tmp_path / "approval.bin"),
        "--intermediate-original-decision", str(tmp_path / "original_decision.bin"),
        "--intermediate-original-decision-sha256", proof["original_decision_sha256"],
        "--output", str(tmp_path / "result.json")], capture_output=True, text=True)
    assert result.returncode == 1, result.stderr
    report = json.loads((tmp_path / "result.json").read_text())
    state = report["qualification"]["interruption_recovery"]
    assert state["intermediate_criterion"] == "backed-up-erased-sector"
    assert state["intermediate_recovery_state"]["qualified"]
    assert state["intermediate_active_unchanged"] is False
    assert not report["qualified"]
