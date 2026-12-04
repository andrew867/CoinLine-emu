#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind a native NCC version report to host identity and unchanged warm flash."""

import hashlib
import json


def digest(data):
    return hashlib.sha256(data).hexdigest()


def ncc_payloads(data):
    """Require complete, CRC-valid frames, including control-only frames."""
    at = 0
    payloads = []
    while at < len(data):
        if at + 6 > len(data) or data[at] != 2:
            raise ValueError("Incomplete NCC frame")
        size = data[at + 2] + 1
        frame = data[at:at + size]
        if size < 6 or len(frame) != size or frame[-1] != 3:
            raise ValueError("Invalid NCC frame length or terminator")
        crc = 0
        for byte in frame[:-3]:
            crc ^= byte
            for _ in range(8):
                crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
        if crc != int.from_bytes(frame[-3:-1], "little"):
            raise ValueError("NCC frame CRC mismatch")
        control = frame[1]
        if control & 0xc0 or control & 0x18 == 0x18:
            raise ValueError("Invalid NCC frame control")
        if control & 0x38:
            if size != 6:
                raise ValueError("Invalid NCC control frame length")
        else:
            if size < 12:
                raise ValueError("Invalid NCC data frame length")
            payloads.append((frame[8:-3], digest(frame)))
        at += size
    return payloads


def version_records(payloads):
    """Accept direct MT60 or the fixed status/version upload layouts only."""
    versions = []
    for payload, frame_hash in payloads:
        if len(payload) == 28 and payload[0] == 60:
            versions.append((payload, frame_hash))
            continue
        tail = payload
        if tail and tail[0] == 7:
            while len(tail) >= 8 and tail[0] == 7:
                tail = tail[8:]
            # Alarm uploads require end-of-data after status and version.
            if len(tail) != 40 or tail[-1] != 13:
                continue
            tail = tail[:-1]
        elif len(tail) >= 2 and tail[0] in (42, 44):
            tail = tail[2:]
            if len(tail) == 40 and tail[-1] == 13:
                tail = tail[:-1]
        else:
            continue
        if len(tail) == 39 and tail[0] == 10 and tail[11] == 60:
            versions.append((tail[11:], frame_hash))
    return versions


def target_version_qualification(path, expected_firmware_id, expected_rom,
                                 expected_version, final, restarted):
    checks = {name: False for name in (
        "exact_evidence_parts", "native_tx_count_hash_and_crc", "native_version_payload",
        "matched_host_observation_and_session", "registered_target_and_activation",
        "exact_target_and_warm_active_image")}
    report = {"source": "native-ncc-host-and-warm-image", "checks": checks,
              "qualified": False, "fresh_warm_contact_required": False,
              "vfd_identifier_banner_claimed": False}
    try:
        manifest = json.loads(path.read_bytes())
        if manifest["schema"] != "coinline.target-version-proof.v1":
            raise ValueError("Unsupported target-version proof schema")
        if manifest.get("native_tx_origin") not in ("captured", "recovered-log"):
            raise ValueError("Native TX evidence must declare its captured or recovered-log origin")
        required = {"native_tx", "wire_summary", "host_witness", "target_flash"}
        if set(manifest["parts"]) != required:
            raise ValueError("Target-version proof requires all four evidence parts")
        parts = {}
        for role, ref in manifest["parts"].items():
            raw = (path.parent / ref["path"]).read_bytes()
            if len(raw) != ref["bytes"] or digest(raw) != ref["sha256"]:
                raise ValueError("Target-version evidence length/hash mismatch: " + role)
            parts[role] = raw
        checks["exact_evidence_parts"] = True
        wire = json.loads(parts["wire_summary"])
        payloads = ncc_payloads(parts["native_tx"])
        checks["native_tx_count_hash_and_crc"] = (
            wire.get("event") == "wire_summary" and wire.get("route") == "ncc"
            and wire.get("truncated") is False
            and wire.get("tx_bytes") == len(parts["native_tx"])
            and wire.get("tx_sha256") == digest(parts["native_tx"]))
        host = json.loads(parts["host_witness"])["evidence"]
        observation = host["targetVersionObservation"]
        versions = version_records(payloads)
        matching = [(p, frame_hash) for p, frame_hash in versions
                    if digest(p) == observation.get("sha256")]
        # The fixed report carries seven identifier bytes and four software bytes.
        checks["native_version_payload"] = bool(matching) and all(
            p[1:8].decode("ascii") == expected_rom
            and p[8:12].decode("ascii") == expected_version for p, _ in matching)
        sessions = [s for s in host["sessions"] if s.get("id") == observation.get("sessionId")]
        checks["matched_host_observation_and_session"] = (
            observation.get("messageType") == 60 and observation.get("direction") == 1
            and observation.get("length") == 28
            and observation.get("controllerRom") == expected_rom
            and observation.get("controllerSoftware") == expected_version
            and bool(observation.get("id")) and len(sessions) == 1
            and sessions[0].get("status") == 1 and bool(sessions[0].get("endedAtUtc"))
            and sessions[0].get("terminalId") == host["activatedTargetBatch"].get("terminalId")
            and any(f.get("sessionId") == observation.get("sessionId")
                    and f.get("sentByHost") is False and f.get("matchedTargetTerminal") is True
                    and f.get("storedBytesComplete") is True
                    and f.get("completeIncomingStoredSha256") == frame_hash
                    for _, frame_hash in matching for f in host["frames"]))
        transition = host["currentTransition"]
        batch = host["activatedTargetBatch"]
        checks["registered_target_and_activation"] = (
            bool(expected_firmware_id)
            and host.get("terminalFirmwareVersionId") == expected_firmware_id
            and transition.get("targetFirmwareVersionId") == expected_firmware_id
            and transition.get("targetObservationId") == observation.get("id")
            and transition.get("activatedAutomatically") is True
            and transition.get("cancelledAtUtc") is None
            and transition.get("targetBatchId") == batch.get("id")
            and batch.get("status") == 2 and batch.get("scope") == 0
            and bool(batch.get("completedAtUtc"))
            and batch.get("nccSessionId") == observation.get("sessionId")
            and host.get("assignedTableSetId") == transition.get("targetSetId") == batch.get("tableSetId"))
        container = parts["target_flash"]
        checks["exact_target_and_warm_active_image"] = (
            len(container) == 64 + 1048576 and len(final) == len(restarted) == 1048576
            and container[64:] == final == restarted)
        report.update({"proof_sha256": digest(path.read_bytes()),
                       "native_tx_origin": manifest["native_tx_origin"],
                       "native_version_copies": len(matching),
                       "version_payload_sha256": observation.get("sha256"),
                       "host_observation_id": observation.get("id"),
                       "qualified": all(checks.values())})
    except (OSError, KeyError, AttributeError, TypeError, ValueError, UnicodeError) as error:
        report["error"] = str(error)
    return report
