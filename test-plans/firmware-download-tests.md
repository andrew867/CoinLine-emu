# Test plan: MTR 2.x firmware download and interruption recovery

## Purpose

Verify the existing stock download application from MT94 schedule through the
separate production code-server route, registered transfer, guest NOR apply,
restart, and retained recovery after a packet-2 interruption.

This plan distinguishes automated emulator regressions from production
acceptance. A component fixture can reject broken emulator behavior, but it
cannot close the production CoinLine gate.

Normative behavior is in
[`../specs/firmware-download-interruption-recovery.spec.md`](../specs/firmware-download-interruption-recovery.spec.md).

## Current acceptance state

| Gate | State |
| --- | --- |
| Cold and warm baseline | Passed |
| MT94 over NCC and MT14 | Passed on production CoinLine |
| Distinct code-server dial and training | Passed on production CoinLine |
| Complete registered 135-block transfer | Passed on production CoinLine |
| Guest NOR apply and exact final hashes | Passed |
| Target restart, version, configuration, and receiver service | Passed |
| Production packet interruption and retained reason-2 retry | Open |

## Test classes

### Class A: deterministic emulator devices

These tests run without licensed firmware or production CoinLine:

- `test_flash_model`
- `test_firmware_download_staging`
- `test_firmware_download_apply`
- `test_modem_code_server`
- `test_mach_pio_c0`

They verify NOR commands and timing, persistence rules, independent NCC and
code-server routing, guest-controlled modem carrier, byte-transparent UART
transport, peer close, and reconnect behavior.

Class A must not synthesize a terminal DLA request or XMODEM response.

### Class B: evidence validation

These tests exercise only plans and bounded reports:

- `tests/fixtures/test_firmware_download_plan.py`
- `tests/fixtures/test_firmware_upgrade_evidence.py`
- `tests/fixtures/test_graphic_session_cli.py`

Add rejection tests for every mandatory failure condition in the normative
specification. A passing synthetic evidence fixture proves parser behavior
only.

### Class C: native stock-application bench

Run the actual registered MTR 2.x image in the emulator with production
CoinLine. This is the only class that can close gate 8.

## Prerequisites

- Clean emulator build from the candidate commit.
- Isolated two-line standard universal terminal profile.
- Registered baseline and compatible target images kept outside Git.
- Exact approved source-to-target download plan.
- Copy of independently installed battery and persistent flash state.
- Production CoinLine MT94 scheduler and code-server job.
- Backend interruption control configured for packet 2.
- Distinct NCC and code-server routes.
- Local settings and credentials kept outside committed artifacts.

## Automated regression procedure

On Windows, run these commands from MSYS2 MINGW64. Use a new build directory;
do not clean an existing evidence tree.

```bash
cmake -S . -B build-dla-recovery -DCMAKE_BUILD_TYPE=Release
cmake --build build-dla-recovery -j2
ctest --test-dir build-dla-recovery \
  -R '^(test_flash_model|test_firmware_download_staging|test_firmware_download_apply|test_modem_code_server|test_mach_pio_c0)$' \
  --output-on-failure
py -3 -m pytest \
  tests/fixtures/test_firmware_download_plan.py \
  tests/fixtures/test_firmware_upgrade_evidence.py \
  tests/fixtures/test_graphic_session_cli.py -q
```

Required new assertions before the live attempt:

1. Peer close drops carrier and finalizes the first code-server wire summary.
2. A reconnect receives a distinct session identifier.
3. Each session retains independent byte counts and SHA-256 values.
4. Intermediate active flash equality is the default. The separately approved
   backed-up erased-sector mode requires the exact approval-bound byte proof;
   absence of proof does not change the default.
5. Evidence without production source, packet boundary, reason 2, or
   no-second-MT94 proof is rejected.
6. Evidence with mismatched block plans or registered hashes is rejected.
7. Final qualification still requires NOR, restart, version, and receiver
   evidence.

## Production bench procedure

### Phase 1: baseline

1. Launch the isolated profile from copied installed state.
2. Record baseline active image SHA-256, persisted container SHA-256, seed
   binding, version, and idle service.
3. Perform a separate warm baseline launch and receiver cycle.
4. Generate the approved download plan from the exact source and target.

### Phase 2: schedule and first session

1. Start the emulator with bounded wire, modem, flash, keypad, VFD, and boot
   evidence enabled.
2. Deliver one production MT94 over NCC.
3. Capture MT14 for table 94.
4. Observe the distinct code-server call and modem training.
5. Correlate the first production job session with the emulator wire session.
6. Require request reason 1.
7. Have production CoinLine close at the packet-2 boundary.
8. Preserve battery, flash, wire, and production job evidence immediately after
   interruption.
9. Prove the intermediate meets the declared unchanged-image criterion or the
   explicitly approved backed-up erased-sector proof. Preserve the literal
   unchanged-image result in either case.

### Phase 3: retained recovery

1. Relaunch with the preserved battery and `program_flash` state.
2. Do not deliver another MT94.
3. Observe automatic code-server redial and a new wire session.
4. Require request reason 2 and the exact approved retained block list.
5. Allow the registered transfer and guest apply to complete.
6. Verify code-server byte delivery is not truncated.
7. Verify NOR begin and completion counts balance with no program error.
8. Verify active and persisted images against the independently planned result.

### Phase 4: restart and service

1. Capture the firmware-initiated restart or normal apply transition.
2. Confirm ordinary NCC reports the registered target identity and version.
3. Run a separate warm restart from the completed state.
4. Confirm the target version, exact active image, assigned configuration, idle
   state, receiver lift, customer interaction state, receiver replace, and idle
   return.

## Evidence tool invocation

Use the actual local paths for the isolated run. The final command must include
the registered images, approved plan, intermediate and final state, both
session reports, NOR trace, and post-restart service evidence. The interruption
mode requires both actual session summaries and the intermediate seed-bound
flash. A complete parser fixture is a validator control, not native acceptance.

The existing completed-transfer arguments remain mandatory:

```bash
/usr/bin/python tools/acceptance/firmware_upgrade_evidence.py \
  --seed <baseline-mapped-image> \
  --before <pre-job-program_flash> \
  --after <completed-program_flash> \
  --expected-image <registered-target-image> \
  --download-plan <approved-plan.json> \
  --flash-trace <guest-nor.jsonl> \
  --modem-wire-trace <bounded-wire.jsonl> \
  --production-job-evidence <production-job.json> \
  --require-interruption-recovery \
  --interruption-evidence <audited-interruption.json> \
  --interrupted-flash <intermediate-program_flash> \
  --interrupted-modem-wire-trace <first-session-wire.jsonl> \
  --expected-job-id <registered-job-id> \
  --post-restart-flash <warm-restart-program_flash> \
  --post-restart-boot-trace <warm-boot.jsonl> \
  --post-restart-events <warm-events.tsv> \
  --post-restart-keypad-trace <warm-keypad.jsonl> \
  --post-restart-vfd-snapshots <warm-vfd.jsonl> \
  --expected-firmware-id <registered-id> \
  --expected-version <target-version> \
  --output <new-report.json>
```

Do not overwrite an earlier evidence report. The tool intentionally creates a
new output file.

The final `--modem-wire-trace` is the retained run's raw summary file.
The audited interruption input uses schema
`coinline.firmware-interruption-evidence.v1`, source `coinline-production`,
and the same `jobId` as the completed production-job evidence. It records
`firmwareId`, `sourceSha256`, `artifactSha256`, `requestedBlocks`,
`initialMt94Acknowledged`, `replacementMt94Count`, `sessionCount`, and
`configuredInterruptAfterPackets`. Its `first` and `retained` objects each
record the actual `sessionId`, `jobId`, `requestReason`, `requestedBlocks`,
`deliveredBlocks`, `success`, `xmodemPackets`, and `wire` summary. The first
also records `observedInterruptAfterPackets` and `acknowledgedPackets`.

The tool requires reasons 1 then 2, packet 2 sent with only packet 1
acknowledged, distinct audited sessions, no replacement MT94, unchanged
intermediate active flash or explicit approved backed-up-sector proof, and
complete approved retained blocks. Each `wire`
must match the corresponding raw code-server summary, including connection,
open/close causes, independent counts, hashes and no capture truncation.
The retained successful transfer requires complete socket/UART count and hash
equality. The deliberately interrupted first connection may have a shorter
UART stream only when independently hash-matched byte files prove the exact
prefix, a complete first packet with valid CRC and sequence, and an explicit
incomplete second packet. Summary-only unequal counts do not pass.
Connection numbers may restart in separate emulator processes; the audited
host session identifiers must remain distinct. Existing final image, NOR,
version, separate restart and receiver-service checks remain mandatory.

For that interrupted-prefix proof, add:

```text
--interrupted-socket-rx <first-socket-bytes.bin>
--interrupted-uart-rx <first-uart-bytes.bin>
--interrupted-socket-origin captured|derived
--interrupted-uart-origin captured|recovered-log
```

Derived socket bytes also require `--interrupted-socket-derivation <record.json>`.
The report retains that record's SHA-256 and labels the bytes as derived, never
captured. Both byte files must independently match the actual wire-summary
lengths and SHA-256 values. The socket file must contain exactly two valid
1 KiB packets in sequence, after any CRC prompts and request acknowledgements;
the UART file must be their exact partial prefix with the first packet complete.
Packet 2 remains unacknowledged under the audited write-2/ACK1 guard. Keep byte
files private and uncommitted. This proof does not relax the unchanged-flash
assertion, retained full receipt, or any final acceptance requirement.

For an explicitly accepted backed-up erased-sector criterion, supply all four:

```text
--intermediate-recovery-proof <immutable-proof-manifest.json>
--intermediate-criterion-approval <exact-approval-receipt.json>
--intermediate-original-decision <independent-original-decision.json>
--intermediate-original-decision-sha256 <independently-known-sha256>
```

The proof manifest uses schema `coinline.backed-up-sector-proof.v2`. Its `parts`
map contains `approval`, `intermediate`, `causal`, `catalogue`, `first_primary`,
`state_audit`, `flash_trace`, `battery`, `nvram`, `program_flash` and
`original_decision`. Each reference
has a local `path`, byte count `bytes` and `sha256`. The approval receipt binds
the exact intermediate manifest, causal report and first primary; those bind
the source layout, configuration catalogue, trace and saved-state hashes.
The original decision file is supplied independently, must match its external
SHA-256 pin and must equal the proof's original-decision bytes. Keep its text,
time, schema and bytes unchanged. An original decision must contain the exact
five supported intermediate criteria and eight remaining requirements.
A derived application instead uses the distinct
`coinline.firmware.criterion-application.v1` schema, exact
`criterionId: backed-up-erased-sector-v1`, original decision hash and byte
count, unchanged criterion lists, and `representsNewUserDecisionOrWaiver: false`.
It cannot present itself as an original user decision. Legacy proof-v1 remains
available for exact original decisions with the same independent file and pin;
it does not promote a derived record to an original decision. Include refusal
controls for truthy unrelated criteria, changed remaining requirements,
wrong application schemas, missing or forged parents and refreshed hashes.
The verifier recomputes sector contents, backup equality, both critical CRCs
and pending state, record CRC/type/init/body checks and retained-block equality.
It permits no programming or completed replacement block. The original
`intermediate_active_unchanged` result remains false in the report when an
approved erased sector differs. This mode does not waive same-job reason 2,
no second MT94/rearm, full transfer, final NOR/image, target configuration or
separate normal and warm service.

## Pass criteria

All Class A and Class B tests pass, and the Class C run proves every condition
in the normative specification. In particular:

- interruption occurred on production CoinLine at packet 2;
- the intermediate met the declared unchanged-image or explicitly approved
  backed-up erased-sector criterion;
- recovery used retained state without another MT94;
- the resumed request reason was 2;
- the retained block plan matched approval;
- final wire, NOR, image, restart, version, configuration, and service evidence
  all passed.

## Failure handling

Classify a failed live run before changing code:

| Failure surface | Owner |
| --- | --- |
| MT94 assignment, production disconnect control, job audit, registered payload delivery | CoinLine backend agent |
| Carrier loss, guest UART bytes, connection lifecycle, flash model, persistent state, bounded emulator evidence | CoinLine emulator |
| Stock request reason, block selection, retry timing, and flash command sequence | Observed firmware behavior, not replaced by host logic |
| Image compatibility or approved block plan | Registration and lab preparation; do not bypass validation |

Record the exact blocker and preserve the isolated state. Do not resend MT94,
reseed flash, relax a hash, or edit a fixture to turn a failed run into a pass.

## Committed evidence

Commit only:

- one small generated qualification JSON when needed;
- one dated status summary with counts, hashes, gate results, and blockers;
- updated status and acceptance gate text.

Keep raw packet captures, full wire dumps, firmware images, battery state,
configured routes, and credentials under ignored local build directories.
