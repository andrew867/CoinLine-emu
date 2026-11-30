# SPDX-License-Identifier: GPL-2.0-or-later
"""Resolve a versioned external fixture manifest without interpreting card data."""

import hashlib
import json
from pathlib import Path
import re


SCHEMA = "coinline.external-card-profile.v1"


def load_card_profile(path, program_sha256):
    """Return explicit device fixture inputs bound to the selected mapped image."""
    path = Path(path).resolve()
    try:
        manifest_bytes = path.read_bytes()
        profile = json.loads(manifest_bytes)
    except (OSError, ValueError) as error:
        raise ValueError("Cannot read external card profile JSON.") from error
    if (not isinstance(profile, dict)
            or set(profile) != {"schema", "profile_id", "program_sha256", "readers"}
            or profile.get("schema") != SCHEMA):
        raise ValueError("Unsupported external card profile schema or fields.")
    if (not isinstance(profile["profile_id"], str)
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}", profile["profile_id"])):
        raise ValueError("Invalid external card profile identifier.")
    if (not isinstance(profile["program_sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", profile["program_sha256"])
            or profile["program_sha256"] != program_sha256):
        raise ValueError("External card profile does not match the selected program.")
    readers = profile["readers"]
    if not isinstance(readers, dict) or not readers or set(readers) - {"magnetic", "contact"}:
        raise ValueError("External card profile requires explicit supported readers.")
    environment = {}
    identities = {}
    for reader, cards in readers.items():
        if not isinstance(cards, list) or not 1 <= len(cards) <= 8:
            raise ValueError("External card profile requires one to eight fixtures per reader.")
        variable = "COINLINE_MAG_CARD" if reader == "magnetic" else "COINLINE_SMART_CARD"
        seen = set()
        identities[reader] = []
        for slot, card in enumerate(cards, 1):
            if (not isinstance(card, dict) or set(card) != {"fixture", "sha256"}
                    or not isinstance(card["fixture"], str)
                    or not isinstance(card["sha256"], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", card["sha256"])):
                raise ValueError("Invalid external card fixture descriptor.")
            relative = Path(card["fixture"])
            fixture = (path.parent / relative).resolve()
            if ("\\" in card["fixture"] or ":" in card["fixture"] or relative.is_absolute()
                    or not relative.parts or ".." in relative.parts
                    or not fixture.is_relative_to(path.parent) or fixture in seen):
                raise ValueError("External card fixtures must be distinct files inside the profile directory.")
            try:
                raw = fixture.read_bytes()
            except OSError as error:
                raise ValueError("External card fixture is missing or unreadable.") from error
            if hashlib.sha256(raw).hexdigest() != card["sha256"]:
                raise ValueError("External card fixture SHA-256 does not match its manifest.")
            try:
                contents = json.loads(raw)
            except ValueError as error:
                raise ValueError("External card fixture is not JSON.") from error
            expected = "magstripe" if reader == "magnetic" else "smartcard"
            if not isinstance(contents, dict) or contents.get("type") != expected:
                raise ValueError("External card fixture does not match its declared reader.")
            seen.add(fixture)
            environment[variable + (f"_{slot}" if slot > 1 else "")] = str(fixture)
            identities[reader].append(card["sha256"])
    return environment, {"schema": SCHEMA, "profile_id": profile["profile_id"],
                         "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                         "fixtures": identities}
