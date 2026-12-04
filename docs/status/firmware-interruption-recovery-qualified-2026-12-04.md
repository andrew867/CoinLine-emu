# Firmware interruption recovery, 4 December 2026

The corrected owned-lab Linux trial passes Gate 8 for the registered source
and target pair. One ordinary MT94 was acknowledged, the first code session
was interrupted after packet 2 was written and packet 1 acknowledged, and
the application automatically retried with reason 2 under the same job.
The retained process used the exact interrupted state. It received no second
MT94, new job or rearm, and did not restore the state from before interruption.

The original unchanged-active-flash criterion remains failed. The guest
erases the first 64 KiB before receiving a complete application record. The
explicitly accepted criterion instead requires the exact sector backup,
identical CRC-valid pending recovery state, unchanged remaining storage and
actual same-job recovery. All 11 intermediate checks pass. The interrupted
byte proof separately verifies independently hash-matched socket and UART
bytes, complete-frame CRC and sequence, and the exact incomplete UART prefix.
Derived socket bytes and recovered log bytes retain those evidence roles.

The retained transfer delivered all 135 approved application records in 542
XMODEM packets. Recorded socket and guest UART receipt both contain 557,724
bytes with SHA-256
`ef010f7a37731c415b7f6529c8d1bbdbd7e836ecfb0dc36a43c82e748487d7c0`.
Complete equality remains mandatory. The existing byte log required an
explicit, independently hash-matched alignment recovery; it is not described
as a separate raw socket capture.

The guest NOR trace contains 717,314 program begins and completions and ten
erase begins and completions. Address, value, pairing and full replay checks
pass. All 135 selected blocks match the target, and all 32 retained blocks
match the source. The final active image is
`0ce358a8b5781ab20471170ba9f814aa3e62e1ef7c3ab6dd465f782cf0269fa1`;
the seed-bound saved container is
`cb9e245820f49e82a52a43988350538f53c7289a15d56b5071291bd722d41795`.

Ordinary NCC then supplied genuine target version evidence and automatically
activated the assigned full configuration. All 36 records were acknowledged
with MT14 and persisted with matching bodies, types, initialized flags and
CRCs, including restored default record 35. Normal receiver off/on entered
the customer prompt and returned to idle. A separate normal warm process
preserved the exact image and all 36 records and passed the same service
cycle. The warm process made no NCC contact; its version continuity follows
the exact retained image and prior matched target report. No target identifier
banner is claimed from the VFD.

The [identity evidence correction](firmware-version-evidence-role-2026-12-04.md)
preserves legacy display validation and provides strict NCC/host/warm-image
validation. Independent review then found that the intermediate approval
check accepted unrelated truthy criterion values. The
[criterion-binding correction](firmware-criterion-binding-review-correction-2026-12-04.md)
preserves the original decision, requires a distinct derived application and
an independently pinned original decision, and refuses the earlier
mislabelled application. All 149 focused tests pass without failures or skips. The final
actual CLI returned 0 with both overall and interruption-recovery
qualification true.

| Evidence | SHA-256 |
| --- | --- |
| First interrupted native evidence | `aa4943d348b9527d9a08b27d3d4f1a8e727c4dada55a6860dcc91b4db77f6f6b` |
| Complete retained transfer | `e939a580a6baea633c67568d8382283010f7d06b521f08495633bedf56b04143` |
| Normal target and configuration | `20121ed7bb23a9256b758f23dbbd85482cac2fef2c0a439f75b0776ccf6e4c06` |
| Separate warm persistence and service | `d3e4b991591d5f5e66377cf31351625ba8abca03b86d8d8b3d328b48315de5be` |
| Review-corrected criterion binding | `6f07baca55a79f74f54a02924788bbd0f92157abebcd55e5f12f04f2aa0f491f` |
| Actual final verifier report | `fe317e127be91bd4bfe12864c531a020fb9ba489139dd5396719abd30b396ed0` |
| Exact Linux source/package pairing | `dec796516924791ef4c1059f5fe9b0a21e32b671f913226b67cec46357fe79bd` |
| Full qualification aggregate | `e50bb31d91b7cd0cb0d63e7d04a6643cb3e38d5aa48654a1a1c37d044ef1c7d3` |

The runtime was built from source
`ca2b4e26af681cd91f45f3c6be37a6864ebddbba`. Its executable, media worker
and controller match the checked Linux package, SHA-256
`6b238cc82c2367028b4826cedc65844be3b938ad75e6a15f2cde27613b87acee`.
All 65 package-manifest entries match; the manifest is the 66th file. The
original harness belongs to the exact 856-file source archive and actual
runtime inputs, rather than the package. Later evidence helper commits
`c4ff6daf04a8cc20d0c94bb5f7d2411058889a35` and
`d3cb5d8e73ed2695cb7a28dcaf65178223bb26a3` change no native runtime path.

Earlier diagnostic-budget failures, their exhausted job, partial saved states
and the legacy display refusal remain preserved. This qualification applies
to the executed Linux pair and accepted recovery criterion. Native Windows
GUI, macOS execution, physical equipment and combined product alpha
qualification retain their separate requirements. No merge or release is
implied. The small [generated summary](../../build/generated/firmware-recovery-qualification-2026-12-04.json)
contains the acceptance results and immutable evidence digests.
The original final report and aggregate remain preserved as earlier records;
the table above identifies their additive review-corrected successors.
The independent code reviewer closed B1 and returned whole-PR scoped code GO
with no blockers at `78e145f5`. The coordinator separately checked the actual
private evidence. Nonblocking hardening notes remain in the correction record;
operator review and the draft merge/release boundary remain separate.
