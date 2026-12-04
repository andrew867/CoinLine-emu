# Next CoinLine emulator development program

**Active roadmap from 29 November 2026.** This document supersedes the old
bring-up order for new work. The historical roadmap remains useful for design
history, but most of its emulator foundations are complete.

The program is ordered by unresolved acceptance risk. Do not skip a tranche by
substituting source inspection, a fixture-only result, or an unrelated passing
test. Each tranche ends with observable firmware or packaged-application
evidence.

## Current baseline

- Release `v0.1.0` is published from commit
  `3792cf5bde4bb054cd035356912b0984a1c05421`.
- MTR 2.x firmware-download acceptance gates 1 through 7 pass on production
  CoinLine and the stock terminal application.
- Firmware-download gate 8, production packet interruption followed by retained
  reason-2 recovery, is open.
- The next emulator qualification items after gate 8 are the blocked
  `NCA1X03` INSTALL, long-frame ADSI reliability, graphical paid-call control,
  and the remaining regional service cases.

The [internal handoff](../internal/current-development-handoff.md) records the
exact artifact identities and evidence boundary.

## Coordination and execution ownership

CoinLine-demo is the main coordination agent. It orders cross-repository work,
collects backend and ADSI dependencies, and routes all emulator execution back
to the CoinLine-emu agent.

Only the CoinLine-emu agent runs the emulator, its automated tests, native
acceptance benches, joint qualification sessions, packaging, artifact checks,
and release verification. The CoinLine backend and CoinLine-ADSI agents provide
changes, information, fixtures, service evidence, and explicit test requests;
they do not run CoinLine-emu themselves.

This ownership boundary applies to every tranche below. A support-agent result
is an input to emulator qualification, not a substitute for the CoinLine-emu
agent's observed test or package evidence.

## Tranche map

| Order | Tranche | Outcome | Required documents | Exit gate |
| --- | --- | --- | --- | --- |
| 1 | DLA-R0, interruption evidence contract | Emulator and CoinLine evidence can prove or reject an interrupted production job without interpreting raw dumps by hand | [specification](../../specs/firmware-download-interruption-recovery.spec.md), [implementation plan](firmware-interruption-recovery-plan.md), [test plan](../../test-plans/firmware-download-tests.md) | Negative fixtures fail for the right reason; a complete two-session evidence set is representable |
| 2 | DLA-R1, emulator reconnect and persistence fidelity | The modem route, guest UART, NOR model, and saved state expose the real guest behavior across disconnect and restart | Same DLA document set | Automated emulator tests pass; no host-side DLA or XMODEM response is synthesized |
| 3 | DLA-R2, production interruption bench | Production CoinLine disconnects at the required packet boundary and the stock application retains the retry | Same DLA document set | First session is interrupted, active image stays unchanged, no second MT94 is sent, and the next request reports reason 2 |
| 4 | DLA-R3, resumed transfer and final qualification | The retained request completes, applies, restarts, reports the target, and serves normally | Same DLA document set plus a dated status report | Gate 8 passes and `docs/STATUS.md` is updated with bounded evidence |
| 5 | L2-I0, `NCA1X03` INSTALL unblock | The one remaining MTR 2.0 required-table failure is reproduced, located, fixed, and restarted | New failure-specific spec and test plan after reproduction | Cold INSTALL and a separate warm service run pass without altering host tables to hide the defect |
| 6 | MEDIA-R0, ADSI long-frame reliability | Native connected ADSI menus complete repeatedly without PCM underruns | Update audio timing spec and add an ADSI reliability test plan | Repeated real-time runs complete CONNECT, menu navigation, release, and idle with zero underruns |
| 7 | CALL-R0, graphical paid-call control | A rated graphical call completes payment, media, clearing, and accounting | Paid-call behavior spec and end-to-end test plan | Native terminal and host records agree on rate, payment, connection, clear, and final accounting |
| 8 | REGION-R0, remaining service cases | 711, 811, shortened-number prompt, and metered hold or extension are qualified separately | Extend regional qualification test matrix | Each case has a native result and matching host evidence; unresolved cases remain explicitly open |
| 9 | REL-R1, next release | All completed tranches ship through the native matrix and matching private package process | [release runbook](../internal/release-local-package-runbook.md) | Tagged release and private package pass all listed archive and boot checks |

## Phase 1: close the firmware-download program

### DLA-R0: evidence contract

Purpose: make the remaining gate machine-checkable before the live attempt.

Implementation surfaces:

- `tools/acceptance/firmware_upgrade_evidence.py`
- `tests/fixtures/test_firmware_upgrade_evidence.py`
- bounded wire summaries emitted by `src/mame/coinline/millennium_modem.cpp`
  and `src/mame/coinline/millennium_hostbridge.cpp`
- production job evidence supplied by the separate CoinLine agent

Required evidence fields and rejection cases are normative in the recovery
specification. The validator must reject missing session correlation, an
unproved interruption boundary, reason 1 on the resumed request, a second MT94,
flash changes before recovery, mismatched registered hashes, and incomplete
post-restart service evidence.

### DLA-R1: emulator fidelity

Purpose: prove the emulator transports and persists what the stock application
does across a real TCP loss and relaunch.

Likely code and test surfaces:

- `src/mame/coinline/millennium_modem.cpp` and `.h`
- `src/mame/coinline/millennium_hostbridge.cpp` and `.h`
- `src/mame/coinline/millennium_flash.cpp` and `.h`
- `src/mame/coinline/millennium_flash_model.cpp` and `.h`
- `tests/devices/test_modem_code_server.cpp`
- `tests/devices/test_flash_model.cpp`
- `tests/fixtures/test_graphic_session_cli.py`

The expected result may be that no emulator correction is needed. That result
is acceptable only after the disconnect, carrier loss, guest UART behavior,
saved state, and reconnect sequence have been executed and inspected.

### DLA-R2: production interruption

The CoinLine backend agent owns the production code-server control that closes
the connection after the configured packet boundary. The emulator owns the
isolated terminal state, modem and UART fidelity, NOR persistence, bounded
traces, and the joint bench result.

The backend handoff must include:

- registered job identifier and registered payload digest
- source and target image digests and exact block plan
- first and resumed code-server session identifiers
- configured and observed interruption packet
- first and resumed request reason
- proof that no replacement MT94 was assigned between sessions
- delivered block list and XMODEM packet count for each session
- final job disposition

No credentials belong in the repository or handoff document.

### DLA-R3: recovery and closure

Resume from the actual retained terminal state. Do not reseed battery or flash
between the interrupted and resumed sessions. The final report must show:

1. unchanged active flash after the interrupted session;
2. automatic redial without another MT94;
3. reason 2 and the retained block plan on the resumed request;
4. complete registered transfer and balanced NOR operations;
5. exact active and persisted flash hashes;
6. firmware-initiated restart plus separate warm restart;
7. target identity and version;
8. configuration download and receiver service.

Only then may gate 8, `docs/STATUS.md`, and the dated qualification report move
to passed.

## Phase 2: later-firmware installation parity

### L2-I0: reproduce `NCA1X03`

Start from the exact registered image, board profile, and assigned table set in
`tools/acceptance/inventory.json`. Run a fresh cold INSTALL with NCC, EEPROM,
modem, and bounded I/O evidence. Identify the first required table that does
not complete and classify the failure before editing code:

- transport or framing;
- table persistence or EEPROM timing;
- board-profile I/O mismatch;
- telephony readiness or timer sequencing;
- host record content.

The emulator correction belongs in this repository. A backend defect or table
assignment mismatch is handed to the CoinLine agent with the exact record,
wire observation, and terminal state. Do not change fixtures or table content
to make INSTALL pass.

Required new documents after reproduction:

- `specs/nca1x03-install-parity.spec.md`
- `test-plans/nca1x03-install-parity-tests.md`
- `docs/next-development/nca1x03-install-plan.md`

## Phase 3: real-time media reliability

### MEDIA-R0: long ADSI frames

Reproduce the PCM underrun using the existing connected DTMF and ADSI path,
with real-time timing and audio metrics enabled. Separate emulator scheduling,
rendering load, host capture, and service response timing. A deterministic
offline PCM fixture may locate a defect, but it cannot close the connected
LAN acceptance gate.

Required updates before implementation:

- extend the applicable audio timing specification with the measured failure;
- add repeated-run and zero-underrun criteria to a dedicated ADSI reliability
  test plan;
- define the exact package and host settings in a run plan without storing
  credentials.

## Phase 4: rated-call behavior

### CALL-R0: graphical paid call

Use ordinary CoinLine quotes and the existing emulator coin or synthetic-card
interfaces. Qualify the terminal's displayed rate, payment acceptance,
connected state, media, clearing, CDR, and cashbox or synthetic-account result
as separate assertions. A host authorization or reservation alone is not a
terminal call pass.

### REGION-R0: remaining service cases

Run 711, 811, shortened-number prompting, metered hold, and metered extension
as separate scenarios. Do not combine them into one broad pass. Extend
`docs/status/regional-rating-qualification-2026-11-27.md` only with cases that
have native terminal and host evidence.

## Commit and PR cadence

Each tranche uses focused milestones:

1. specification and failing or rejection tests;
2. emulator implementation and automated regression;
3. bounded bench evidence and status update;
4. release changes, only when the tranche is fully qualified.

Commit messages and PR descriptions must state what behavior changed, which
commands ran, what passed, and what remains open. Raw captures, ROMs, saved
state, configured routes, and credentials remain local.
