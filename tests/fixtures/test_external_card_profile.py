# SPDX-License-Identifier: GPL-2.0-or-later
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
PORTABLE = ROOT / "tools/windows/portable"
sys.path.insert(0, str(PORTABLE))
from card_profile import load_card_profile


def profile_at(folder, *, program="a" * 64):
    folder.mkdir(parents=True)
    fixture = folder / "card.json"
    fixture.write_text(json.dumps({"type": "magstripe", "payload_body": ";12345678=3912?"}))
    data = {"schema": "coinline.external-card-profile.v1", "profile_id": "synthetic-reader-v1",
            "program_sha256": program, "readers": {"magnetic": [
                {"fixture": "card.json", "sha256": hashlib.sha256(fixture.read_bytes()).hexdigest()}]}}
    manifest = folder / "profile.json"
    manifest.write_text(json.dumps(data))
    return manifest, data


def test_external_profile_survives_move_and_detects_changed_fixture(tmp_path):
    original, _ = profile_at(tmp_path / "original")
    moved = tmp_path / "moved"
    shutil.copytree(original.parent, moved)
    env, identity = load_card_profile(moved / "profile.json", "a" * 64)
    assert env == {"COINLINE_MAG_CARD": str(moved / "card.json")}
    assert identity["manifest_sha256"] == hashlib.sha256(original.read_bytes()).hexdigest()
    assert "payload_body" not in json.dumps(identity)
    with (moved / "card.json").open("a") as stream:
        stream.write(" ")
    with pytest.raises(ValueError, match="SHA-256"):
        load_card_profile(moved / "profile.json", "a" * 64)


@pytest.mark.parametrize("change,error", [
    (lambda p: p.update(schema="coinline.external-card-profile.v2"), "schema"),
    (lambda p: p.update(program_sha256="b" * 64), "selected program"),
    (lambda p: p.update(classification_ranges=["test-only"]), "fields"),
    (lambda p: p.update(readers={"classification": []}), "readers"),
    (lambda p: p.update(readers={}), "readers"),
    (lambda p: p.update(readers={"magnetic": []}), "one to eight"),
    (lambda p: p["readers"].update(magnetic=p["readers"]["magnetic"] * 9), "one to eight"),
    (lambda p: p["readers"]["magnetic"].append(dict(p["readers"]["magnetic"][0])), "distinct"),
    (lambda p: p["readers"]["magnetic"][0].update(fixture="../outside.json"), "inside"),
    (lambda p: p["readers"].update(contact=p["readers"].pop("magnetic")), "declared reader"),
])
def test_reject_incompatible_and_ambiguous_profiles(tmp_path, change, error):
    manifest, data = profile_at(tmp_path / "profile")
    change(data)
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError, match=error):
        load_card_profile(manifest, "a" * 64)


def test_actual_launcher_preflight_resolves_profile_and_rejects_bad_binding(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("profile_launcher", PORTABLE / "launch.py")
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    package = tmp_path / "package"
    package.mkdir()
    monkeypatch.setattr(launcher, "ROOT", package)
    (package / "fixtures/cards").mkdir(parents=True)
    (package / launcher.SYNC_CONTACT_FIXTURE).write_text('{"type":"smartcard"}')
    program = package / "program.bin"
    program.write_bytes(b"fixture-program")
    digest = hashlib.sha256(program.read_bytes().ljust(1048576, b"\xff")).hexdigest()
    manifest, _ = profile_at(tmp_path / "external", program=digest)
    args = SimpleNamespace(profile="graphical", scale=None, maximize=None, sip=False, check=True,
                           mag_card=None, smart_card=None, card_profile=manifest, adsi=False)
    config = launcher.config_for_run("graphical")
    hardware_env = {"COINLINE_BOARD": "board-profile-11line-vfd.json", "COINLINE_MOTHERBOARD": "later",
                    "COINLINE_FIRMWARE": str(program)}
    hardware = (package / "data", package / "roms", hardware_env, "fixture")
    assert launcher.run(args, config, hardware) == 0
    mag, _, env, identity = launcher.selected_card_fixtures(args, config["cards"], hardware_env)
    assert mag == manifest.parent / "card.json"
    assert env == {"COINLINE_MAG_CARD": str(mag)}
    assert identity["profile_id"] == "synthetic-reader-v1"
    program.write_bytes(b"different-program")
    with pytest.raises(ValueError, match="selected program"):
        launcher.run(args, config, hardware)


def test_packager_includes_profile_loader(tmp_path, monkeypatch):
    path = ROOT / "tools/mingw64/build-portable.py"
    spec = importlib.util.spec_from_file_location("profile_packer", path)
    packer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(packer)
    staged = set()
    monkeypatch.setattr(packer, "copy_file", lambda src, dst: staged.add(dst.relative_to(tmp_path).as_posix()))
    packer.stage_files(tmp_path, tmp_path, None, None, True)
    assert "app/card_profile.py" in staged
    assert "docs/external-card-profiles.md" in staged
