# Current CoinLine emulator development handoff

**Internal continuity record, not for redistribution. Updated 30 November
2026.** This file is the first stop for the next emulator session. It separates
verified results from unfinished work and avoids repeating the same repository
survey.

## Active Demo qualification, 30 November 2026

The Demo coordinator assigned long-frame ADSI continuity first, followed by
the genuine paid-call boundary and Linux package/input checks. Read the
[turnkey release ledger](turnkey-release-ledger.md) for current branch,
candidate, bench identity, failed runs, open gates and service dependencies.
PR44 is a draft implementation with ten uninterrupted isolated native calls,
exact guest consumption, reviewed screens and independent wire confirmation.
Ubuntu package startup, external inputs and pinned SIP setup passed. The
ordinary Windows package's same-instance calls remain pending app-access
approval; authenticated native banking remains open. This ordering does not close or remove
the DLA recovery, alternate INSTALL or regional requirements below.

## Published baseline

| Item | Verified value |
| --- | --- |
| GitHub repository | `andrew867/CoinLine-emu` |
| Release | `v0.1.0` |
| Release commit | `3792cf5bde4bb054cd035356912b0984a1c05421` |
| Annotated tag object | `1fbaddeff213c96557c7ec62753b9d24435e9154` |
| Native release workflow | GitHub Actions run `46287846341`, all jobs passed |
| MAME base revision | `e776c98438a465d3486c367cbad3777a6eb7902e` |
| Public Windows ZIP SHA-256 | `e816280c339520ca36ade0f9797ec83e0c8057189bd04e9e44bc69abb1216dc1` |
| Packaged Windows emulator SHA-256 | `2d776cc1363279c5e4f40185b3620d466ffde5fdba5da9f5f7b1e0cd776964f1` |

The release contains Windows x64, Linux x64, macOS arm64, and matching source
archives with SHA-256 sidecars. Public packages do not contain local firmware,
Voiceware ROMs, configured ADSI routes, credentials, or saved terminal state.

## Latest private local-ROM package

The private dual-profile package is:

`build/dist/CoinLine-Emulator-Dual-Windows-x64-20261129T174426.060802Z-local-roms.zip`

Its SHA-256 is:

`d7d641793c2b0725ba505e46e4e191a544eb0bde1ca151cf19fe1413e4ad041f`

It was built from the exact `v0.1.0` source commit and exact released Windows
emulator executable. It contains the authorized OEM and registered graphical
images, both local voice ROMs, the assembled telephony controller model, and
the local shared ADSI configuration. Its archive checksum, compressed-data
test, complete internal manifest, profile checks, runtime imports, MAME driver
enumeration, and bounded OEM and graphical boots all passed. No emulator
process remained after those boots.

The validated input set used for that build is currently retained at
`build/dist/ci-pr38-2fdc743/local-inputs/`. This is an internal legacy evidence
path, not a public or stable interface. Before the next package build, copy the
same authorized files to the neutral local-only path
`build/package-inputs/local-release/` and use that path in the runbook. Do not
commit either directory.

## Firmware-download status

The stock MTR 2.x download application completed the production CoinLine path:

- MT94 delivery over ordinary NCC and MT14 acknowledgment passed.
- The distinct code-server call, modem training, and carrier passed.
- The stock request selected 135 4 KiB blocks.
- CoinLine delivered all selected blocks in 542 XMODEM packets.
- All host bytes reached the guest UART without truncation.
- Guest-issued NOR erase and program counts balanced.
- Active and persisted flash matched their independently planned hashes.
- The target identity survived a separate warm restart.
- All assigned configuration records completed and receiver service passed.

Acceptance gate 8 remains open. The production code-server path has not yet
been interrupted after packet 2 and then completed through the retained
reason-2 retry. The fixture-only interruption result is useful component
evidence, but it cannot close the production gate.

The next task is therefore not another full happy-path transfer. It is the
controlled production interruption and retained recovery defined by:

- [Normative recovery specification](../../specs/firmware-download-interruption-recovery.spec.md)
- [Implementation plan](../next-development/firmware-interruption-recovery-plan.md)
- [Test plan](../../test-plans/firmware-download-tests.md)

## Agent ownership and coordination

CoinLine-demo is the main coordination agent for work after this handoff. It
maintains cross-repository ordering, dependencies, assignments, and blocker
tracking. It does not run the emulator.

The CoinLine-emu agent exclusively owns:

- launching or operating CoinLine-emu;
- emulator device and integration tests;
- native firmware acceptance benches;
- joint CoinLine and emulator qualification runs;
- distribution packaging, local-ROM packages, manifests, and artifact checks;
- release verification and emulator-side evidence reports.

The CoinLine backend agent owns host-side scheduler, MT94, code-server,
registered-job, and audited backend-evidence changes or information. It sends
backend deliverables and explicit bench requests to CoinLine-demo and the
CoinLine-emu agent. It must not run CoinLine-emu.

The CoinLine-ADSI agent owns InfoLine and ADSI service behavior, including the
current frame-length and connected-media investigation. It supplies service
specifications, fixtures, bounded service evidence, and explicit emulator test
requests. It must not run CoinLine-emu.

Support agents may inspect public emulator documentation and source when needed
to define an interface or explain an observation. They do not launch the
emulator, operate an acceptance session, package a build, or claim an emulator
gate. All such work returns to the CoinLine-emu agent for execution and
verification.

## Prioritized unresolved emulator work

| Priority | Requirement | Current state | Completion evidence |
| --- | --- | --- | --- |
| P0 | Production DLA packet interruption and retained reason-2 recovery | Open | Two correlated production code-server sessions, unchanged active flash after interruption, reason 2 without a second MT94, completed apply, restart, version, and service evidence |
| P1 | MTR 2.0 `NCA1X03` required-table INSTALL | Blocked during required table updates | Cold INSTALL and separate warm service with exact failing table identified and fixed |
| P2 | Long-frame ADSI stability | Controlled ten-call native gate passed; ordinary package continuity remains open | Consecutive complete calls in one default-launched package instance with normal window/audio and retained writable state |
| P3 | Graphical paid-call control | Free short-code routes pass; ordinary paid-call control fails | Genuine rated call, payment control, connected media, clearing, and accounting |
| P4 | Remaining regional service cases | 711, 811, shortened-number prompt, and metered hold or extension remain open | Native call evidence and matching host records per case |

Physical interface qualification, additional hardware variants, and historical
issuer behavior are separate evidence tracks. Do not convert those unknowns
into emulator code without a measured mismatch.

## Files that define current truth

Read these in order when a result or boundary is disputed:

1. `docs/STATUS.md`
2. `docs/firmware-download-storage.md`
3. `docs/status/firmware-download-qualification-2026-11-28.md`
4. `docs/next-development/README.md`
5. The tranche-specific specification, plan, and test plan

The older `docs/implementation-roadmap.md` and `docs/tranche-plan.md` describe
historical bring-up. They are not the active backlog.
