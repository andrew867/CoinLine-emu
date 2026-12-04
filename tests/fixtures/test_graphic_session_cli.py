import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_production_download_trace_and_route_options_are_available():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/acceptance/graphic_session.py"), "--help"],
        check=True,
        capture_output=True,
        text=True,
    )
    for option in ("--flash-trace", "--wire-trace", "--pcm-trace", "--media-worker", "--ncc-port", "--code-server-number",
                   "--code-server-port", "--program-flash-state"):
        assert option in result.stdout


def test_missing_controller_is_rejected_before_launch(tmp_path):
    mame = tmp_path / "mamecoinline.exe"
    firmware = tmp_path / "flash.bin"
    rompath = tmp_path / "roms"
    mag_card = tmp_path / "mag-card.json"
    smart_card = tmp_path / "smart-card.json"
    mame.touch()
    firmware.write_bytes(bytes(1048576))
    rompath.mkdir()
    mag_card.write_text("{}")
    smart_card.write_text("{}")

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools/acceptance/graphic_session.py"),
            "--mame", str(mame),
            "--firmware", str(firmware),
            "--rompath", str(rompath),
            "--controller", str(tmp_path / "missing-controller.rom"),
            "--mag-card", str(mag_card),
            "--smart-card", str(smart_card),
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 2
    assert "--controller requires an existing local file" in result.stderr


def test_missing_sip_runtime_is_rejected_before_creating_a_run(tmp_path):
    files = {name: tmp_path / name for name in ("mame", "flash", "controller", "mag", "smart")}
    for path in files.values():
        path.touch()
    destination = tmp_path / "runs"
    result = subprocess.run(
        [sys.executable, "-S", str(ROOT / "tools/acceptance/graphic_session.py"),
         "--mame", str(files["mame"]), "--firmware", str(files["flash"]),
         "--controller", str(files["controller"]), "--mag-card", str(files["mag"]),
         "--smart-card", str(files["smart"]), "--adsi", "--output", str(destination)],
        capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "SIP runtime is unavailable" in result.stderr
    assert "requirements-sip.txt" in result.stderr
    assert not destination.exists()
