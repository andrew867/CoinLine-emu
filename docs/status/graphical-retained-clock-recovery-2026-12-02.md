# Graphical retained-clock recovery

The executed Linux graphical workflow restarted the actual saved output of
the selected-MT35 setup, preserving its program, flash seed and all 36
configuration records. The early immutable battery snapshot showed
2 December 2026, 21:04:55 UTC, with time validity, initialization and absolute
timer scanning disabled. No receiver or maintenance input was sent to obtain
the first ordinary contact.

The first connection sent literal MT36 and received fresh MT20 carrying
22:13:52 UTC. The native acknowledgement preceded MT13. Ordinary status reports
followed, then a new MT8 on the same connection received another fresh MT20
carrying 22:14:18 UTC, acknowledgement and MT13. The later stored snapshot
showed 22:16:11 UTC with valid time, initialization and absolute timer scanning
enabled. The active, checksum-valid absolute call-in timer belonged to task 7,
signal 0x20, with expiry 22:17:23 UTC.

A separate connection subsequently sent only MT8. It received fresh MT20
carrying 22:17:37 UTC, acknowledged it, received MT13 and cleared normally.
The next immutable battery snapshot showed 22:17:50 UTC and the same owned
timer rearmed for 22:22:23 UTC. No emulated input preceded that closed session.
This joins the source-bound timer, actual before/after state and separate
native request; individual instruction dispatch was not separately traced.

Complete strict frame decoding matched independent transport and UART byte
counts and hashes for both connections. The independent host receipt matched
all frame lengths and controls and placed each of the three native clock
acknowledgements before its following MT13. Fourteen complete incoming frame
hashes matched. Eight incoming report fragments and all outbound host bytes
were redacted in the database and were treated as metadata-only matches;
their actual wire bytes remain covered by the independent strict trace.
Database frame ordinals were kept distinct from wire packet sequence numbers.

After the scheduled contact, native screenshots reviewed by the emulator owner showed
receiver idle, the coin/card/dial customer prompt after one ordinary lift,
and receiver idle after replacement. No card, coin, dial, Craft, configuration
download, firmware job or MT94 action occurred. No clock, timer, state, signal
or request was injected. The final saved clock was 22:19:35 UTC with all 36
body, type, CRC and initialization comparisons passing. NVRAM, active program
and flash seed remained unchanged.

The native container and wrapper exited normally with status 0 and no OOM.
All 29 frozen input files remained unchanged. MAME reported 99.62 percent speed
over 645 emulated seconds, without a 100-percent speed claim. The trace-only
budget passed with 9,570,360 diagnostic bytes. State writers were excluded,
and no files were deleted or truncated. A pre-exit cgroup sample measured
203,034,624 bytes at 22:19:21 UTC; it is not a final process-wide peak claim.

The local lift-receipt filename collided with an earlier setup receipt after
the remote action and receipt had already succeeded. The saved remote receipt
was retrieved without repeating the action. A separate helper changed only
the local receipt basename for subsequent phases. The first final-audit path
refusal and an overbroad incoming-hash assertion were also preserved, then
corrected against the actual staged layout and explicit redaction metadata.
The native runtime, captured bytes and original workflow criteria remained
unchanged.

Private evidence locators, relative to the qualification worktree:

- `build-clock-remote-20261202/graphical-clock-primary-v1.json`, SHA-256
  `75feb8a0a358ac96bc199f1d6ee490f75b874249ec85e58dae8336aa7167ea55`.
- `build-clock-remote-20261202/graphical-clock-final-audit-v1.json`, SHA-256
  `203061b64fe9dbdc3778752348b644074e2778132f1239f254b5702d83f537d8`.
- `build-clock-remote-20261202/graphical-clock-host-wire-join-v1.json`, SHA-256
  `fe31dd6bbe6dacb0ee006a86469643f66a8a533c736015b88a535a923f7b092f`.
- `build-clock-inputs/graphical-after-clock-v1/manifest.json`, SHA-256
  `3d4b5f7dd6025833e379001d3429cf07aeb5d1d6913bf9ccb45fec5d224b93f1`.

Initial correction came from MT36, so direct stale-clock correction by a
first MT8 is not claimed. The later independent scheduled MT8 qualifies its
own fresh-clock/no-download exchange. The earlier exact selected-MT35/end/new
request edge was not repeated in this no-download run; its focused backend
regression and the complete 106-case integration and 18-case protocol results
remain separate evidence. The declared firmware interruption/recovery gate
and final Linux source/package pairing remain open. This milestone makes no
Windows GUI, physical-audio, full-speech or broader firmware-matrix claim.
