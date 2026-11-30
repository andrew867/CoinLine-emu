# SPDX-License-Identifier: GPL-2.0-or-later
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

PORTABLE = Path(__file__).resolve().parents[2] / "tools/windows/portable"
sys.path.insert(0, str(PORTABLE))
spec = importlib.util.spec_from_file_location("voice_environment_launcher", PORTABLE / "launch.py")
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


def test_explicit_prefixed_credential_reaches_child_without_hardware_overrides():
    source = {**os.environ, "COINLINE_TEST_VOICE_PASSWORD": "synthetic-secret",
              "COINLINE_BOARD": "inherited-incorrect-board", "COINLINE_UNSELECTED_PASSWORD": "unused"}
    env = {key: value for key, value in source.items() if not key.upper().startswith("COINLINE_")}
    env["COINLINE_BOARD"] = "selected-board"
    launcher.preserve_local_voice_credentials(env, [{"password_env": "COINLINE_TEST_VOICE_PASSWORD"}], source)
    code = """import json,os
print(json.dumps({'credential':os.environ.get('COINLINE_TEST_VOICE_PASSWORD')=='synthetic-secret',
'board':os.environ.get('COINLINE_BOARD'),'unselected':'COINLINE_UNSELECTED_PASSWORD' in os.environ}))
"""
    result = json.loads(subprocess.check_output([sys.executable, "-c", code], env=env, text=True))
    assert result == {"credential": True, "board": "selected-board", "unselected": False}


def test_single_acceptance_route_and_no_auth_route():
    env = {}
    launcher.preserve_local_voice_credentials(env, {"password_env": "COINLINE_TEST_VOICE_PASSWORD"},
                                               {"COINLINE_TEST_VOICE_PASSWORD": "synthetic-secret"})
    assert env == {"COINLINE_TEST_VOICE_PASSWORD": "synthetic-secret"}
    launcher.preserve_local_voice_credentials(env, [{"target": "2374"}])
    launcher.preserve_local_voice_credentials(env, None)


@pytest.mark.parametrize("source", ({}, {"COINLINE_TEST_VOICE_PASSWORD": ""}))
def test_missing_selected_credential_fails_before_child_start(source):
    with pytest.raises(ValueError, match="empty or missing"):
        launcher.preserve_local_voice_credentials({}, {"password_env": "COINLINE_TEST_VOICE_PASSWORD"}, source)


def test_credential_cannot_replace_generated_runtime_control():
    env = {"COINLINE_BOARD": "selected-board"}
    with pytest.raises(ValueError, match="runtime setting"):
        launcher.preserve_local_voice_credentials(env, {"password_env": "COINLINE_BOARD"},
                                                   {"COINLINE_BOARD": "synthetic-secret"})
    assert env == {"COINLINE_BOARD": "selected-board"}


def test_package_preflight_checks_filtered_child_credentials(tmp_path, monkeypatch):
    monkeypatch.setattr(launcher, "ROOT", tmp_path)
    monkeypatch.setattr(launcher, "require_sip_runtime", lambda **kwargs: None)
    monkeypatch.setattr(launcher, "media_worker_path", lambda: tmp_path / "worker")
    monkeypatch.setenv("COINLINE_BOARD", "synthetic-secret")
    for name in ("fixtures/cards/magcard-valid.json", launcher.SYNC_CONTACT_FIXTURE):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")
    config = launcher.config_for_run("oem")
    config["adsi"] = {"enabled": "yes", "username": "lab", "password_env": "COINLINE_BOARD"}
    hardware = (tmp_path / "state", tmp_path / "roms",
                {"COINLINE_BOARD": "board-profile-2line-vfd.json", "COINLINE_MOTHERBOARD": "earlier"}, "fixture")
    args = SimpleNamespace(profile="oem", scale=None, maximize=None, sip=False, check=True,
                           mag_card=None, smart_card=None, adsi=False)
    with pytest.raises(ValueError, match="runtime setting"):
        launcher.run(args, config, hardware)
