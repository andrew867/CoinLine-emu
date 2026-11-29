# SPDX-License-Identifier: GPL-2.0-or-later
from pathlib import Path
import sys

import pytest

ACCEPTANCE = Path(__file__).resolve().parents[2] / "tools/acceptance"
sys.path.insert(0, str(ACCEPTANCE))
from firmware_upgrade_evidence import (BLOCK_BYTES, IMAGE_BYTES, boot_qualification, digest,
                                       flash_trace_qualification, modem_wire_qualification, persisted,
                                       production_job_qualification, receiver_qualification,
                                       summarize, version_display_qualification)
from firmware_download_plan import firmware_applied_target
from run import normalize_manager_settings, validate_data_routes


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
