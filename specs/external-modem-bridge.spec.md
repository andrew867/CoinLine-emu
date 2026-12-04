# Optional external modem boundary

This opt-in process boundary carries no application responses and never
inserts its control frames into NCC. Default raw TCP behavior remains the
existing path. Invalid external configuration refuses the call without a
fallback to raw TCP.

Each local loopback frame has a six-byte header: ASCII `CM`, version byte
`1`, kind byte and little-endian unsigned 16-bit payload length. Payloads
are limited to 4,096 bytes. Partial headers and payloads are buffered within
a finite bound; invalid magic, version, kind, size or event order closes the
connection. One local connection represents one dial attempt.

| Kind | Direction | Payload |
| --- | --- | --- |
| 1, dial | Emulator to adapter | ASCII `ncc:` or `code:` followed by the actual outpulsed ten-digit alias |
| 2, bytes | Both | Unmodified binary UART bytes, after carrier confirmation |
| 3, carrier | Adapter to emulator | One byte, `1` for confirmed external carrier or `0` for loss |
| 4, failure | Adapter to emulator | One byte: `1` busy, `2` no answer, `3` no carrier, `4` transport error |
| 5, answered | Adapter to emulator | Empty, actual call answer without a carrier assertion |

A loopback TCP handshake or SIP 200 response alone cannot assert carrier.
The serial adapter must establish CONNECT and the configured carrier policy.
The SIP adapter must bind actual received FSK media evidence; it reports
that FSK scope explicitly. Modem data cannot contain control-frame bytes
after this boundary has been removed. EOF, failure, timeout, carrier loss,
relay release and DTR drop have explicit cleanup paths, with no automatic
redial inside one dial attempt. A subsequent genuine dial starts a new
connection and clears all pending bytes.

Native wire summaries identify the external boundary and count only complete
data-frame payloads, excluding local control framing. Adapter reports count
actual device/media bytes separately. Neither is a substitute for matching
NCC application frames and host session evidence.

Serial and SIP adapter configuration contains explicit device or peer values,
deadlines, finite queues and report limits. Secrets use environment references.
The launcher starts only the selected adapter, waits for readiness, passes its
ephemeral loopback port to the emulator and stops it on exit. Missing optional
dependencies fail before a modem or network call is started.
