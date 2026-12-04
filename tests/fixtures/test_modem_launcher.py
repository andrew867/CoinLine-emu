import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools/windows/portable"))
sys.path.insert(0,str(ROOT/"tools/modem-bridge"))
from modem_launcher import selected_modem


def test_default_and_invalid_modes(tmp_path):
    assert selected_modem({},tmp_path) is None
    for value in ({"mode":"invalid"},{"mode":"serial-at"},{"mode":"tcp","config":"ignored.json"}):
        with pytest.raises(ValueError):selected_modem(value,tmp_path)


def test_mode_mismatch_and_missing_tool_fail_before_launch(tmp_path,monkeypatch):
    config=tmp_path/"modem.json"
    config.write_text(json.dumps({"backend":"sip-minimodem","sip_peer_host":"127.0.0.1",
       "sip_targets":{"ncc":"fixture"},"minimodem_path":"missing-explicit-test-tool"}))
    with pytest.raises(ValueError,match="does not match"):selected_modem({"mode":"serial-at","config":config.name},tmp_path)
    with pytest.raises(ValueError):selected_modem({"mode":"sip-minimodem","config":config.name},tmp_path)


def test_packager_includes_exact_optional_adapter_sources(tmp_path,monkeypatch):
    spec=importlib.util.spec_from_file_location("modem_packer",ROOT/"tools/mingw64/build-portable.py")
    packer=importlib.util.module_from_spec(spec);spec.loader.exec_module(packer)
    sources={}
    def collect(src,dst):
        sources[dst.relative_to(tmp_path).as_posix()]=src
    monkeypatch.setattr(packer,"copy_file",collect)
    packer.stage_files(tmp_path,tmp_path,None,None,True)
    for name in ("modem_bridge","modem_protocol","modem_serial","modem_sip","modem_minimodem"):
        assert sources[f"app/{name}.py"]==ROOT/f"tools/modem-bridge/{name}.py"
        assert sources[f"app/{name}.py"].is_file()
    assert sources["app/modem_launcher.py"]==ROOT/"tools/windows/portable/modem_launcher.py"
    assert "docs/external-modem-transports.md" in sources
