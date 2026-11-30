# Native paid-call settlement and retry qualification

The existing dial-then-card path passed one native charged-call qualification
on the registered `multipay-v1.3` graphical profile with an external versioned
magnetic fixture. The executed emulator source was `7ec593a3`. The firmware,
installed records and configured deadlines were preserved.

The terminal completed its ordinary MT36/MT20 time exchange. The received
calendar value, 20:22:06, also appeared in native memory. After a genuine new
rate response and the rendered payment prompt, the controller admitted one
card presentation two native seconds after the payment-ready state. The
30-second inactivity setting remained unchanged. Actual SIP Digest admission,
PCMU media, in-band digit 5 and caller-initiated clear were independently
captured. This also exercises the corrected selected-credential propagation
through a real native call.

The terminal generated MT53 sequence 24 with native start time 20:22:38,
duration 12 seconds and amount charged 3 minor units. The collected amount
was zero, consistent with this externally settled credit-card path. Settlement
used the actual uploaded charge, without substituting the quoted amount.

After durable host storage, the qualified failure fixture withheld the first
six response bytes and closed that upload connection. The terminal displayed
failure 24 and retained the call record. Following its displayed retry prompt
reconnected and retransmitted the identical 54-byte MT53 body. The host
returned MT5 for sequence 24, followed by the matching native link ACK and
normal clear. The terminal displayed `Completed: 00` and returned to idle.
Saved native metadata subsequently contained zero saved records, zero unsent
records and zero outstanding acknowledgements. All 36 installed bodies and
CRCs still matched.

The provider fixture separately lost the response after the bank posted the
capture. A second attempt with the same request and settlement identities
returned the matching receipt. The final ledger contained one purchase, one
capture and no pending hold, with a 0.03 debit and matching merchant credit.
There was one paid call throughout both retry tests.

The legacy mirrored receive trace exposes the preceding completed register
read. Analysis recovered its one missing trailing byte only through a unique
match among all 256 candidates against the independently recorded TCP/UART
SHA-256 and byte count. Complete frame CRCs and delimiters then validated.
No bytes were injected into the emulator or selected from an expected
application result. The failed upload contained no delivered MT5; the retry
contained MT5 sequence 24 and native ACK packet ID 3.

The native run exited normally at 20:29:39.128297 UTC and reported 99.73 percent
average speed across 562 emulated seconds. The independent SIP wire interval
and the native 12-second CDR are retained as distinct observations. An extra
app-boundary nonzero-uplink assertion failed and remains preserved; incoming
wire PCMU, the in-band digit and channel cleanup were verified separately.
Full-speech and physical audibility are not established by this bench.

The primary evidence summary has SHA-256
`c2f326f9fb3b9d043253c2faf47ce9c04a7d2fb6b91587b43ad4103d56e84b05`.
Raw captures and private fixture inputs remain local. Card-first validation,
the final instrument namespace mapping, ordinary package GUI/audio acceptance,
DLA interruption recovery and the remaining release gates stay open.
