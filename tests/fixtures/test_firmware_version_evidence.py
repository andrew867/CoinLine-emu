# SPDX-License-Identifier: GPL-2.0-or-later
import copy
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/acceptance"))
from firmware_version_evidence import digest, ncc_payloads, target_version_qualification


def framed(payload):
    raw = bytes([2, 0, len(payload) + 10]) + bytes(5) + payload
    crc = 0
    for byte in raw:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
    return raw + crc.to_bytes(2, "little") + b"\x03"


@pytest.fixture
def version_proof(tmp_path):
    payload = b"\x3cTARGET1V2.0" + bytes(16)
    frame = framed(bytes([44, 0, 10]) + bytes(10) + payload)
    active = bytes(1048576)
    observation = {"id": "observation", "sessionId": "session", "messageType": 60,
                   "direction": 1, "length": 28, "sha256": digest(payload),
                   "controllerRom": "TARGET1", "controllerSoftware": "V2.0"}
    host = {"targetVersionObservation": observation,
            "sessions": [{"id": "session", "status": 1, "endedAtUtc": "2026-01-01T00:01:00Z", "terminalId": "terminal"}],
            "frames": [{"sessionId": "session", "sentByHost": False, "matchedTargetTerminal": True,
                        "storedBytesComplete": True, "completeIncomingStoredSha256": digest(frame)}],
            "currentTransition": {"targetFirmwareVersionId": "target", "targetObservationId": "observation",
                                  "activatedAutomatically": True, "cancelledAtUtc": None,
                                  "targetBatchId": "batch", "targetSetId": "set"},
            "terminalFirmwareVersionId": "target", "assignedTableSetId": "set",
            "activatedTargetBatch": {"id": "batch", "terminalId": "terminal", "nccSessionId": "session",
                                     "scope": 0, "status": 2, "completedAtUtc": "2026-01-01T00:01:00Z", "tableSetId": "set"}}
    wire = {"event": "wire_summary", "route": "ncc", "truncated": False,
            "tx_bytes": len(frame), "tx_sha256": digest(frame)}
    parts = {"native_tx": frame, "wire_summary": json.dumps(wire).encode(),
             "host_witness": json.dumps({"evidence": host}).encode(),
             "target_flash": digest(bytes(1048576)).encode() + active}

    def save(parts_to_save=parts):
        manifest = {"schema": "coinline.target-version-proof.v1", "native_tx_origin": "recovered-log", "parts": {}}
        for role, raw in parts_to_save.items():
            (tmp_path / role).write_bytes(raw)
            manifest["parts"][role] = {"path": role, "bytes": len(raw), "sha256": digest(raw)}
        path = tmp_path / "proof.json"
        path.write_text(json.dumps(manifest))
        return path
    return parts, host, wire, active, save


def test_native_version_identity_and_warm_image_need_no_vfd_banner(version_proof):
    parts, host, wire, active, save = version_proof
    report = target_version_qualification(save(), "target", "TARGET1", "V2.0", active, active)
    assert report["qualified"] and all(report["checks"].values())
    assert not report["vfd_identifier_banner_claimed"]


@pytest.mark.parametrize("fault", ["byte", "crc", "count", "hash", "truncated", "route", "observation",
    "version", "session", "terminal", "frame", "direction", "firmware", "activation", "batch", "warm", "target", "missing"])
def test_refuse_wrong_native_host_or_warm_evidence(version_proof, fault):
    parts, host, wire, active, save = version_proof
    parts = copy.deepcopy(parts)
    restarted = active
    if fault == "byte":
        path = save();(path.parent / "native_tx").write_bytes(b"changed")
        assert not target_version_qualification(path, "target", "TARGET1", "V2.0", active, active)["qualified"]
        return
    if fault == "crc":
        data = bytearray(parts["native_tx"]);data[-3] ^= 1;parts["native_tx"] = bytes(data)
        wire.update(tx_sha256=digest(data))
    elif fault == "count": wire["tx_bytes"] += 1
    elif fault == "hash": wire["tx_sha256"] = "0" * 64
    elif fault == "truncated": wire["truncated"] = True
    elif fault == "route": wire["route"] = "code_server"
    elif fault == "observation": host["targetVersionObservation"]["sha256"] = "0" * 64
    elif fault == "version": host["targetVersionObservation"]["controllerSoftware"] = "V2.1"
    elif fault == "session": host["targetVersionObservation"]["sessionId"] = "other"
    elif fault == "terminal": host["sessions"][0]["terminalId"] = "other"
    elif fault == "frame": host["frames"][0]["completeIncomingStoredSha256"] = "0" * 64
    elif fault == "direction": host["targetVersionObservation"]["direction"] = 0
    elif fault == "firmware": host["terminalFirmwareVersionId"] = "other"
    elif fault == "activation": host["currentTransition"]["activatedAutomatically"] = False
    elif fault == "batch": host["activatedTargetBatch"]["status"] = 0
    elif fault == "warm": restarted = b"\x01" + active[1:]
    elif fault == "target": parts["target_flash"] = parts["target_flash"][:-1] + b"\x01"
    elif fault == "missing": del parts["target_flash"]
    parts["wire_summary"] = json.dumps(wire).encode()
    parts["host_witness"] = json.dumps({"evidence": host}).encode()
    report = target_version_qualification(save(parts), "target", "TARGET1", "V2.0", active, restarted)
    assert not report["qualified"], fault


@pytest.mark.parametrize("raw", [b"", b"\x02", b"bad", framed(b"x")[:-1]])
def test_incomplete_frame_cannot_supply_version(raw):
    if raw:
        with pytest.raises(ValueError): ncc_payloads(raw)
    else:
        assert ncc_payloads(raw) == []


@pytest.mark.parametrize("fault", ["parent", "status", "nesting", "version-boundary", "end"])
def test_refuse_rehashed_crc_valid_wrong_parent_or_nesting(version_proof, fault):
    parts, host, wire, active, save = version_proof
    payload = bytearray(ncc_payloads(parts["native_tx"])[0][0])
    if fault == "parent": payload[0] = 43
    elif fault == "status": payload[2] = 11
    elif fault == "nesting": payload.insert(13, 0)
    elif fault == "version-boundary": payload[13] = 61
    elif fault == "end": payload += b"\x0e"
    frame = framed(payload)
    parts["native_tx"] = frame
    wire.update(tx_bytes=len(frame), tx_sha256=digest(frame))
    host["frames"][0]["completeIncomingStoredSha256"] = digest(frame)
    parts["wire_summary"] = json.dumps(wire).encode()
    parts["host_witness"] = json.dumps({"evidence": host}).encode()
    assert not target_version_qualification(save(parts), "target", "TARGET1", "V2.0", active, active)["qualified"]
