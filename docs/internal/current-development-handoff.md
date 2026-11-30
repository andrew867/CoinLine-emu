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
approval. PR45 qualified admitted-alias native banking with one real synthetic
posting, a same-process second call, retained bank-stack/app restart and a
native warm read-only call. Genuine selected-MT92 NCC delivery and all three
final bank aliases subsequently passed from the downloaded state; the first
read balance/history and all three cleared in one running emulator process.
See `native-final-bank-aliases-2026-11-30.md` under `docs/status/` and the
ledger for exact tuples. The ordinary paid boundary subsequently passed;
the adjacent-control matrix remains partial as documented. The payment
configuration then passed ordinary selected MT26/MT92 delivery, application
acknowledgement and all 36 saved record/CRC comparisons, with only those two
records changed. Capture stayed off. Positive native MT53, actual retry and
single-capture settlement are the next shared gate; the stopped calendar and
counter must not be used as a future call identity. See
`native-payment-config-2026-11-30.md` under `docs/status/`.
This ordering does not close or remove the DLA recovery, alternate
INSTALL, charged settlement or regional requirements below.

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

## Prioritized unresolved emulator work

| Priority | Requirement | Current state | Completion evidence |
| --- | --- | --- | --- |
| P0 | Production DLA packet interruption and retained reason-2 recovery | Open | Two correlated production code-server sessions, unchanged active flash after interruption, reason 2 without a second MT94, completed apply, restart, version, and service evidence |
| P1 | MTR 2.0 `NCA1X03` required-table INSTALL | Blocked during required table updates | Cold INSTALL and separate warm service with exact failing table identified and fixed |
| P2 | Long-frame ADSI stability | Controlled ten-call native gate passed; ordinary package continuity remains open | Consecutive complete calls in one default-launched package instance with normal window/audio and retained writable state |
| P3 | Graphical paid-call control | Ordinary native deposit/no prepayment voice outpulse passed; charged settlement remains open | Separate card-capable route, genuine rate and authorization, connected media, positive native MT53 and exactly-once capture/reconnect |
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
