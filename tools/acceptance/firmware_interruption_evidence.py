#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Correlate audited interruption sessions with unchanged flash and raw summaries."""

import hashlib
import re


def integer(value, expected=None, minimum=None):
    return (type(value) is int and (expected is None or value == expected)
            and (minimum is None or value >= minimum))


def blocks(value, expected):
    return (isinstance(value, list) and all(type(n) is int and 0 <= n < 256 for n in value)
            and len(value) == len(set(value)) and sorted(value) == expected)


def wire_matches(evidence, records, *, interrupted):
    summaries = [r for r in records if isinstance(r, dict) and r.get("event") == "wire_summary"
                 and r.get("route") == "code_server"]
    if len(summaries) != 1 or not isinstance(evidence, dict):
        return False
    row = summaries[0]
    keys = ("connection", "open_cause", "close_cause", "tx_bytes", "rx_bytes",
            "tx_sha256", "rx_sha256", "uart_rx_bytes", "uart_rx_sha256", "truncated")
    if any(key not in row or key not in evidence or type(row[key]) is not type(evidence[key])
           or row[key] != evidence[key] for key in keys):
        return False
    return (integer(row["connection"], minimum=1) and row["truncated"] is False
            and row["open_cause"] == "tcp_connected"
            and row["close_cause"] in (("peer_closed",) if interrupted else ("peer_closed", "relay_release"))
            and integer(row["tx_bytes"], minimum=1) and integer(row["rx_bytes"], minimum=1)
            and type(row["uart_rx_bytes"]) is int and row["uart_rx_bytes"] == row["rx_bytes"]
            and all(isinstance(row[key], str) and re.fullmatch(r"[0-9a-f]{64}", row[key])
                    for key in ("tx_sha256", "rx_sha256", "uart_rx_sha256"))
            and row["uart_rx_sha256"] == row["rx_sha256"])


def interruption_qualification(*, evidence, before, interrupted, expected_job_id,
                               expected_firmware_id, target_sha256, requested_blocks,
                               first_records, retained_records):
    evidence = evidence if isinstance(evidence, dict) else {}
    first = evidence.get("first")
    retained = evidence.get("retained")
    first = first if isinstance(first, dict) else {}
    retained = retained if isinstance(retained, dict) else {}
    selected = sorted(set(requested_blocks))
    source_hash = hashlib.sha256(before).hexdigest()
    delivered_first = first.get("deliveredBlocks")
    checks = {
        "audited_product_source": evidence.get("source") == "coinline-production",
        "supported_schema": evidence.get("schema") == "coinline.firmware-interruption-evidence.v1",
        "exact_job": (isinstance(expected_job_id, str) and bool(expected_job_id)
                      and evidence.get("jobId") == first.get("jobId") == retained.get("jobId") == expected_job_id),
        "exact_registered_target": (bool(expected_firmware_id)
                                    and evidence.get("firmwareId") == expected_firmware_id
                                    and evidence.get("artifactSha256") == target_sha256),
        "exact_source": evidence.get("sourceSha256") == source_hash,
        "approved_plan": bool(selected) and blocks(evidence.get("requestedBlocks"), selected),
        "one_acknowledged_mt94": evidence.get("initialMt94Acknowledged") is True,
        "no_replacement_mt94": integer(evidence.get("replacementMt94Count"), expected=0),
        "exactly_two_sessions": integer(evidence.get("sessionCount"), expected=2),
        "distinct_audited_sessions": (isinstance(first.get("sessionId"), str) and bool(first["sessionId"])
                                      and isinstance(retained.get("sessionId"), str) and bool(retained["sessionId"])
                                      and first["sessionId"] != retained["sessionId"]),
        "first_reason1": integer(first.get("requestReason"), expected=1),
        "configured_packet2": integer(evidence.get("configuredInterruptAfterPackets"), expected=2),
        "observed_packet2_before_ack": (integer(first.get("observedInterruptAfterPackets"), expected=2)
                                        and integer(first.get("xmodemPackets"), expected=2)
                                        and integer(first.get("acknowledgedPackets"), expected=1)
                                        and first.get("success") is False),
        "first_plan": blocks(first.get("requestedBlocks"), selected),
        "no_unapproved_first_blocks": (isinstance(delivered_first, list)
                                        and all(type(n) is int and n in selected for n in delivered_first)
                                        and len(delivered_first) == len(set(delivered_first))),
        "intermediate_active_unchanged": before == interrupted,
        "first_wire_correlated": wire_matches(first.get("wire"), first_records, interrupted=True),
        "retained_reason2": integer(retained.get("requestReason"), expected=2),
        "retained_plan": blocks(retained.get("requestedBlocks"), selected),
        "retained_complete": (retained.get("success") is True
                              and blocks(retained.get("deliveredBlocks"), selected)
                              and integer(retained.get("xmodemPackets"), minimum=1)),
        "retained_wire_correlated": wire_matches(retained.get("wire"), retained_records, interrupted=False),
    }
    return {"source": evidence.get("source"), "job_id": evidence.get("jobId"),
            "first_session_id": first.get("sessionId"), "retained_session_id": retained.get("sessionId"),
            "before_sha256": source_hash, "interrupted_sha256": hashlib.sha256(interrupted).hexdigest(),
            "intermediate_active_unchanged": checks["intermediate_active_unchanged"],
            "checks": checks, "qualified": all(checks.values()),
            "scope": "Audited session correlation and intermediate flash; final transfer, NOR and separate restart/service remain mandatory"}
