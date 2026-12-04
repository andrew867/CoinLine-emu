#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Verify an explicitly approved, backed-up erased-sector intermediate state."""

import binascii
import hashlib
import json
from pathlib import Path
import re
import struct

DECISION_SCHEMA = "coinline.demo.explicit-gate8-criterion-decision.v1"
APPLICATION_SCHEMA = "coinline.firmware.criterion-application.v1"
CRITERION_ID = "backed-up-erased-sector-v1"
ACCEPTED_CRITERIA = (
    "Only the observed first65536-byte erased sector may differ",
    "Exact original sector backup is preserved",
    "Both saved critical state copies are identical and CRC-valid",
    "No completed replacement block or unexplained programming",
    "Surrounding flash, all36 configuration records, original MT94 and retained blocks stay intact",
)
REMAINING_CRITERIA = (
    "Actual automatic reason2 recovery on same registered job from preserved intermediate state",
    "No second MT94, replacement job, rearm, reset or manual restoration of pre-interruption state",
    "Exact approved135-block request and complete transfer with full UART delivery",
    "Correct NOR erase/program behavior and final active image/container",
    "Retained blocks unchanged and target version/configuration/default35 verified",
    "Normal target service and a separate normal warm-start service check",
    "Final exact Linux source/package/platform pairing",
    "Strict interrupted-byte evidence qualification, with original validator failure retained",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_recovery_proof(path, approval_path, original_decision_path=None, original_decision_sha256=None):
    """Load immutable local evidence references, without changing saved bytes."""
    raw = path.read_bytes()
    manifest = json.loads(raw)
    if not isinstance(manifest, dict) or manifest.get("schema") not in (
            "coinline.backed-up-sector-proof.v1", "coinline.backed-up-sector-proof.v2"):
        raise ValueError("Unsupported intermediate proof schema")
    if (original_decision_path is None or not isinstance(original_decision_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", original_decision_sha256) is None):
        raise ValueError("Intermediate proof requires an independent original decision file and SHA-256 pin")
    original = original_decision_path.read_bytes()
    if digest(original) != original_decision_sha256:
        raise ValueError("Original criterion decision does not match its independent SHA-256 pin")
    parts = {}
    required = {"approval", "intermediate", "causal", "catalogue", "flash_trace", "first_primary", "state_audit",
                "battery", "nvram", "program_flash"}
    if manifest["schema"] == "coinline.backed-up-sector-proof.v2":
        required.add("original_decision")
    if set(manifest.get("parts", {})) != required:
        raise ValueError("Intermediate proof requires every declared evidence part")
    for role, reference in manifest["parts"].items():
        content = (path.parent / reference["path"]).read_bytes()
        if len(content) != reference["bytes"] or digest(content) != reference["sha256"]:
            raise ValueError("Intermediate evidence length/hash mismatch: " + role)
        parts[role] = content
    if parts["approval"] != approval_path.read_bytes():
        raise ValueError("Intermediate criterion approval does not match the proof")
    if "original_decision" in parts and parts["original_decision"] != original:
        raise ValueError("Proof parent differs from the independently supplied original decision")
    parts["original_decision"] = original
    return {"parts": parts, "proof_manifest_sha256": digest(raw),
            "original_decision_sha256": original_decision_sha256}


def criterion_approval_qualified(proof):
    """Keep immutable operator decisions separate from later evidence bindings."""
    parts = proof["parts"]
    approval = json.loads(parts["approval"])
    original = json.loads(parts["original_decision"])
    expected = proof["original_decision_sha256"]
    if not isinstance(expected, str) or re.fullmatch(r"[0-9a-f]{64}", expected) is None:
        return False
    if digest(parts["original_decision"]) != expected or original.get("schema") != DECISION_SCHEMA:
        return False
    if any(key.startswith("parentDecision") for key in original):
        return False
    for record in (original, approval):
        if (record.get("criterionId", CRITERION_ID) != CRITERION_ID
                or record.get("acceptedIntermediateCriteria") != list(ACCEPTED_CRITERIA)
                or record.get("requiredRemainingCriteria") != list(REMAINING_CRITERIA)
                or record.get("historicalOriginalUnchangedFlashFailurePreserved") is not True
                or record.get("qualifiesRecoveryBeforeActualRun") is not False):
            return False
    if approval.get("schema") == DECISION_SCHEMA:
        return parts["approval"] == parts["original_decision"]
    return (approval.get("schema") == APPLICATION_SCHEMA
            and approval.get("criterionId") == CRITERION_ID
            and approval.get("representsNewUserDecisionOrWaiver") is False
            and approval.get("parentDecisionSha256") == expected
            and type(approval.get("parentDecisionBytes")) is int
            and approval["parentDecisionBytes"] == len(parts["original_decision"])
            and approval.get("existingOperationAuthorizationReceipt")
                == original.get("existingOperationAuthorizationReceipt"))


def record_crc(data):
    value = 0
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = (value >> 1) ^ (0xa001 if value & 1 else 0)
    return value


def backed_up_sector_qualification(before, interrupted, proof, expected_job_id):
    checks = {key: False for key in (
        "explicit_approval_and_exact_source", "approved_intermediate_and_causal_binding",
        "exact_three_saved_files", "valid_seed_bound_container", "only_first_sector_erased",
        "exact_original_sector_backup", "identical_valid_pending_critical_copies",
        "no_completed_replacement_or_programming", "all36_configuration_records_intact",
        "original_mt94_intact", "all_retained_blocks_intact")}
    result = {"criterion": "backed-up-erased-sector", "checks": checks,
              "original_intermediate_active_unchanged": before == interrupted,
              "qualified": False, "scope": "Intermediate state only; actual same-job recovery and every final gate remain mandatory"}
    try:
        parts = proof["parts"]
        approval, intermediate, causal, catalogue, primary, audit = (
            json.loads(parts[key]) for key in ("approval", "intermediate", "causal", "catalogue", "first_primary", "state_audit"))
        battery, nvram, container = (parts[key] for key in ("battery", "nvram", "program_flash"))
        source_hash = digest(before)
        checks["explicit_approval_and_exact_source"] = (
            criterion_approval_qualified(proof)
            and approval.get("job") == intermediate.get("job") == expected_job_id
            and approval.get("historicalOriginalUnchangedFlashFailurePreserved") is True
            and approval.get("qualifiesRecoveryBeforeActualRun") is False
            and causal.get("sourceSha256") == source_hash
            and catalogue["compiled_profile_binding"]["program_sha256"] == source_hash)
        checks["approved_intermediate_and_causal_binding"] = (
            approval.get("preservedIntermediateManifestSha256") == digest(parts["intermediate"])
            and approval.get("causalAssessmentSha256") == digest(parts["causal"])
            and approval.get("firstPrimarySha256") == digest(parts["first_primary"])
            and primary["artifacts"]["first-saved-state-audit-v1.json"]["sha256"] == digest(parts["state_audit"])
            and audit["catalogue_sha256"] == digest(parts["catalogue"])
            and intermediate.get("savedBytesModifiedOrReset") is False)
        checks["exact_three_saved_files"] = all(
            len(parts[key]) == intermediate["stateFiles"][key]["bytes"]
            and digest(parts[key]) == intermediate["stateFiles"][key]["sha256"]
            for key in ("battery", "nvram", "program_flash"))
        checks["valid_seed_bound_container"] = (
            len(container) == 64 + len(before) and container[:64] == source_hash.encode("ascii")
            and container[64:] == interrupted and len(before) == 1048576)
        checks["only_first_sector_erased"] = (
            len(interrupted) == len(before) and before != interrupted
            and interrupted[:65536] == b"\xff" * 65536 and interrupted[65536:] == before[65536:])
        result.update(proof_manifest_sha256=proof["proof_manifest_sha256"],
                      approval_sha256=digest(parts["approval"]),
                      original_decision_sha256=proof["original_decision_sha256"],
                      criterion_id=CRITERION_ID,
                      approval_schema=approval.get("schema"),
                      intermediate_manifest_sha256=digest(parts["intermediate"]))
        if not (battery[:6] == b"CLBAT1" and len(battery) == 534 + 524288
                and struct.unpack_from("<IIII", battery, 6) == (1, 512, 524288, 0)):
            return result
        sram = battery[534:]
        observed = causal["observed"]
        backup_at = observed["exactSourceSectorBackupSramOffset"]
        checks["exact_original_sector_backup"] = (
            type(backup_at) is int and 0 <= backup_at <= len(sram) - 65536
            and sram[backup_at:backup_at + 65536] == before[:65536]
            and digest(sram[backup_at:backup_at + 65536]) == observed["exactSourceSectorBackupSha256"])
        # The exact checked source binding supplies locations for this 26-byte
        # recovery-record format. Decode the bytes again instead of trusting
        # an earlier report's valid/checksum booleans.
        working_at = observed["criticalState"]["sramOffset"]
        backup_record_at = working_at - 26
        working = sram[working_at:working_at + 26] if type(working_at) is int else b""
        saved = sram[backup_record_at:backup_record_at + 26] if type(working_at) is int else b""
        critical_valid = (type(working_at) is int and 26 <= working_at <= len(sram) - 26
                          and len(working) == 26 and working == saved
                          and digest(working) == observed["criticalState"]["sha256"]
                          and binascii.crc_hqx(working[:24], 0) == int.from_bytes(working[24:], "little"))
        checks["identical_valid_pending_critical_copies"] = critical_valid and (
            int.from_bytes(working[:2], "little") == 6 and working[3] == 1
            and int.from_bytes(working[6:10], "little") == 0 and working[10] == 0
            and int.from_bytes(working[11:15], "little") == 0
            and int.from_bytes(working[22:24], "little") == 0)
        events = [json.loads(line) for line in parts["flash_trace"].splitlines() if line.strip()]
        trace_refs = [reference for path, reference in causal["artifacts"].items()
                      if Path(path).name == "flash-operations.jsonl"]
        checks["no_completed_replacement_or_programming"] = (
            len(trace_refs) == 1 and trace_refs[0]["sha256"] == digest(parts["flash_trace"])
            and events == observed["norEvents"]
            and [event.get("event") for event in events] == ["erase_begin", "erase_complete", "summary"]
            and all(type(event.get("address")) is int and event["address"] == 0
                    and type(event.get("erase_mask")) is int and event["erase_mask"] == 1
                    and not event.get("program_error") for event in events[:2])
            and events[-1].get("program_begin") == events[-1].get("program_complete") == 0
            and events[-1].get("erase_begin") == events[-1].get("erase_complete") == 1)

        def intact(record, expected_hash):
            at, length = record["body_sram_offset"], record["body_bytes"]
            if type(at) is not int or type(length) is not int or not (3 <= at <= len(sram) - length) or length < 1:
                return False
            body = sram[at:at + length]
            return (body[0] == record["type"] and bool(sram[at - 3] & 128)
                    and record_crc(body) == int.from_bytes(sram[at - 2:at], "little")
                    and digest(body) == expected_hash)

        configuration = [record for record in catalogue["records"]
                         if record["scope"] == "initialized_configuration_candidate"]
        checks["all36_configuration_records_intact"] = (
            len(configuration) == len({record["type"] for record in configuration}) == 36
            and all(intact(record, record["sha256"]) for record in configuration))
        mt94 = [record for record in catalogue["records"] if record["type"] == 94]
        checks["original_mt94_intact"] = (
            len(mt94) == 1 and mt94[0]["body_bytes"] == 100
            and intact(mt94[0], intermediate["retainedOriginalMt94Sha256"]))
        retained = intermediate["retainedBlockNumbers"]
        checks["all_retained_blocks_intact"] = (
            isinstance(retained, list) and len(retained) == len(set(retained)) == 32
            and all(type(block) is int and 0 <= block < 256
                    and interrupted[block*4096:(block+1)*4096] == before[block*4096:(block+1)*4096]
                    for block in retained))
        result["qualified"] = all(checks.values())
    except (AttributeError, KeyError, TypeError, ValueError, struct.error):
        # Malformed or missing proof remains a refusal, never a default pass.
        result["invalid_or_incomplete_proof"] = True
    return result
