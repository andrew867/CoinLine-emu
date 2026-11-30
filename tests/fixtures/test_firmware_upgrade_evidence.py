# SPDX-License-Identifier: GPL-2.0-or-later
import copy
import json
from pathlib import Path
import sys

import pytest

ACCEPTANCE = Path(__file__).resolve().parents[2] / "tools/acceptance"
sys.path.insert(0, str(ACCEPTANCE))
from firmware_upgrade_evidence import (BLOCK_BYTES, IMAGE_BYTES, boot_qualification, digest,
                                       flash_trace_qualification, modem_wire_qualification, persisted,
                                       production_job_qualification,
                                       production_recovery_qualification, receiver_qualification,
                                       summarize, version_display_qualification)
from firmware_download_plan import firmware_applied_target
from run import normalize_manager_settings, validate_data_routes


def recovery_evidence():
    return {
        "schema": "coinline.dla.recovery.v1",
        "source": "coinline-production",
        "job": {
            "id": "00000000-0000-4000-8000-000000000001",
            "firmwareId": "registered-target",
            "source": {
                "firmwareVersionId": "00000000-0000-4000-8000-000000000002",
                "firmwareVersion": "SRC0001",
                "dlaVersion": "X1.3",
                "sha256": "a" * 64,
            },
            "target": {
                "artifactId": "00000000-0000-4000-8000-000000000003",
                "firmwareVersion": "DST0001",
                "dlaVersion": "V1.3",
                "sha256": "b" * 64,
            },
            "compatibility": {
                "ruleId": "00000000-0000-4000-8000-000000000004",
                "requiredTerminalFirmwareVersionId": "00000000-0000-4000-8000-000000000002",
            },
            "approvedBlocks": [1, 2],
        },
        "mt94": {
            "original": {
                "scheduleId": "00000000-0000-4000-8000-000000000005",
                "batchId": "00000000-0000-4000-8000-000000000006",
                "nccSessionId": "00000000-0000-4000-8000-000000000007",
                "tableNumber": 94,
                "payloadSha256": "c" * 64,
                "mt14Acknowledged": True,
            },
            "assignmentCount": 1,
            "replacementAssignmentsBetweenSessions": 0,
            "noReplacementAssignedBetweenSessions": True,
        },
        "interruption": {"configuredPacket": 2},
        "sessions": [
            {
                "sessionId": "00000000-0000-4000-8000-000000000008",
                "ordinal": 1,
                "acceptedAtUtc": "2026-11-29T10:00:00Z",
                "closedAtUtc": "2026-11-29T10:00:01Z",
                "requestReason": 1,
                "requestedBlocks": [1, 2],
                "deliveredBlocks": [],
                "xmodemPacketsWritten": 2,
                "xmodemPacketsAcknowledged": 1,
                "configuredInterruptionPacket": 2,
                "observedInterruptionPacket": 2,
                "interrupted": True,
                "success": False,
                "closeDisposition": "injected-after-packet",
            },
            {
                "sessionId": "00000000-0000-4000-8000-000000000009",
                "ordinal": 2,
                "acceptedAtUtc": "2026-11-29T10:01:00Z",
                "closedAtUtc": "2026-11-29T10:01:10Z",
                "requestReason": 2,
                "requestedBlocks": [1, 2],
                "deliveredBlocks": [1, 2],
                "xmodemPacketsWritten": 8,
                "xmodemPacketsAcknowledged": 8,
                "configuredInterruptionPacket": 0,
                "observedInterruptionPacket": None,
                "interrupted": False,
                "success": True,
                "closeDisposition": "transfer-complete",
            },
        ],
        "finalDisposition": "completed",
    }


def test_manager_export_settings_aliases_and_explicit_precedence():
    exported = {"wireId": "2025550100", "nccPort": 44100, "craftPin": "00000"}
    normalized = normalize_manager_settings(exported)
    assert (normalized["line"], normalized["ncc_port"], normalized["pin"]) == ("2025550100", 44100, "00000")
    assert "pin" not in exported
    explicit = normalize_manager_settings({**exported, "pin": "11111", "ncc_port": 4000})
    assert explicit["pin"] == "11111"
    assert explicit["ncc_port"] == 4000


def test_upgrade_block_comparison_and_seed_binding(tmp_path):
    seed = bytes(IMAGE_BYTES)
    before = bytearray(seed)
    before[17] = 1
    after = bytearray(before)
    after[BLOCK_BYTES + 17] = 2
    after[128 * BLOCK_BYTES + 2] = 3
    file = tmp_path / "program_flash"
    file.write_bytes(digest(seed).encode("ascii") + after)
    assert persisted(file, digest(seed)) == after
    with pytest.raises(ValueError, match="seed binding"):
        persisted(file, digest(bytes([1]) * IMAGE_BYTES))
    report = summarize(seed, before, after, after, [1])
    assert report["changed_blocks"] == [1, 128]
    assert report["expected"]["matches_requested_blocks"]
    assert report["expected"]["changed_outside_requested_blocks"] == [128]
    assert not report["service_and_restart_qualified"]
    assert not report["qualified"]
    assert all(chip["before_sha256"] != chip["after_sha256"] for chip in report["chips"])
    mismatch = summarize(seed, before, after, seed, [1, 128])
    assert mismatch["expected"]["mismatched_blocks"] == [1, 128]
    with pytest.raises(ValueError, match="target image"):
        summarize(seed, before, after, expected_blocks=[1])
    with pytest.raises(ValueError, match="Block indices"):
        summarize(seed, before, after, seed, [256])


def test_complete_qualification_requires_raw_flash_restart_service_and_version(tmp_path):
    seed = bytes(IMAGE_BYTES)
    target = bytearray(seed)
    target[BLOCK_BYTES + 1] = 3
    target = bytes(target)
    active = firmware_applied_target(seed, target, [1])
    trace = tmp_path / "flash.jsonl"
    trace.write_text("\n".join((
        '{"event":"erase_begin","block_4k":1}',
        '{"event":"erase_complete","block_4k":1}',
        '{"event":"program_begin","block_4k":1,"program_error":false}',
        '{"event":"program_complete","block_4k":1}',
        '{"event":"summary","program_begin":1,"program_complete":1,"erase_begin":1,"erase_complete":1}',
    )) + "\n", encoding="utf-8")
    flash = flash_trace_qualification(trace, [1])
    assert flash["qualified"]
    wire_trace = tmp_path / "wire.jsonl"
    wire_trace.write_text("\n".join((
        '{"event":"wire_summary","route":"ncc","tx_bytes":5,"rx_bytes":7,'
        '"tx_sha256":"' + "1" * 64 + '","rx_sha256":"' + "2" * 64 + '","truncated":false}',
        '{"event":"wire_summary","route":"code_server","tx_bytes":11,"rx_bytes":13,'
        '"tx_sha256":"' + "3" * 64 + '","rx_sha256":"' + "4" * 64 + '","truncated":false}',
    )) + "\n", encoding="utf-8")
    wire = modem_wire_qualification(wire_trace)
    assert wire["qualified"]
    production = {"source": "coinline-production", "qualified": True}
    version = {"expected_version": "target 2.0", "qualified": True}
    report = summarize(seed, seed, active, target, [1], flash_trace=flash, wire_trace=wire,
                       post_restart=active, boot_ready=True, receiver_ready=True,
                       production_job=production, version_display=version)
    assert report["service_and_restart_qualified"]
    assert report["qualified"]
    missing_version = summarize(seed, seed, active, target, [1], flash_trace=flash, wire_trace=wire,
                                post_restart=active, boot_ready=True, receiver_ready=True,
                                production_job=production)
    assert not missing_version["qualified"]


def test_raw_post_restart_observation_parsers(tmp_path):
    boot = tmp_path / "boot.jsonl"
    boot.write_text('{"milestone":"protocol_ready","telephony_ready":true,'
                    '"ready_sequence_completed":true}\n', encoding="utf-8")
    events = tmp_path / "events.tsv"
    events.write_text("1\tinput\thook off\n2\tinput\thook on\n", encoding="utf-8")
    keypad = tmp_path / "keypad.jsonl"
    keypad.write_text('{"event":"tp_key_event_reported_to_cp","reason":"line_connection"}\n',
                      encoding="utf-8")
    production = tmp_path / "production.json"
    production.write_text('{"source":"coinline-production","phase":"code-server-transfer-complete",'
                          '"success":true,"firmware_id":"target","artifactSha256":"abc",'
                          '"requestedBlocks":[1],"deliveredBlocks":[1],"xmodemPackets":5}\n',
                          encoding="utf-8")
    snapshots = tmp_path / "vfd.jsonl"
    snapshots.write_text('{"text":["target 2.0          ","                    "]}\n',
                         encoding="utf-8")
    assert boot_qualification(boot)
    assert receiver_qualification(events, keypad)
    assert production_job_qualification(production, "target", "abc", [1])["qualified"]
    assert not production_job_qualification(production, "target", "def", [1])["qualified"]
    observed = version_display_qualification(snapshots, "target 2.0")
    assert observed["qualified"]
    assert observed["expected_version_sha256"] == digest(b"target 2.0")
    assert "expected_version" not in observed
    assert not version_display_qualification(snapshots, "target 2.1")["qualified"]


def test_production_recovery_requires_two_exact_sessions_and_one_mt94(tmp_path):
    evidence = recovery_evidence()
    path = tmp_path / "recovery.json"
    path.write_text(json.dumps(evidence), encoding="utf-8")
    observed = production_recovery_qualification(
        path, "registered-target", "a" * 64, "b" * 64, [1, 2])
    assert observed["qualified"]
    assert observed["failures"] == []
    assert observed["request_reasons"] == [1, 2]

    cases = [
        ("schema", lambda item: item.__setitem__("schema", "wrong")),
        ("compatibility_binding", lambda item: item["job"]["compatibility"].__setitem__(
            "requiredTerminalFirmwareVersionId", "00000000-0000-4000-8000-000000000099")),
        ("mt14_acknowledged", lambda item: item["mt94"]["original"].__setitem__(
            "mt14Acknowledged", False)),
        ("mt94_replacement_assignments", lambda item: item["mt94"].__setitem__(
            "replacementAssignmentsBetweenSessions", 1)),
        ("unique_session_ids", lambda item: item["sessions"][1].__setitem__(
            "sessionId", item["sessions"][0]["sessionId"])),
        ("session_time_order", lambda item: item["sessions"][1].__setitem__(
            "acceptedAtUtc", "2026-11-29T09:59:00Z")),
        ("request_reasons", lambda item: item["sessions"][1].__setitem__("requestReason", 1)),
        ("session_requested_blocks", lambda item: item["sessions"][1].__setitem__(
            "requestedBlocks", [1])),
        ("request_digest_absent", lambda item: item["sessions"][0].__setitem__(
            "requestSha256", "d" * 64)),
        ("first_packets_acknowledged", lambda item: item["sessions"][0].__setitem__(
            "xmodemPacketsAcknowledged", 2)),
        ("second_delivered_blocks", lambda item: item["sessions"][1].__setitem__(
            "deliveredBlocks", [1])),
        ("second_completed_result", lambda item: item["sessions"][1].__setitem__(
            "success", False)),
        ("final_disposition", lambda item: item.__setitem__("finalDisposition", "retry-pending")),
    ]
    for expected_failure, mutate in cases:
        candidate = copy.deepcopy(evidence)
        mutate(candidate)
        path.write_text(json.dumps(candidate), encoding="utf-8")
        rejected = production_recovery_qualification(
            path, "registered-target", "a" * 64, "b" * 64, [1, 2])
        assert not rejected["qualified"], expected_failure
        assert expected_failure in rejected["failures"]

    boolean_count = copy.deepcopy(evidence)
    boolean_count["mt94"]["assignmentCount"] = True
    path.write_text(json.dumps(boolean_count), encoding="utf-8")
    rejected = production_recovery_qualification(
        path, "registered-target", "a" * 64, "b" * 64, [1, 2])
    assert "mt94_assignment_count" in rejected["failures"]


def test_recovery_qualification_requires_unchanged_flash_and_strict_wire_sessions():
    seed = bytes(IMAGE_BYTES)
    target = bytearray(seed)
    target[BLOCK_BYTES + 1] = 3
    target = bytes(target)
    active = firmware_applied_target(seed, target, [1])
    flash = {"qualified": True}
    wire = {"qualified": True, "recovery_qualified": True}
    recovery = {"source": "coinline-production", "qualified": True}
    version = {"qualified": True}
    complete = summarize(seed, seed, active, target, [1], flash_trace=flash,
                         wire_trace=wire, post_restart=active, boot_ready=True,
                         receiver_ready=True, production_recovery=recovery,
                         interrupted=seed, version_display=version)
    assert complete["qualification"]["interrupted_flash_matches_pre_job"] is True
    assert complete["qualified"]
    changed = summarize(seed, seed, active, target, [1], flash_trace=flash,
                        wire_trace=wire, post_restart=active, boot_ready=True,
                        receiver_ready=True, production_recovery=recovery,
                        interrupted=active, version_display=version)
    assert changed["qualification"]["interrupted_flash_matches_pre_job"] is False
    assert not changed["qualified"]
    missing = summarize(seed, seed, active, target, [1], flash_trace=flash,
                        wire_trace=wire, post_restart=active, boot_ready=True,
                        receiver_ready=True, production_recovery=recovery,
                        version_display=version)
    assert missing["qualification"]["interrupted_flash_matches_pre_job"] is None
    assert not missing["qualified"]
    legacy_wire = summarize(seed, seed, active, target, [1], flash_trace=flash,
                            wire_trace={"qualified": True}, post_restart=active,
                            boot_ready=True, receiver_ready=True,
                            production_recovery=recovery, interrupted=seed,
                            version_display=version)
    assert not legacy_wire["qualified"]


def test_modem_wire_requires_complete_ncc_and_code_server_sessions(tmp_path):
    wire = tmp_path / "wire.jsonl"
    wire.write_text('{"event":"wire_summary","route":"code_server","tx_bytes":1,"rx_bytes":1,'
                    '"tx_sha256":"' + "a" * 64 + '","rx_sha256":"' + "b" * 64
                    + '","truncated":false}\n', encoding="utf-8")
    assert not modem_wire_qualification(wire)["qualified"]


@pytest.mark.parametrize("settings", [
    {"ncc_port": 0}, {"code_server_number": "2130706433", "code_server_port": 4001},
    {"code_server_number": "2130706434"}, {"code_server_port": 4001},
    {"code_server_number": "2130706434", "code_server_port": True},
])
def test_invalid_code_server_routes(settings):
    with pytest.raises(ValueError):
        validate_data_routes(settings)


def test_optional_distinct_code_server_alias():
    assert validate_data_routes({}) == {"ncc_port": 4000}
    settings = {"code_server_number": "2130706434", "code_server_port": 4001}
    assert validate_data_routes(settings) == {**settings, "ncc_port": 4000}
