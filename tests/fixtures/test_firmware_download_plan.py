# SPDX-License-Identifier: GPL-2.0-or-later
from pathlib import Path
import sys

import pytest

ACCEPTANCE = Path(__file__).resolve().parents[2] / "tools/acceptance"
sys.path.insert(0, str(ACCEPTANCE))
from firmware_download_plan import (BLOCK_BYTES, CRC_METADATA_BLOCK,
                                    DLA_RANGE_END_BLOCK, DLA_RANGE_START_BLOCK,
                                    DLA_SECTOR_START_BLOCKS, FLASH_SECTOR_BLOCKS,
                                    IMAGE_BYTES, crc16_xmodem,
                                    firmware_applied_target, main,
                                    program_flash_nvram,
                                    registered_download_plan, sha256)


def test_registered_plan_reports_exact_changed_blocks_without_modifying_images():
    source = bytes([0x11]) * IMAGE_BYTES
    target = bytearray(source)
    target[3 * BLOCK_BYTES + 7] = 0x22
    target[191 * BLOCK_BYTES + 9] = 0x33
    target[224 * BLOCK_BYTES + 11] = 0x44
    target = bytes(target)
    plan = registered_download_plan(source, target, [224])
    assert plan["kind"] == "registered-image-delta"
    assert plan["changed_blocks"] == [3, 191, 224]
    assert plan["requested_blocks"] == [3]
    assert plan["retained_blocks"] == [224]
    assert plan["firmware_metadata_block"] == CRC_METADATA_BLOCK
    assert plan["source_sha256"] != plan["target_sha256"]
    assert plan["block_crc16_xmodem"] == {
        "3": f"{crc16_xmodem(target[3 * BLOCK_BYTES:4 * BLOCK_BYTES]):04x}",
    }
    active = firmware_applied_target(source, target, [3])
    assert plan["expected_active_sha256"] == sha256(active)
    assert plan["expected_persisted_program_flash_sha256"] \
        == sha256(program_flash_nvram(active, sha256(source)))
    assert plan["active_image_seeded_program_flash_sha256"] \
        == sha256(program_flash_nvram(active))
    assert active[3 * BLOCK_BYTES:(3 + 1) * BLOCK_BYTES] == target[3 * BLOCK_BYTES:(3 + 1) * BLOCK_BYTES]
    assert active[224 * BLOCK_BYTES:(224 + 1) * BLOCK_BYTES] == source[224 * BLOCK_BYTES:(224 + 1) * BLOCK_BYTES]
    assert active[191 * BLOCK_BYTES:(191 + 1) * BLOCK_BYTES] != source[191 * BLOCK_BYTES:(191 + 1) * BLOCK_BYTES]
    assert source[3 * BLOCK_BYTES + 7] == 0x11


def test_cli_writes_exact_expected_active_image(tmp_path, monkeypatch):
    source = bytes([0x11]) * IMAGE_BYTES
    target = bytearray(source)
    target[3 * BLOCK_BYTES + 7] = 0x22
    target[208 * BLOCK_BYTES + 9] = 0x33
    target[224 * BLOCK_BYTES + 11] = 0x44
    target[231 * BLOCK_BYTES + 13] = 0x55
    target = bytes(target)
    source_path = tmp_path / "source.bin"
    target_path = tmp_path / "target.bin"
    manifest_path = tmp_path / "plan.json"
    active_path = tmp_path / "active.bin"
    nvram_path = tmp_path / "program_flash"
    source_path.write_bytes(source)
    target_path.write_bytes(target)
    monkeypatch.setattr(sys, "argv", [
        "firmware_download_plan.py",
        "--source", str(source_path),
        "--source-sha256", sha256(source),
        "--target", str(target_path),
        "--target-sha256", sha256(target),
        "--retain-dla-range",
        "--manifest", str(manifest_path),
        "--active-image", str(active_path),
        "--active-nvram", str(nvram_path),
    ])
    assert main() == 0
    plan = registered_download_plan(source, target, retain_dla_range=True)
    active = active_path.read_bytes()
    assert sha256(active) == plan["expected_active_sha256"]
    assert active == firmware_applied_target(source, target, plan["requested_blocks"])
    assert active[208 * BLOCK_BYTES:(208 + 1) * BLOCK_BYTES] \
        == source[208 * BLOCK_BYTES:(208 + 1) * BLOCK_BYTES]
    assert active[224 * BLOCK_BYTES:(224 + 1) * BLOCK_BYTES] \
        == source[224 * BLOCK_BYTES:(224 + 1) * BLOCK_BYTES]
    assert active[231 * BLOCK_BYTES:(231 + 1) * BLOCK_BYTES] \
        == source[231 * BLOCK_BYTES:(231 + 1) * BLOCK_BYTES]
    persisted = nvram_path.read_bytes()
    assert persisted[:64] == plan["expected_active_sha256"].encode("ascii")
    assert persisted[64:] == active
    assert sha256(persisted) == plan["active_image_seeded_program_flash_sha256"]


def test_program_flash_nvram_rejects_wrong_image_size():
    with pytest.raises(ValueError, match="exactly 1 MiB"):
        program_flash_nvram(bytes(IMAGE_BYTES - 1))


def test_program_flash_nvram_can_retain_the_original_seed_digest():
    image = bytes([0x22]) * IMAGE_BYTES
    source_digest = sha256(bytes([0x11]) * IMAGE_BYTES)
    persisted = program_flash_nvram(image, source_digest.upper())
    assert persisted[:64] == source_digest.encode("ascii")
    assert persisted[64:] == image


@pytest.mark.parametrize("seed", ["", "0" * 63, "0" * 65, "g" * 64])
def test_program_flash_nvram_rejects_invalid_seed_digest(seed):
    with pytest.raises(ValueError, match="seed digest"):
        program_flash_nvram(bytes(IMAGE_BYTES), seed)


def test_crc16_xmodem_standard_check_value():
    assert crc16_xmodem(b"123456789") == 0x31c3


@pytest.mark.parametrize("source_size,target_size", [
    (IMAGE_BYTES - 1, IMAGE_BYTES),
    (IMAGE_BYTES, IMAGE_BYTES + 1),
])
def test_registered_plan_rejects_wrong_image_sizes(source_size, target_size):
    with pytest.raises(ValueError, match="exactly 1 MiB"):
        registered_download_plan(bytes(source_size), bytes(target_size))


def test_registered_plan_rejects_identical_images():
    image = bytes(IMAGE_BYTES)
    with pytest.raises(ValueError, match="identical"):
        registered_download_plan(image, image)


@pytest.mark.parametrize("retained", [[-1], [256], [True]])
def test_registered_plan_rejects_invalid_retained_block(retained):
    source = bytes(IMAGE_BYTES)
    target = bytearray(source)
    target[0] = 1
    with pytest.raises(ValueError, match="Retained block"):
        registered_download_plan(source, bytes(target), retained)


def test_active_dla_sector_retains_complete_64k_sector():
    source = bytes([0x11]) * IMAGE_BYTES
    target = bytearray(source)
    target[3 * BLOCK_BYTES + 7] = 0x22
    target[224 * BLOCK_BYTES + 11] = 0x33
    target[231 * BLOCK_BYTES + 13] = 0x44
    target[239 * BLOCK_BYTES + 17] = 0x55
    target = bytes(target)
    plan = registered_download_plan(source, target, active_dla_sector_start=224)
    assert plan["active_dla_sector_start"] == 224
    assert plan["retained_blocks"] == list(range(224, 224 + FLASH_SECTOR_BLOCKS))
    assert plan["requested_blocks"] == [3]
    assert plan["changed_blocks"] == [3, 224, 231, 239]


@pytest.mark.parametrize("start", [0, 207, 209, 223, 225, True])
def test_registered_plan_rejects_invalid_active_dla_sector(start):
    source = bytes(IMAGE_BYTES)
    target = bytearray(source)
    target[0] = 1
    with pytest.raises(ValueError, match="Active DLA sector"):
        registered_download_plan(source, bytes(target), active_dla_sector_start=start)


def test_active_dla_sector_starts_are_64k_aligned():
    assert DLA_SECTOR_START_BLOCKS == (208, 224)
    assert FLASH_SECTOR_BLOCKS == 16


def test_dla_range_retains_both_64k_sectors():
    source = bytes([0x11]) * IMAGE_BYTES
    target = bytearray(source)
    target[3 * BLOCK_BYTES + 7] = 0x22
    for index in (208, 215, 224, 231, 239):
        target[index * BLOCK_BYTES + index] = 0x33
    target = bytes(target)
    plan = registered_download_plan(source, target, retain_dla_range=True)
    assert plan["retain_dla_range"] is True
    assert plan["retained_blocks"] == list(range(DLA_RANGE_START_BLOCK, DLA_RANGE_END_BLOCK))
    assert plan["requested_blocks"] == [3]
    assert plan["changed_blocks"] == [3, 208, 215, 224, 231, 239]


@pytest.mark.parametrize("retain", [None, 0, 1, "yes"])
def test_registered_plan_rejects_non_boolean_dla_range_retention(retain):
    source = bytes(IMAGE_BYTES)
    target = bytearray(source)
    target[0] = 1
    with pytest.raises(ValueError, match="DLA range retention"):
        registered_download_plan(source, bytes(target), retain_dla_range=retain)
