import importlib.util
from pathlib import Path


PATH = Path(__file__).resolve().parents[2] / "tools/acceptance/adsi_session_evidence.py"
SPEC = importlib.util.spec_from_file_location("guest_evidence", PATH)
EVIDENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EVIDENCE)


def test_actual_read_sequence_requires_last_result_and_zero_errors():
    injected = "ADSI serial RX 1.0 84\nADSI serial RX 1.1 05\n"
    trace = ("frame\tkind\tstat1\trdr1_before_internal_read\n"
             "60\trdr-pre\t8A\t00\n61\trdr-pre\t8A\t84\n"
             "90\tfinal\t02\t05\noverflow\t0\n")
    good = EVIDENCE.summarize_guest_reads(trace, injected)
    assert good["guest_consumption_verified"]
    assert good["guest_reads"] == good["consumed_bytes"] == 2
    for bad in (trace.replace("90\tfinal\t02\t05\n", ""),
                trace.replace("overflow\t0", "overflow\t1"),
                trace.replace("61\trdr-pre\t8A", "61\trdr-pre\tCA"),
                trace.replace("90\tfinal\t02\t05", "90\tfinal\t02\t04"),
                trace.replace("61\trdr-pre\t8A\t84\n", "")):
        assert not EVIDENCE.summarize_guest_reads(bad, injected)["guest_consumption_verified"]
