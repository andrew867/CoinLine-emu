# Native call-in setup qualification

The standard two-line target completed a normal selected MT35 download from
the product host. The original selected batch completed with one MT14 for
record 35 and a normal terminal clear. The emulator owner reviewed the
maintenance, force-download, start, completed-result and final receiver-idle
screens. Only ordinary emulated inputs were used.

The saved state contains all 36 expected configuration records, initialized
with matching types, lengths, body digests and CRCs. MT35 is the only changed
operational record. The source active image and persistent seed binding are
unchanged. The target configuration retains its original default MT35.

The same run received MT20 after a native MT36 request. Immutable copies of
the normal atomic battery snapshots subsequently recorded matching calendar
and binary clocks. A unique checksum-valid call-in timer entry was due at
01:02:49 UTC; the same slot was rearmed for 01:07:49 after a separate native
MT8. No further emulated input occurred between cabinet closure and that
call-in. Strict frame decoding and independent transport/UART counts and
digests corroborate the distinct MT8 session.

The candidate read-watch captured no samples and remains unqualified. Its
header-only output is preserved. The clock and timer conclusions use the
actual atomic snapshot copies; no clock value, timer, signal or request
reason was injected. A direct timer-expiry instruction trace was not captured.

Actual measured speed was 99.00 percent over 482 emulated seconds. Normal
exit returned code 0, artifacts were copied, original inputs were unchanged,
and both support holds were explicitly released.

Primary local report is
`build-dla-runs/coinline-emu-dla-mt35-setup-v1/mt35-setup-primary-v1.json`,
SHA-256 `2d44b44979682678532003a153eac68d0443c3477614e10fd57f0e18d30fb8bf`.
The saved configuration audit is `3f8b56e7...`, strict wire report is
`5efaafc0...`, and timer-chain report is `26266689...`. Raw captures and
private inputs remain local.

This qualifies the call-in setup only. The registered MT94 job, first
packet-2 interruption, retained reason-2 recovery, completed apply and
separate warm target service remain required. A plain timed MT8 did not
request another time synchronization. Its stopped clock must not be treated
as advancing with host time; the next product schedule and native bounds
must explicitly account for the observed stopped state.
