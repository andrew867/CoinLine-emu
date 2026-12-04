# Standard postboot clock preparation, 4 December 2026

The executed Linux standard profile continued from its preserved source-version
state after maintenance. Its initial stored calendar was still on 3 December,
with time-valid and initialization flags clear. Ordinary NCC supplied current
time without changing configuration or injecting a clock, timer or request.

The first actual request was MT36. The same connection retained ordinary upload
traffic and a later MT8; a distinct connection supplied another MT8. The three
actual MT20 values were 01:00:03, 01:01:27 and 01:03:02 UTC on 4 December.
Each matching acknowledgement preceded the corresponding host end. Both
connections closed normally, with complete native transport and UART count/hash
evidence. Incoming upload payloads redacted by the host are correlated by frame
shape only; the report does not claim full backend upload-payload integrity.

The final saved clock was 01:03:59 UTC, with matching calendar/binary values and
valid time, initialization and absolute-timer scanning enabled. All 36 source
record bodies, types, initialization flags and CRCs matched the assigned set.
The active source, seed binding and NVRAM were unchanged. No configuration
download, MT94, code session, emulated input or new payment was performed.

Normal exit completed with container exit 0 and no OOM. Actual emulator speed
was 99.99 percent over 419 emulated seconds. The original 600-emulated-second
and 900-wall-second bounds were preserved, including the 60-second cleanup
reserve. The trace-only budget passed at 7,109,745 bytes. State writers were
not capped.

The first launch request was refused before Docker start because its complete
wall bound no longer fit the acknowledged window. A later ordinary exit was
refused while the modem relay was active. Both refusals are retained. The
subsequent launch used a separately acknowledged window; exit followed a fresh
released-relay and idle observation. No predicate or deadline was weakened.

The private primary report is
`build-dla-clock-refresh-20261204/native-primary-v2.json`, SHA-256
`e8b7363258380327236b7d003266680311aa55d39c127dd7c94c4c9c514685c1`.
It binds 39 artifacts. The host/wire join SHA-256 is
`32cb82a9c543aea438bd6def7012455c18f1530130cb1f8f7b0f97a1bc5a406c`.
The first join-writer refusal is also retained; its corrected report explicitly
separates redacted upload metadata from complete clock-request and ACK hashes.

The sole next source state is
`build-dla-inputs/source-after-postboot-clock-v1/manifest.json`, SHA-256
`568fb1ca938254ba18d4ac212919807a1e8d2c9185ef939c80c4b5eb4ba5af6b`.
It is an exact copy of the actual stopped output. Earlier saved states remain
preserved. Firmware interruption, retained reason-2 recovery, target application,
target configuration/service, separate warm service and final Linux pairing
remain pending. Direct stale-to-first-MT8 correction is not claimed.
