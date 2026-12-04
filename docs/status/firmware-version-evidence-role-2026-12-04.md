# Firmware identity evidence, 4 December 2026

The final recovery verifier now accepts the documented NCC identity path.
The executed target reported its identifier and software version in a native
MT60 record. Its service display showed the normal consumer prompts rather
than that identifier. The legacy display-only helper refused this evidence;
the original refusal remains preserved.

The new explicit `--target-version-proof` mode requires all four hash-bound
parts: native TX bytes, the independent wire summary, the host witness and
the target saved flash. It checks complete frame boundaries and CRCs, fixed
status/version upload nesting, exact version labels, the host frame digest,
observation/session/terminal linkage, registered target activation and exact
target/final/warm active-image equality. Recovered log bytes retain their
origin label. A bare success flag or matching version string cannot qualify
this mode. Legacy VFD mode remains available and cannot be combined with the
new mode. Transfer, NOR, intermediate-state, full UART and service checks are
unchanged.

The MSYS2 focused command ran the version, upgrade, interruption and
intermediate evidence suites, with 123 passes, no failures and no skips.
The controls include altered bytes, count/hash mismatch, invalid CRC,
rehashed wrong parent or nested layout, wrong host session, terminal,
observation, target assignment and changed warm image. Existing legacy
CLI and complete-transfer refusal controls also passed.

The actual final CLI returned 0 with `qualified=true` and
`interruption_recovery_qualified=true`. Its report SHA-256 is
`93e2ca650e766a6b18582f37624214ca5da52084a29018b411bb5222815d8a9d`;
the command/input execution receipt is
`1c962ffa773bfa8aee78ff7753ad0a321f82b91ff3192882eea0830884da002f`.
This is evidence-helper qualification, with no native program or saved-state
change. The full recovery milestone separately binds all executed phases
and the exact Linux package.

The later [criterion-binding review correction](firmware-criterion-binding-review-correction-2026-12-04.md)
supersedes the approval-binding result of that initial final CLI. It adds the
distinct derived schema and independently pinned original decision, with
149 passing focused tests and a new actual saved-evidence CLI result. The
native version parser and the executed runtime remain unchanged.
