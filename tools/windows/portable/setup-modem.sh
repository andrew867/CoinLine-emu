#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu
cd -- "$(dirname -- "$0")"
if [ ! -x .venv/bin/python ]; then
    "${COINLINE_PYTHON:-python3}" -m venv .venv
fi
.venv/bin/python -m pip install --disable-pip-version-check --require-hashes -r requirements-modem.txt
.venv/bin/python -c 'import serial, serial.tools.list_ports; print("CoinLine serial runtime is ready.")'
