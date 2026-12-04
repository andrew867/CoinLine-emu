# Standard two-line retained-clock recovery

The executed Linux native workflow restarted the standard two-line target
from its unchanged retained state with an outdated clock. An early immutable
battery snapshot showed 1 December 2026, 01:13:37 UTC, with time validity,
initialization and absolute-timer scanning disabled. The original program,
flash seed and all 36 initialized configuration bodies were preserved.

The first ordinary connection sent literal MT9. It received a fresh MT20,
acknowledged that packet, then received MT13. The target subsequently sent MT8
on the same connection and received another fresh MT20 before MT13. A separate
connection later sent only MT8 and completed the same clock, acknowledgement
and end exchange. Strict complete-frame decoding matched the independent
transport and UART byte counts and hashes. Host timestamps independently put
each native time acknowledgement before the following MT13. Redacted host
database payloads were not used as wire-integrity evidence.

The actual stored clock after the first connection was 2 December 2026,
20:06:29 UTC. Time validity, initialization and absolute-timer scanning were
enabled. Before the separate MT8 contact, the checksum-valid absolute timer
belonged to task 7 with signal 0x20 and an expiry of 20:07:49 UTC. The later
snapshot showed its next expiry at 20:12:49 UTC. No receiver input preceded
these contacts, and no configuration download or clock, timer, state or
request injection occurred. The final saved clock was 20:10:37 UTC with all
36 body, type, initialization and CRC comparisons passing. The active program
and its flash seed remained unchanged.

Native screenshots reviewed by the emulator owner show receiver idle, a coin/dial
customer prompt after lifting the receiver, and receiver idle after replacing
it. A later passive display observation showed the card prompt. The ordinary
replacement action occurred after the inactivity display had reached
"Please hang up". Those observations are retained without changing a timer
or presenting a card.

The native container exited normally with status 0 and no OOM. Its controller
also completed normally, copied the results and verified all 27 frozen input
files unchanged. MAME reported 99.79 percent speed over 461 emulated seconds;
this is the recorded result, not a 100-percent speed claim. The finite
trace-only budget passed with 9,553,355 diagnostic bytes. State writers were
excluded from trace limits, and no files were deleted or truncated.

Private evidence locators, relative to the qualification worktree:

- `build-clock-remote-20261202/native-primary-v1.json`, SHA-256
  `a01c95cd09c3269249e56767a37efded4b08db6cb8c2c81351d304a59ca4e903`.
- `build-clock-remote-20261202/final-audit-v1.json`, SHA-256
  `e8a1683e49cacbb447590554a667125659a3b0ee6a6ef9a55eccedbb7e76cd4a`.
- `build-clock-remote-20261202/host-wire-correlation-v1.json`, SHA-256
  `de3eefcfc4e40cf7cdb8bf6bcd9c7bf48fb44f19596c0d388b278ae7fbc4f578`.
- `build-dla-inputs/source-after-oem-clock-v1/manifest.json`, SHA-256
  `11de91aaeb53616525d5ea3b8158c6777d9ce96f4e7e398923a662c91cc7a61f`.

The first stale-clock correction came from MT9. Direct stale-clock correction
by a first MT8 is not claimed. The separately observed scheduled MT8 qualifies
its own fresh-clock/no-download exchange. The later graphical result is
recorded separately in
[graphical retained-clock recovery](graphical-retained-clock-recovery-2026-12-02.md).
The declared firmware interruption/recovery gate and final release pairing
remain open. This milestone makes no Windows GUI, physical-audio or broader
firmware-matrix claim.
