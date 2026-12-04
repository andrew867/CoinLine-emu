# Corrected trial source prerequisite

The separate corrected trial has completed its ordinary clock and source
version prerequisite. Its original complete source baseline was imported
into an independent fixture, with code delivery disabled and no timed job.
The exhausted prior trial and its actual partial state remain preserved.

The native container ran from 12:02:47.670011946 to 12:09:54.374311708 UTC
on 4 December 2026, exiting 0 without OOM. Controller cleanup and artifact
copy succeeded within the original 900-second bound. All 18 starting input
hashes remained unchanged; all 142 collected artifacts passed byte checks.

Actual startup traffic was MT36 followed by MT8, then a separate MT8. Three
fresh MT20 replies and their link acknowledgements are joined to host frame
chronology. The actual saved clock advanced from the outdated baseline to
12:09:53 UTC, with time validity, initialization and absolute scanning enabled.
Startup contained no MT60, so the single permitted cover open/close cycle
was used. Two actual 28-byte version trailers match fresh closed host
observations. All 36 native source records and 72 stored host records match;
the complete source active image and seed remain unchanged.

The capture selector changed only the optional continuous VFD snapshot sink
to `/dev/null`. The original emulator and harness byte identities, native
arguments and state inputs were preserved. Actual final CPU registers,
final display, boot trace, raw modem bytes, complete socket/UART wire evidence
and NOR summary were collected. The NOR summary has zero program and erase
events. Diagnostic output was 6,584,425 bytes, within the source phase's
32 MiB aggregate allowance. This small source exchange does not establish
that a future full firmware transfer fits its separate budget.

Private reports under `build-dla-trial2-20261204/` bind the executed result:

| Report | SHA-256 |
| --- | --- |
| `source-native-primary-v1.json` | `cf8f9b5efdfa59f79cb8cde7c19b5072d8231032171a9793ebfc4602e3320bf6` |
| `final-wire-v1.json` | `63df528a2f4f652e5ad14dc1db6a81924e2352d3474544063a52cc4816d36582` |
| `host-wire-join-v1.json` | `1f176678c91b17f26d222ab18fd0466eca98ccfc247fcf641464738b4f78f5af` |

The actual advanced state manifest is
`build-dla-inputs/gate8-trial2-source-after-clock-v1/manifest.json`, SHA-256
`fa2d8e7be2a9a54ee21b9c2b33127544f4ba4ef5502da49b961749ae7fa46ef7`.
It was the new trial's input to the
[verified first interruption](firmware-corrected-first-interruption-2026-12-04.md).
The actual accepted interrupted state is now the retained input. Same-job
reason-2 transfer, all 135 blocks, full NOR/final image, retained blocks, target
configuration/default schedule, normal and separate warm service, and final
Linux source/package pairing remain required. Gate 8 remains open.
