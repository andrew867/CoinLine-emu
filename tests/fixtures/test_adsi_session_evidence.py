# SPDX-License-Identifier: GPL-2.0-or-later
import importlib.util
from pathlib import Path


ACCEPTANCE = Path(__file__).resolve().parents[2] / "tools/acceptance"
spec = importlib.util.spec_from_file_location("adsi_session_evidence", ACCEPTANCE / "adsi_session_evidence.py")
evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evidence)


def test_native_evidence_rejects_partial_frames_missing_metrics_and_ambiguous_digits():
    import hashlib
    frame = bytes.fromhex("8405018e00860062")
    serial = "".join(f"ADSI serial RX {index / 120:.6f} {value:02X}\n"
                     for index, value in enumerate(frame * 5))
    mame = serial + "ADSI audio 1.0 CAS=0 carrier=0 framing_errors=0\nAverage speed: 99.9%\n"
    office = "SIP answered outbound\n" + "".join(
        f"jack D{digit}\n" for digit in "AD1D1B1AD1B0AD1B0AD1B")
    office += ("sip remote BYE acknowledged\nSIP remote hangup, CO loop current interrupted\n"
               "result seized=0 answered=0 offhook=0\n")
    summary = ("media worker summary ingress_packets=100 W_frames=100 ingress_rejected=0 "
               "bad_timestamp=0 overflow=0 concealed=0 starvation=0 missed_deadlines=0\n")
    hashes = [hashlib.sha256(frame).hexdigest()] * 5
    complete = evidence.summarize(mame, office + summary, hashes)
    assert complete["transport_and_native_frames_qualified"]
    assert complete["acknowledgements"] == 5
    assert complete["standalone_selections"] == ["1", "0", "0"]
    assert complete["screen_review_required"]
    for bad_mame, bad_office in (
        (mame, office),
        (mame.replace("framing_errors=0", "framing_errors=1"), office + summary),
        (mame + "ADSI live PCM underrun 1.5\n", office + summary),
        (mame, office + summary.replace("concealed=0", "concealed=1")),
        (mame, office.replace("sip remote BYE acknowledged\n", "") + summary),
        (mame, office.replace("offhook=0", "offhook=1") + summary),
        (mame, office.replace("result seized=0 answered=0 offhook=0\n", "") + summary),
        (mame, office.replace("jack DD\njack D1", "jack DD\njack DB\njack D1", 1) + summary),
        (mame.replace("ADSI serial RX 0.000000 84\n", "", 1), office + summary),
    ):
        assert not evidence.summarize(bad_mame, bad_office, hashes)["transport_and_native_frames_qualified"]
