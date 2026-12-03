# Standard source-version preflight, 3 December 2026

The executed Linux standard two-line profile supplied a fresh software-version
report to the isolated host through one ordinary cover opening and closure.
No PIN, keypad, Craft menu, card, coin, dial or configuration input was used.
The host stored two matched 28-byte version observations from the actual alarm
dialogues. This establishes the current-host version prerequisite for a later
firmware transition; the interruption and retained-retry qualification remains
open.

The native runtime source was
`ca2b4e26af681cd91f45f3c6be37a6864ebddbba`, image
`85c24060411225dd9e01768890c3c841d98ed2c7bbb573183d5b73bb56082e66`.
The checked host source was
`e5780e1d662e0539ac6c6e4dc4195adebce05dbd`. The phase retained the normal
execution throttle, 600 emulated seconds, a 900-second wall bound including
60 seconds for cleanup, and a separate 900-second bound for each accepted NCC
connection. The native container started at 02:18:32.130116071 UTC and exited
normally, code 0 with no OOM, at 02:26:12.152903144 UTC.

## Observed sequence

The initial stored clock was outdated, with time-valid, initialization and
absolute-timer flags clear. A genuine MT9 received MT20, matching link ACK and
MT13. An MT8 on the same connection received another fresh MT20 and end, and a
later independent MT8 completed another clock exchange. Actual stored clock
and flags confirmed correction. These exchanges contained no version report,
so the conditional cover action remained necessary.

The single cover opening was admitted after reviewed receiver idle, actual
protocol readiness, released modem relay and matching command/display hashes.
The display then showed `ALARM SENT` and `COVER OPEN`. One normal closure
followed, and the display returned to receiver idle. Actual native events
contain exactly one `unlock and open` and one `close and lock` input.

Four completed NCC sessions have strict frame/CRC coverage and matching
transport and UART byte counts and hashes. Their request sequences were
`9,8`, `8`, `7`, and `7`. The alarm frames contain the status and version
trailer, followed by end-of-data. Both native MT60 records are 28 bytes with
SHA-256
`1785fc8d466bff3ec1b3a3b0ac18bf135d7c1202c3717cc84dd8c34f5b079c58`.
The current host independently stored the same bytes for the matched terminal
and alarm sessions. Host frame ordinals remain distinct from wire packet IDs;
redacted outbound host rows are metadata, with native framing and UART evidence
providing the byte-level proof.

All 36 source record bodies, types, initialization flags and CRCs matched the
starting inventory. The active program and its saved seed binding remained
unchanged. The host's source and target inventories, 72 bodies in total, also
remained unchanged. No configuration acknowledgement, MT94, code transfer,
firmware job, schedule or fault arm occurred.

Reported speed was 99.77 percent over 457 emulated seconds. Final diagnostic
output was 9,134,038 bytes, within the declared trace-only limits. Saved flash,
SRAM, NVRAM and snapshots had no process-wide file-size cap. The latest
pre-exit cgroup peak sample was 259,022,848 bytes; a final process-wide peak is
not inferred from that sample.

## Evidence and continuation

The private primary report is
`build-dla-source-version-20261203/native-primary-v1.json`, SHA-256
`94143b3f39897afdf66835a75fee652b98274687557158b78f59166b5cef751e`.
It binds 38 artifacts, including the plan, current acknowledgements, native
wire, host join, input receipts, saved state and four reviewed screenshots.
The host/wire join SHA-256 is
`fbbf45ffc6dbeb538643fd6eb364d22a9404066f6e304ab7e7f7c33e469d0cd4`.

The next source operation must use the actual advanced output:
`build-dla-inputs/source-after-version-report-v1/manifest.json`, SHA-256
`ee32510a607651fbeaca8aa1e9d56be42524528165a370a231fdac660f59eb27`.
Its stopped clock is 02:26:12 UTC on 3 December, with time-valid,
initialization and absolute-timer scanning enabled. The previous clock-run
state remains preserved as its predecessor.

The initial live wire collection refused an unclosed incoming session. Complete
closed-session evidence was then collected without changing runtime behavior.
The earlier staging path refusal and local voice-path assumption are preserved;
the final preparation verified the existing remote input hashes without
re-exporting voice archives.

The run does not establish that the initial invalid-clock flags inhibited a
cover event, because no opening was attempted in that state. It does not claim
immediate alarm fault-clear or completion of the normal cover-close debounce.
The first clock correction was MT9, so direct stale-to-first-MT8 correction is
not claimed. Firmware interruption, retained reason-2 transfer, target
configuration/service, separate warm restart and final Linux package/source
pairing remain pending.
