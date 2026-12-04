#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Correlate audited interruption sessions with unchanged flash and raw summaries."""

import binascii
import hashlib
import re

from firmware_intermediate_evidence import backed_up_sector_qualification


def integer(value, expected=None, minimum=None):
    return (type(value) is int and (expected is None or value == expected)
            and (minimum is None or value >= minimum))


def blocks(value, expected):
    return (isinstance(value, list) and all(type(n) is int and 0 <= n < 256 for n in value)
            and len(value) == len(set(value)) and sorted(value) == expected)


def interrupted_byte_qualification(row, proof):
    """Verify a partial UART stream against independently hashed socket bytes.

    Derived socket bytes remain labelled as derived and must match the actual
    socket digest. This does not turn an incomplete second packet into receipt
    or acknowledgement of that packet.
    """
    row = row if isinstance(row, dict) else {}
    proof = proof if isinstance(proof, dict) else {}
    socket = proof.get("socket_rx")
    uart = proof.get("uart_rx")
    byte_inputs = type(socket) is bytes and type(uart) is bytes
    socket_origin = proof.get("socket_origin")
    uart_origin = proof.get("uart_origin")
    derivation = proof.get("socket_derivation_sha256")
    checks = {
        "byte_inputs_present": byte_inputs,
        "explicit_byte_roles": (socket_origin in ("captured", "derived")
                                and uart_origin in ("captured", "recovered-log")),
        "derivation_role_consistent": (
            bool(isinstance(derivation, str) and re.fullmatch(r"[0-9a-f]{64}", derivation))
            if socket_origin == "derived" else socket_origin == "captured" and derivation is None),
        "socket_count_and_sha_match": False,
        "uart_count_and_sha_match": False,
        "uart_exact_partial_prefix": False,
        "two_socket_packets_crc_and_sequence_valid": False,
        "first_packet_complete_at_uart": False,
        "second_packet_incomplete_at_uart": False,
    }
    prefix_bytes = tail_bytes = None
    if byte_inputs:
        checks["socket_count_and_sha_match"] = (
            integer(row.get("rx_bytes"), minimum=1) and len(socket) == row["rx_bytes"]
            and hashlib.sha256(socket).hexdigest() == row.get("rx_sha256"))
        checks["uart_count_and_sha_match"] = (
            integer(row.get("uart_rx_bytes"), minimum=1) and len(uart) == row["uart_rx_bytes"]
            and hashlib.sha256(uart).hexdigest() == row.get("uart_rx_sha256"))
        checks["uart_exact_partial_prefix"] = 0 < len(uart) < len(socket) and socket.startswith(uart)
        # Only the pre-data CRC prompts and request acknowledgements may precede
        # the two 1 KiB packets at this specifically audited packet-2 cutpoint.
        prefix_bytes = 0
        while prefix_bytes < len(socket) and socket[prefix_bytes] in (0x43, 0x06, 0x15):
            prefix_bytes += 1
        packet_bytes = 3 + 1024 + 2
        valid = len(socket) == prefix_bytes + 2 * packet_bytes
        if valid:
            for index in range(2):
                at = prefix_bytes + index * packet_bytes
                frame = socket[at:at + packet_bytes]
                valid = valid and (frame[:3] == bytes((0x02, index + 1, (index + 1) ^ 0xff))
                                  and binascii.crc_hqx(frame[3:-2], 0) == int.from_bytes(frame[-2:], "big"))
        checks["two_socket_packets_crc_and_sequence_valid"] = valid
        tail_bytes = len(uart) - prefix_bytes - packet_bytes
        checks["first_packet_complete_at_uart"] = valid and tail_bytes >= 0
        checks["second_packet_incomplete_at_uart"] = valid and 0 <= tail_bytes < packet_bytes
    return {"checks": checks, "qualified": all(checks.values()),
            "socket_origin": socket_origin, "uart_origin": uart_origin,
            "socket_derivation_sha256": derivation,
            "control_prefix_bytes": prefix_bytes, "incomplete_second_packet_bytes": tail_bytes,
            "second_packet_complete": False,
            "scope": "Interrupted prefix only; host write-2/ACK1 and every retained/final gate remain mandatory"}


def wire_matches(evidence, records, *, interrupted, byte_proof=None):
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
    common = (integer(row["connection"], minimum=1) and row["truncated"] is False
            and row["open_cause"] == "tcp_connected"
            and row["close_cause"] in (("peer_closed",) if interrupted else ("peer_closed", "relay_release"))
            and integer(row["tx_bytes"], minimum=1) and integer(row["rx_bytes"], minimum=1)
            and integer(row["uart_rx_bytes"], minimum=1)
            and all(isinstance(row[key], str) and re.fullmatch(r"[0-9a-f]{64}", row[key])
                    for key in ("tx_sha256", "rx_sha256", "uart_rx_sha256")))
    if not common:
        return False
    if byte_proof is not None:
        return interrupted and interrupted_byte_qualification(row, byte_proof)["qualified"]
    return row["uart_rx_bytes"] == row["rx_bytes"] and row["uart_rx_sha256"] == row["rx_sha256"]


def interruption_qualification(*, evidence, before, interrupted, expected_job_id,
                               expected_firmware_id, target_sha256, requested_blocks,
                               first_records, retained_records, first_byte_proof=None,
                               intermediate_recovery_proof=None):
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
        "first_wire_correlated": wire_matches(first.get("wire"), first_records, interrupted=True,
                                              byte_proof=first_byte_proof),
        "retained_reason2": integer(retained.get("requestReason"), expected=2),
        "retained_plan": blocks(retained.get("requestedBlocks"), selected),
        "retained_complete": (retained.get("success") is True
                              and blocks(retained.get("deliveredBlocks"), selected)
                              and integer(retained.get("xmodemPackets"), minimum=1)),
        "retained_wire_correlated": wire_matches(retained.get("wire"), retained_records, interrupted=False),
    }
    intermediate_state = None
    if intermediate_recovery_proof is not None:
        intermediate_state = backed_up_sector_qualification(
            before, interrupted, intermediate_recovery_proof, expected_job_id)
        del checks["intermediate_active_unchanged"]
        checks["approved_intermediate_recovery_state"] = intermediate_state["qualified"]
    return {"source": evidence.get("source"), "job_id": evidence.get("jobId"),
            "first_session_id": first.get("sessionId"), "retained_session_id": retained.get("sessionId"),
            "before_sha256": source_hash, "interrupted_sha256": hashlib.sha256(interrupted).hexdigest(),
            "intermediate_active_unchanged": before == interrupted,
            "intermediate_criterion": "backed-up-erased-sector" if intermediate_state is not None else "unchanged",
            "intermediate_recovery_state": intermediate_state,
            "first_interrupted_byte_proof": (interrupted_byte_qualification(first.get("wire", {}), first_byte_proof)
                                             if first_byte_proof is not None else None),
            "checks": checks, "qualified": all(checks.values()),
            "scope": "Audited session correlation and intermediate flash; final transfer, NOR and separate restart/service remain mandatory"}
