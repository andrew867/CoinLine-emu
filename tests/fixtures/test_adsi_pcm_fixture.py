"""Deterministic analogue acceptance stimulus geometry and integrity."""

import hashlib
import importlib
import struct


def test_single_connect_stimulus(coinline_emu_root, monkeypatch):
    monkeypatch.syspath_prepend(str(coinline_emu_root / "tools" / "acceptance"))
    fixture = importlib.import_module("adsi_pcm_fixture")
    raw, meta = fixture.stimulus()
    samples = [item[0] for item in struct.iter_unpack("<h", raw)]
    assert meta["sample_rate"] == 8000
    assert len(samples) == meta["samples"]
    assert meta["cas_end"] - meta["cas_start"] == 680
    assert meta["fsk_segment_start"] - meta["cas_end"] == 320 * 8
    assert meta["fsk_segment_end"] - meta["fsk_segment_start"] == 1814
    assert all(x == 0 for x in samples[:meta["cas_start"]])
    assert any(x != 0 for x in samples[meta["cas_start"]:meta["cas_end"]])
    assert all(x == 0 for x in samples[meta["cas_end"]:meta["fsk_segment_start"]])
    assert len(samples[meta["fsk_segment_end"]:]) == 16000
    assert all(x == 0 for x in samples[meta["fsk_segment_end"]:])
    assert sum(fixture.CONNECT) % 256 == 0
    assert hashlib.sha256(raw).hexdigest() == meta["sha256"]
    assert fixture.stimulus()[0] == raw


def test_captured_connect_is_unmodified(coinline_emu_root, monkeypatch):
    monkeypatch.syspath_prepend(str(coinline_emu_root / "tools" / "acceptance"))
    fixture = importlib.import_module("adsi_pcm_fixture")
    captured = struct.pack("<hhh", -32768, 0, 32767)
    raw, meta = fixture.stimulus(100, captured)
    assert raw[2 * meta["fsk_segment_start"]:2 * meta["fsk_segment_end"]] == captured


def test_registered_long_frames_have_fixed_identity_and_waveform_geometry(coinline_emu_root,
                                                                           monkeypatch):
    monkeypatch.syspath_prepend(str(coinline_emu_root / "tools" / "acceptance"))
    fixture = importlib.import_module("adsi_pcm_fixture")
    frames = fixture.registered_frames()
    assert {name: len(frame) for name, frame in frames.items()} == {
        "connect": 8,
        "welcome_192": 192,
        "welcome_211": 211,
        "news_182": 182,
        "release": 9,
    }
    expected = {
        "welcome_192": ("2ec81d075c3ad30a114dd575365cae347f969cd5a6a30eff68ebd15d544060aa",
                        14080),
        "welcome_211": ("2ee129469116bb9886ca365650d4acfb8ea0ff419a0c1464cf197f80afcd24d9",
                        15347),
    }
    for name, (sha256, fsk_samples) in expected.items():
        frame = frames[name]
        raw, meta = fixture.stimulus(frame=frame)
        assert hashlib.sha256(frame).hexdigest() == sha256
        assert sum(frame) % 256 == 0
        assert meta["frame_bytes"] == len(frame)
        assert meta["frame_sha256"] == sha256
        assert meta["fsk_segment_end"] - meta["fsk_segment_start"] == fsk_samples
        assert fixture.stimulus(frame=frame)[0] == raw
    raw, report = fixture.conversation([frames["connect"], frames["welcome_211"]])
    assert report["sample_rate"] == 8000
    assert [event["frame_bytes"] for event in report["events"]] == [8, 211]
    assert report["events"][0]["transfer_start"] == 8000
    assert report["events"][0]["transfer_end"] < report["events"][1]["transfer_start"]
    assert hashlib.sha256(raw).hexdigest() == report["sha256"]
    assert fixture.conversation([frames["connect"], frames["welcome_211"]])[0] == raw
