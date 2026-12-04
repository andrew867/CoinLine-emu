# SPDX-License-Identifier: GPL-2.0-or-later
import json

import pytest

from test_firmware_intermediate_evidence import (
    recovery_fixture, encoded, backed_up_sector_qualification, digest, load_recovery_proof)


def application_fixture():
    before, after, proof = recovery_fixture()
    original = proof["parts"]["original_decision"]
    approval = json.loads(proof["parts"]["approval"])
    approval.update(schema="coinline.firmware.criterion-application.v1",
                    criterionId="backed-up-erased-sector-v1",
                    representsNewUserDecisionOrWaiver=False,
                    parentDecisionSha256=digest(original), parentDecisionBytes=len(original))
    proof["parts"]["approval"] = encoded(approval)
    return before, after, proof


def test_distinct_derived_application_binds_exact_independent_original():
    before, after, proof = application_fixture()
    result = backed_up_sector_qualification(before, after, proof, "job-a")
    assert result["qualified"] and all(result["checks"].values())
    assert result["criterion_id"] == "backed-up-erased-sector-v1"
    assert result["approval_schema"] == "coinline.firmware.criterion-application.v1"
    assert result["original_decision_sha256"] == digest(proof["parts"]["original_decision"])


@pytest.mark.parametrize("fault", ["criteria-list", "criteria-string", "criteria-object", "criteria-missing",
    "criterion-id", "remaining", "decision-schema", "unknown-schema", "new-decision", "missing-parent",
    "wrong-parent-hash", "wrong-parent-bytes", "bool-parent-bytes", "forged-parent", "derived-parent",
    "missing-pin", "repinned-parent", "wrong-auth"])
def test_refuse_rehashed_wrong_criterion_or_derived_parent(fault):
    before, after, proof = application_fixture()
    parts = proof["parts"]
    approval = json.loads(parts["approval"])
    original = json.loads(parts["original_decision"])
    if fault == "criteria-list": approval["acceptedIntermediateCriteria"] = ["anything"]
    elif fault == "criteria-string": approval["acceptedIntermediateCriteria"] = "x"
    elif fault == "criteria-object": approval["acceptedIntermediateCriteria"] = {"a": 1}
    elif fault == "criteria-missing": del approval["acceptedIntermediateCriteria"]
    elif fault == "criterion-id": approval["criterionId"] = "unchanged-flash"
    elif fault == "remaining": approval["requiredRemainingCriteria"] = ["only backup"]
    elif fault == "decision-schema": approval["schema"] = "coinline.demo.explicit-gate8-criterion-decision.v1"
    elif fault == "unknown-schema": approval["schema"] = "anything"
    elif fault == "new-decision": approval["representsNewUserDecisionOrWaiver"] = True
    elif fault == "missing-parent": del parts["original_decision"]
    elif fault == "wrong-parent-hash": approval["parentDecisionSha256"] = "0" * 64
    elif fault == "wrong-parent-bytes": approval["parentDecisionBytes"] += 1
    elif fault == "bool-parent-bytes": approval["parentDecisionBytes"] = True
    elif fault == "missing-pin": del proof["original_decision_sha256"]
    elif fault in ("forged-parent", "derived-parent", "repinned-parent"):
        if fault == "derived-parent": original["schema"] = "coinline.firmware.criterion-application.v1"
        else: original["acceptedIntermediateCriteria"] = ["anything"]
        parts["original_decision"] = encoded(original)
        approval.update(parentDecisionSha256=digest(parts["original_decision"]),
                        parentDecisionBytes=len(parts["original_decision"]))
        if fault == "repinned-parent": proof["original_decision_sha256"] = digest(parts["original_decision"])
    elif fault == "wrong-auth": approval["existingOperationAuthorizationReceipt"] = "unrelated"
    parts["approval"] = encoded(approval)
    assert not backed_up_sector_qualification(before, after, proof, "job-a")["qualified"], fault


def test_loader_rejects_refreshed_parent_part_against_independent_file_and_pin(tmp_path):
    before, after, proof = application_fixture()
    original = tmp_path / "independent-original.json"
    original.write_bytes(proof["parts"]["original_decision"])
    expected = digest(original.read_bytes())

    def save():
        refs = {}
        for role, content in proof["parts"].items():
            path = tmp_path / (role + ".json")
            path.write_bytes(content)
            refs[role] = {"path": path.name, "bytes": len(content), "sha256": digest(content)}
        manifest = tmp_path / "proof.json"
        manifest.write_bytes(encoded({"schema": "coinline.backed-up-sector-proof.v2", "parts": refs}))
        return manifest

    manifest = save()
    loaded = load_recovery_proof(manifest, tmp_path / "approval.json", original, expected)
    assert backed_up_sector_qualification(before, after, loaded, "job-a")["qualified"]
    forged = json.loads(proof["parts"]["original_decision"])
    forged["job"] = "forged"
    proof["parts"]["original_decision"] = encoded(forged)
    save()
    with pytest.raises(ValueError, match="independently supplied"):
        load_recovery_proof(manifest, tmp_path / "approval.json", original, expected)
    with pytest.raises(ValueError, match="independent SHA-256 pin"):
        load_recovery_proof(manifest, tmp_path / "approval.json", original, "0" * 64)


def test_original_decision_cannot_masquerade_as_derived_even_with_refreshed_pin():
    before, after, proof = recovery_fixture()
    forged = json.loads(proof["parts"]["approval"])
    forged["parentDecisionSha256"] = "0" * 64
    raw = encoded(forged)
    proof["parts"].update(approval=raw, original_decision=raw)
    proof["original_decision_sha256"] = digest(raw)
    assert not backed_up_sector_qualification(before, after, proof, "job-a")["qualified"]


def test_legacy_original_proof_requires_independent_pin_and_exact_decision(tmp_path):
    before, after, proof = recovery_fixture()
    refs = {}
    for role, raw in proof["parts"].items():
        if role == "original_decision":
            continue
        path = tmp_path / role
        path.write_bytes(raw)
        refs[role] = {"path": role, "bytes": len(raw), "sha256": digest(raw)}
    manifest = tmp_path / "legacy.json"
    manifest.write_bytes(encoded({"schema": "coinline.backed-up-sector-proof.v1", "parts": refs}))
    approval = tmp_path / "approval"
    loaded = load_recovery_proof(manifest, approval, approval, proof["original_decision_sha256"])
    assert backed_up_sector_qualification(before, after, loaded, "job-a")["qualified"]
