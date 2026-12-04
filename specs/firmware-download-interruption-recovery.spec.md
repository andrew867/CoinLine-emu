# Specification: MTR 2.x firmware-download interruption recovery

## Status and scope

This specification defines the remaining production acceptance behavior for
the existing MTR 2.x download application on the two-line standard universal
emulator profile. It covers a production CoinLine code-server connection loss,
retained reason-2 retry, completed registered transfer, guest NOR apply, restart,
and service.

It does not define a new updater, XMODEM implementation, firmware image format,
or host simulation. The terminal firmware controls the modem, request, block
validation, flash commands, and retry behavior. CoinLine controls the existing
MT94 scheduler and production code-server sender. The emulator reproduces the
hardware and records bounded evidence.

## Definitions

| Term | Definition |
| --- | --- |
| Baseline image | Active mapped 1 MiB flash image before the job |
| Registered target | Approved 1 MiB target image bound to its identifier, digest, compatibility data, and block plan |
| Active image | Mapped guest-visible flash bytes, excluding the persistent container header |
| Persisted container | Seed-bound `program_flash` state containing the active image |
| First session | Code-server connection opened from the original MT94 schedule, expected request reason 1 |
| Retained session | Automatic later code-server connection using retained terminal state, expected request reason 2 |
| Interruption boundary | Production server close after sending the configured XMODEM packet, packet 2 for the required acceptance case |
| Gate 8 | Production packet interruption followed by retained reason-2 recovery |

## Preconditions

1. The terminal state is an isolated copy, not an operator's running terminal.
2. Baseline active flash, persisted container, battery state, version, and
   receiver service have been recorded.
3. The source and target images are registered and their SHA-256 values are
   independently recorded.
4. The approved block plan is generated from those exact source and target
   images and retains the complete active DLA range.
5. Ordinary NCC and code-server routes use distinct configured endpoints.
6. The job uses production CoinLine scheduling and hosted code-server services.
7. Bounded emulator wire and NOR traces are enabled before MT94 delivery.

## Required sequence

### 1. Schedule

- CoinLine delivers one exact MT94 over ordinary NCC.
- The terminal returns MT14 for table 94.
- No second MT94 is delivered before retained recovery completes.

### 2. First code-server session

- The terminal dials the distinct code-server alias.
- Guest-controlled modem training reaches carrier before payload bytes reach
  the guest UART.
- Production CoinLine validates the complete request against the registered
  source, target, compatibility binding, and approved block plan.
- The first request reason is 1.
- Production CoinLine closes the connection at the configured packet-2
  boundary and records the actual boundary it observed.
- The emulator lowers carrier and delivers no invented protocol bytes.

### 3. Intermediate retained state

- The first interrupted session and its bounded byte counts and SHA-256 values
  are finalized as a distinct wire session.
- If carrier loss leaves a partial guest UART stream, byte evidence must match
  both independent socket and UART counts/hashes and prove an exact prefix,
  a complete CRC-valid first packet and an explicit incomplete second packet.
  Derived socket bytes must be labelled and match the actual recorded socket
  digest. Unequal summaries alone are insufficient. Complete socket/UART
  equality remains mandatory for the successful retained transfer.
- By default, active flash remains byte-identical to the pre-job baseline.
  An explicit criterion approval may instead permit only the first erased
  64 KiB sector, with its exact original SRAM backup, identical CRC-valid
  pending recovery records, no completed replacement block or programming,
  and intact surrounding flash, all 36 records, original MT94 and retained
  blocks. The approval must bind the exact intermediate and causal evidence,
  the supported criterion identity and every remaining requirement. A derived
  evidence application uses a distinct schema and binds the immutable
  original decision bytes to an independently supplied SHA-256 pin. A truthy
  field or a rehashed substitute decision is insufficient. The original user
  decision must not be edited to add a later application's identifier.
  The literal unchanged-image result remains recorded even in this mode.
- The persisted container remains valid and seed-bound.
- Any guest writes before interruption are reported. They must not produce a
  partially accepted active target or an unexplained image change.
- Battery and retry state are preserved for the retained attempt.

### 4. Retained code-server session

- The terminal automatically redials without another MT94 assignment.
- The second connection has a distinct session identifier.
- Modem training again reaches carrier through guest-controlled states.
- The complete resumed request is captured.
- The resumed request reason is 2.
- The requested blocks match the approved retained block plan.

### 5. Transfer and apply

- Production CoinLine sends only blocks approved for the registered job.
- Every selected 4 KiB block completes through the stock DLA protocol.
- Bounded emulator evidence proves all code-server host bytes reached the guest
  UART without truncation.
- Guest-issued NOR erase and program begin and completion counts balance.
- No program error is reported.
- The resulting active image matches the independently calculated active image
  for the registered block plan.
- The persisted container contains that exact active image and retains its
  original seed binding.

### 6. Restart and service

- The stock application initiates its normal apply or restart sequence.
- Ordinary NCC observes the registered target identity and version.
- A separate warm restart preserves the exact active image and target version.
- Assigned configuration records complete without host error.
- A receiver-lift cycle reaches the customer interaction state and returns to
  idle when the receiver is replaced.

## Emulator evidence contract

Each code-server wire summary must provide:

- a stable per-connection session identifier;
- route name;
- open and close cause;
- transmitted and received byte counts;
- transmitted and received SHA-256 values;
- whether capture was truncated.

The emulator does not need to understand the DLA request to satisfy this
contract. Request reason, block selection, XMODEM packet number, and registered
job identity come from audited production CoinLine evidence. Correlation uses
session identity, endpoint, and bounded timestamps or ordering supplied by the
joint bench.

The NOR trace must retain begin and completion events, block indices, program
errors, and a final count summary. Raw full payload bytes are not required in a
committed report.

## Production CoinLine evidence contract

The backend report must identify:

- evidence source as production CoinLine;
- registered job and firmware identifiers;
- source and target SHA-256 values;
- approved requested block list;
- first and retained session identifiers;
- first and retained request reasons;
- configured and observed interruption packet;
- whether another MT94 was assigned between sessions;
- requested and delivered block lists per session;
- XMODEM packet counts and final job disposition.

The report contains no credentials, private endpoint addresses, customer data,
or firmware contents.

## Pass criteria

Gate 8 passes only when all of these are true:

1. Production, not a fixture server, performed both code-server sessions.
2. The first session was interrupted at the required boundary.
3. The intermediate meets the declared criterion: unchanged active image, or
   the explicitly approved backed-up erased-sector proof above. The latter is
   an intermediate prerequisite, not proof of recovery.
4. No second MT94 was delivered.
5. The retained request reason was 2 and its block plan matched approval.
6. The resumed registered transfer completed without truncation.
7. Guest NOR operations and final hashes passed.
8. Separate warm restart, target version, configuration, and receiver service
   passed.

## Mandatory failure conditions

The run fails qualification if any of the following occurs:

- fixture-only or synthetic-host evidence is presented as production proof;
- source, target, compatibility binding, or block plan does not match approval;
- the interruption point is inferred rather than recorded;
- a replacement MT94 is sent before recovery;
- the retained reason is absent or not 2;
- active flash changes before completed recovery without an exact documented
  stock-application explanation;
- a selected block is missing or an unapproved block is delivered;
- wire capture is truncated or cannot correlate the two sessions;
- NOR begin and completion counts do not balance;
- final active or persisted flash differs from the expected image;
- restart, target version, configuration, or receiver service is unproved.

## Non-goals and model limits

- No partial physical NOR corruption is invented for a process terminated
  during an in-progress operation. The emulator persists completed operations.
- No customer field terminal or unregistered payload is used.
- No full raw transfer capture is committed.
- No backend production code is added to this repository.

## References

- [`../docs/firmware-download-storage.md`](../docs/firmware-download-storage.md)
- [`../docs/status/firmware-download-qualification-2026-11-28.md`](../docs/status/firmware-download-qualification-2026-11-28.md)
- [`../docs/next-development/firmware-interruption-recovery-plan.md`](../docs/next-development/firmware-interruption-recovery-plan.md)
- [`../test-plans/firmware-download-tests.md`](../test-plans/firmware-download-tests.md)
