# Native payment configuration download, 30 November 2026

The emulator owner qualified the selected MT26 and MT92 update through an
ordinary maintenance NCC session. The host observed MT44 reason 0x81,
application acknowledgements MT14[26,92], completion of the original selected
batch, terminal clear and peer EOF. No full configuration fallback, additional
selected record, card swipe or voice call occurred.

The terminal displayed Completed: 02 and returned to Please lift receiver
after normal cabinet closure. The saved configuration audit checked all 36
record bodies and CRCs. Only MT26 and MT92 changed; the remaining 34 matched
their references. Active program and EEPROM identities were unchanged.

| Record | Installed SHA-256 |
| --- | --- |
| MT26 | `0e0e5d42c711cc749868687b2a1317bf3d19f3615114598e5d5bbb2d17e223e8` |
| MT92 | `efa8c7a4aa7b87e6495f3e37fb5aace5eceeb842c18f88f516743b59ea89eaa1` |

Runtime source was `f8ab714a`, with the versioned external fixture profile
loaded by the native acceptance launcher. Backend source was `14a2cef2`.
The Linux headless run reported 100.00 percent over 203 emulated seconds and
exited zero. The initial attempt reached the Start prompt but received no
Start input before its bound; it remains an incomplete attempt with no
delivery claim. A later attempt completed the actual workflow.

Private reviewed summary:
`build-auth-runs/coinline-emu-payment-ncc-1840/native-payment-config-summary.json`,
SHA-256 `19de3713da8e58414799d6a64a100aa534f6735373f85efb1e0798fd1720ac31`.
Its saved-record audit is SHA-256
`cde038c9e17ba6c89697f6121e7366546a8b3acb3760e8c5fe9b25141c420177`;
independent host receipt is SHA-256
`c6b2ae7e0467fc4c2de7579848939d631b96150fbe22706a187bd5ffc3096fbe`.
Raw screens, records and run logs remain outside git.

This closes the selected configuration installation gate. Capture remained
off throughout the run. A separate checked payment capability receipt,
actual same-run native clock and CDR start, positive native MT53, genuine
retry and exactly one bank capture remain required. This result does not
qualify charged settlement, cold INSTALL, normal package GUI/audio or release.
