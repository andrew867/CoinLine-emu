# Graphical scheduling setup and clock-reply gap

The executed Linux graphical workflow installed a separately versioned MT35
schedule through the normal maintenance menu and selected-data NCC path. The
original retained state and its payment ledger were preserved. A new isolated
backend contained the complete 36-record configuration, with only MT35 changed
through the product editor. No card, coin, voice-dial or firmware-job action
occurred.

The actual startup connection sent MT6 and received MT15. It did not deliver
the queued record or a clock reply. A normal native snapshot showed receiver
idle; an immutable battery copy still matched all 36 original records, with
the old clock and time-valid/init flags clear. The selected batch was checked
as pending before maintenance entry and again before Start.

Personally reviewed native screenshots established the maintenance menu,
Force download item and Start prompt before their ordinary keypad actions.
The subsequent connection sent MT36, received and acknowledged MT20, and
completed that dialogue with MT13. Its later MT44 exchange received another
fresh MT20 before the selected MT35 transfer. Native MT14 acknowledged type35,
and the original selected batch and schedule completed. The display showed
Completed02. Closing the cabinet returned receiver idle; lifting the receiver
showed the coin/card/dial customer prompt, and replacing it returned idle.

The final saved state matches the complete published candidate: only MT35
differs from the original configuration, at byte positions 4, 5, 6, 7 and 9.
All 36 operational bodies, types, initialization flags and CRCs pass. The
program and flash seed remain unchanged. The saved clock is 2 December 2026,
21:04:50 UTC, with valid/init flags set. MAME reported 99.92 percent speed over
867 emulated seconds. Normal native and wrapper exit status was 0, no OOM or
forced stop occurred, and all 33 frozen input files remained unchanged. The
finite trace-only budget passed with 12,848,166 diagnostic bytes; state writers
were not limited.

This run exposed an additional clock-reply failure. After the successful
download, the terminal acknowledged MT13 sequence2 and sent a new MT8
sequence0 on the same connection. The host acknowledged that request and sent
a new MT13 sequence3 without a fresh MT20. Complete native frame decoding and
independent transport/UART counts and hashes establish the wire sequence.
Host timestamps independently confirm that the previous end was acknowledged
before the new request. A later separate MT8 connection did receive fresh
MT20 and MT13, so the failure is specifically retained as the completed-download
continuation case. The backend owner is qualifying a correction; no separate
graphical clock acceptance is claimed on the current backend.

The 11-line runner emits page JSON at shutdown rather than the two-line live
text file. Two refused text observations were preserved. Normal native PNG
snapshots supplied actual visual evidence, with reviewed image hashes,
command-hash checks, protocol readiness, released-modem checks and selected-batch
checks guarding the physical actions. The runtime, native protocol and original
time bounds were unchanged. A command-hash refusal and a receiver-lift refusal
during an active NCC contact were also preserved; neither sent a physical input.

Private evidence locators, relative to the qualification worktree:

- `build-clock-remote-20261202/graphical-setup-primary-v1.json`, SHA-256
  `fbefa71f28c3f0735524338b6b39db68f75911b6ebf8a3f19e838e7641d625f3`.
- `build-clock-remote-20261202/graphical-setup-final-audit-v1.json`, SHA-256
  `02bf32a270991cbc3197b97d23880a96a0e4053ecacde8102e8b5b362d4f20cc`.
- `build-clock-remote-20261202/graphical-setup-host-wire-join-v1.json`, SHA-256
  `dc7387ae0b292eaf70309839da8abce6a1ffb5c79af49f66590df8b5f143889b`.
- `build-clock-inputs/graphical-after-mt35-setup-v1/manifest.json`, SHA-256
  `dd21d23de28d38f1b7d474564531cf7b5c79da378f991642043686444b2d6967`.

Use the actual new saved state for the next graphical operation without
repeating MT35 or restoring the original state. The next native phase requires
a checked clock-reply successor and a fresh resource reservation. It must
separately demonstrate an outdated retained clock corrected through ordinary
contact without a configuration download or emulator clock/state intervention.
The declared firmware interruption/recovery gate and final release pairing
remain open.
