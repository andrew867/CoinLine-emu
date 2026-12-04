# SPDX-License-Identifier: GPL-2.0-or-later
"""Minimum process environment for the data adapter and modem tools."""
SAFE_KEYS = frozenset({"PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE",
                      "APPDATA", "LOCALAPPDATA", "LANG", "LC_ALL", "LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"})


def child_environment(source):
    value = {key: text for key, text in source.items() if key.upper() in SAFE_KEYS}
    value.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    return value
