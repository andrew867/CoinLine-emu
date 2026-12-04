# Current CoinLine emulator development handoff

**Internal continuity record, not for redistribution. Updated 4 December
2026.** This file is the first stop for the next emulator session. It separates
verified results from unfinished work and avoids repeating the same repository
survey.

## Current recovery qualification, 4 December 2026

The [corrected full Linux trial](../status/firmware-interruption-recovery-qualified-2026-12-04.md)
passes Gate 8 under the explicitly accepted backed-up erased-sector criterion.
The final actual CLI report is `fe317e12`, full private aggregate `e50bb31d`,
and exact Linux pairing `dec79651`. Normal target primary `20121ed7` and
separate warm primary `d3e4b991` bind all 36 target records, default 35,
unchanged final image and reviewed receiver off/on. The warm run made no NCC
contact; target identity comes from the genuine target-phase report and exact
image continuity. All 149 focused helper tests pass. Runtime source remains
`ca2b4e26`; latest evidence helper source is separately `d3cb5d8e`.
Independent review's B1 false approval acceptance was reproduced and fixed;
the original decision is unchanged, the earlier derived schema now refuses,
and its distinct replacement binds an independent original-file/SHA-256 pin.
See the [binding correction](../status/firmware-criterion-binding-review-correction-2026-12-04.md).

The sole latest saved output is
`build-dla-inputs/gate8-trial2-after-warm-v1/manifest.json`, SHA-256
`09ddb2536779939387306bb0ca8234c43ae89f14c1a0f56029e61bd46ba0c5c6`.
All native phases, collectors and transfers have stopped. No new native run,
job, MT94, rearm or restoration is required. Previous inputs and partial
failures below are history, not instructions to repeat them. Independent
code review closed B1 and returned whole-PR scoped code GO at `78e145f5`.
The existing draft PR is updated; final operator review remains separate.
The initial NO-GO and its source/evidence remain preserved. No merge or
release is authorized by this milestone.

## First interrupted firmware download, 4 December 2026

The registered first phase reached actual packet-2 write with ACK1 and a single
scoped fault claim, then stopped normally. Its full unchanged-active-image
criterion **failed**: the first 64 KiB is erased, with 64,873 changed bytes and
no changes beyond that sector. The exact original sector is present in stopped
SRAM, and the two critical recovery-state copies are identical and CRC-valid.
Bound-input analysis establishes backup and erase before waiting for the full
4 KiB application block. Do not suppress that erase or reinterpret the backup
as an unchanged active image. The original interrupted RX/UART equality check
also failed, with 2,062 socket bytes and 1,147 guest UART bytes. A separate
evidence-helper correction now verifies the exact interrupted prefix using
independently hash-matched bytes, CRC/sequence and incomplete-tail evidence.
All 72 focused checks and offline correlation of the preserved actual bytes
pass; retained full equality and the emulated NOR equality failure remain unchanged.

See [the first-interruption conflict](../status/firmware-first-interruption-conflict-2026-12-04.md)
for evidence hashes and limits. Preserve the actual three stopped-state files
bound by `build-dla-gate8-20261204/failed-first-intermediate-manifest-v1.json`.
They supersede the starting state for the retained attempt. An explicit
criterion decision now accepts only the backed-up erased sector, exact backup
and valid pending recovery state, with the original failure retained. The
[accepted intermediate check](../status/firmware-backed-up-intermediate-2026-12-04.md)
passes against those actual bytes with 95 focused controls. The subsequent
same-job retained phase sent actual reason 2 and transferred 59 acknowledged
blocks, then its diagnostic budget requested ordinary exit. Automatic VFD
snapshots dominated the budget. Native exit was 0, wrapper exit was 1 and
the two-attempt job is exhausted. See the
[retained diagnostic-budget failure](../status/firmware-retained-diagnostic-budget-2026-12-04.md).
Preserve that partial state and all previous files; no third attempt, rearm,
reset or restoration is authorized. The separate corrected trial has completed
its [source prerequisite and capture proof](../status/firmware-corrected-trial-source-2026-12-04.md).
Its actual new predecessor is
`build-dla-inputs/gate8-trial2-source-after-clock-v1/manifest.json`, SHA-256
`fa2d8e7be2a9a54ee21b9c2b33127544f4ba4ef5502da49b961749ae7fa46ef7`,
stopped at 12:09:53 UTC on 4 December. The source active image and all 36
records remain exact. The corrected optional VFD snapshot selection preserved
final CPU, boot, display, raw modem, wire and NOR evidence. The separate
[corrected first interruption](../status/firmware-corrected-first-interruption-2026-12-04.md)
has now verified the actual one-shot write-2/ACK1 boundary, strict interrupted
bytes and all 11 accepted intermediate checks. Its exact new retained input
is `build-dla-inputs/gate8-trial2-after-first-interruption-v1/manifest.json`,
SHA-256 `047b3dc668cc41058a01e7877baec9d9547d258830392d0a25916e8d0e17ec75`.
This supersedes the complete source state for the same new job's retained
attempt. Do not restore the pre-interruption state or use the exhausted old
job. The [corrected retained transfer](../status/firmware-corrected-retained-transfer-2026-12-04.md)
has now completed same-job reason 2, all 135 exact records, complete recorded
socket/UART equality, full NOR replay, the expected final image and all 32
retained blocks. All 21 interruption-correlation checks pass. The next actual
predecessor is `build-dla-inputs/gate8-trial2-after-retained-v1/manifest.json`,
SHA-256 `ff2d5e8fa250c3be91b7a133c8dbe0a1eb722aefd4cb9caf4f0076e6436c59d3`.
Target version/configuration, normal receiver, separate warm service and final
Linux pairing were subsequently qualified by the current milestone above.
Earlier clock and scheduling milestones keep their original scope.

## Shipping qualification, 2 December 2026

Work resumed with shipping priority. Claim the executed Linux native scope;
other platform archives have integrity-only coverage. Native Windows GUI and
audio remain unqualified pending the existing access permission. Card-first
is a documented follow-up to the qualified dial-then-card scenario, and the
extra firmware matrix is follow-up coverage. Preserve all paid, cold, warm
and partially transferred states. No additional paid call is required.

The standard two-line clock run now has actual outdated-state restart,
literal first MT9 with fresh MT20 and stored validity/init transition, a
separate timer-owned MT8 with fresh MT20/ACK/end, unchanged 36 records,
reviewed receiver service/idle and normal cleanup. See
[retained-clock recovery](../status/standard-retained-clock-recovery-2026-12-02.md)
for exact hashes and limits. Its first MT9 supplied correction, so direct
stale-to-first-MT8 correction remains unproved. Actual speed was 99.79 percent
over 461 emulated seconds. The advanced source manifest is
`build-dla-inputs/source-after-oem-clock-v1/manifest.json`, SHA-256
`11de91aaeb53616525d5ea3b8158c6777d9ce96f4e7e398923a662c91cc7a61f`.
That state was the predecessor of the source-version preflight below. Preserve
it, and use the actual advanced preflight output for the next source operation.

The graphical profile's ordinary selected-MT35 setup is now verified, with
actual MT14, Completed02, all 36 persisted record checks, reviewed receiver
service/idle and normal exit. See
[graphical scheduling setup](../status/graphical-clock-scheduling-setup-2026-12-02.md).
Its actual new state is
`build-clock-inputs/graphical-after-mt35-setup-v1/manifest.json`, SHA-256
`dd21d23de28d38f1b7d474564531cf7b5c79da378f991642043686444b2d6967`.
Only MT35 changed; the original paid state and ledger remain untouched.
Actual speed was 99.92 percent over 867 emulated seconds.

The setup also found a new post-download MT8 receiving a new MT13 without
fresh MT20 after the previous MT13 was acknowledged. Native wire and host
timestamps preserve that failure. The checked successor passed 106 integration
and 18 protocol cases, including the exact new MT8/MT9 continuation and retained
callback controls. The actual packaged source is the tested merge, distinct
from the pull-request head.

The separate graphical outdated-clock/no-download workflow is now verified
from the actual setup output. Literal first MT36 supplied fresh MT20 and
corrected stored time/validity/init. A later independent timer-owned MT8
received another fresh MT20, acknowledgement and end, with the owned timer
rearmed and all 36 records unchanged. Reviewed receiver service/idle and normal
exit passed. See
[graphical retained-clock recovery](../status/graphical-retained-clock-recovery-2026-12-02.md).
Its first MT36 supplied correction, so direct stale-to-first-MT8 remains
unproved. Actual speed was 99.62 percent over 645 emulated seconds. Preserve
`build-clock-inputs/graphical-after-clock-v1/manifest.json`, SHA-256
`3d4b5f7dd6025833e379001d3429cf07aeb5d1d6913bf9ccb45fec5d224b93f1`.
No MT35 replay or original-state substitution is needed. The exact selected
download/new-request edge was not repeated in this no-download native phase.

The standard source-version preflight on 3 December now has genuine matched
MT60 observations in the isolated host. One ordinary cover opening and closure
produced two alarm trailers containing the same 28-byte version record on the
native wire and in the current host. Ordinary MT9/MT8 exchanges supplied fresh
time first. All 36 saved source records and the active source program remained
unchanged; reviewed idle and normal exit passed. See
[source-version preflight](../status/standard-source-version-preflight-2026-12-03.md).
Its primary SHA-256 is
`94143b3f39897afdf66835a75fee652b98274687557158b78f59166b5cef751e`.
The sole next Gate8 source is
`build-dla-inputs/source-after-version-report-v1/manifest.json`, SHA-256
`ee32510a607651fbeaca8aa1e9d56be42524528165a370a231fdac660f59eb27`.
Its stopped clock is 02:26:12 UTC on 3 December, with valid time and init flags.
Actual speed was 99.77 percent over 457 emulated seconds. No new firmware job,
MT94, schedule or arm was created. The two host services were stopped normally
after the final witness, with volumes and history preserved.

The single declared firmware interruption/recovery gate remains required.
Count neither fixture/controller tests nor clock results as native recovery.
After the maintenance restart, a separate ordinary current-clock preparation
completed on 4 December. Literal MT36 supplied the first MT20, ordinary upload
traffic was preserved, and two subsequent MT8 requests each received fresh MT20
with matching acknowledgement before end. The final clock was 01:03:59 UTC,
with valid time/init flags, all 36 records and the active source unchanged.
The sole next source is now
`build-dla-inputs/source-after-postboot-clock-v1/manifest.json`, SHA-256
`568fb1ca938254ba18d4ac212919807a1e8d2c9185ef939c80c4b5eb4ba5af6b`.
The earlier `ee325` state is its preserved predecessor, not the next input.
See [postboot clock preparation](../status/standard-postboot-clock-preparation-2026-12-04.md)
for the exact scope, redaction limits and retained guard refusals.

Final Linux package/source pairing is still open. Any new job and native run
requires its checked host contract, preserved advanced state and fresh bounded
resource handoff. The local held clock container remains Created and unstarted;
the completed clock runs used separately frozen remote tuples because laptop
CPU contention was observed. No further paid call is needed.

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
records changed. Capture was off during that installation phase. The later
source `7ec593a3` run qualified one answered dial-then-card call, a positive
native MT53 for 3 minor units, identical saved-record retransmission after
deliberate upload-response loss, MT5 acknowledgement, an empty saved queue,
and exactly one bank capture despite a lost posted response. The primary
summary is `build-auth-runs/coinline-emu-native-payment-2020/native-paid-call-qualification-summary.json`,
SHA-256 `c2f326f9fb3b9d043253c2faf47ce9c04a7d2fb6b91587b43ad4103d56e84b05`.
See [native paid-call settlement](../status/native-paid-call-settlement-2026-11-30.md)
for the exact scope and preserved failed supplementary audio assertion.
Card-first validation remains an open backend phase contract.

The new isolated blank-state cold run now completed normal full 35-record
delivery and exact saved body/CRC comparisons, native peripheral checks,
installed-marker persistence, cabinet closure and receiver-service/idle.
Primary `5fb2b13f...` explicitly preserves late coin-input status 65 failures and the
prompt-responsive controller correction, with measured 97.74-percent speed.
See the ledger and [cold INSTALL budget correction](../status/native-cold-install-connection-budget-2026-11-30.md).
The separate warm service check also passed, using only that cold-created
state in another writable volume. Actual receiver off/on reached the native
deposit/card/dial prompt and returned to receiver service; all 35 saved
records/CRCs remained valid. Warm primary is `dcaeb965...`, aggregate cold/warm
acceptance is `d1a78085...`, and actual warm speed was 98.19 percent over 123
emulated seconds. Both holds were released. Preserve both resulting states,
the qualified payment state and its ledger. DLA interruption recovery is the
next independent native priority. No further paid call is needed.
Ordinary Windows GUI/audio still requires the pending app-access permission.
Do not use another interface to bypass it. Alternate INSTALL and regional
requirements below remain open.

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

## Current unpublished package candidates

`build/dist/latest-candidates.json` in the main emulator checkout indexes
the source `7ec593a3053f48e872f079bc2dfd1e2f97fdb8d7` candidates. The current
Windows archives are:

| Archive | SHA-256 |
| --- | --- |
| `CoinLine-Emulator-OEM-Windows-x64-20261130T190343.614776Z.zip` | `baf394cea0720df02339e971d0dcde2af1debeb39ff1f654e054f3198e78124a` |
| `CoinLine-Emulator-Dual-Windows-x64-20261130T193800.596833Z-local-roms.zip` | `490d7ab8e11fa5cc1a5f0085434abc99fccd51a6d92886a4a4dd5c974012304b` |

Archive integrity, complete manifests and input preflights passed. The paid
workflow executed the matching Linux candidate, image `2842b495...`, rather
than these Windows executables. The Windows ordinary launcher/window/audio
gate remains open. The private archive has authorized program and voice
inputs but no service credentials or final qualified initial state. All
platform package jobs passed. The macOS arm64 candidate also passed its
sidecar checksum and all64 manifest entries, with both executables identified
as arm64 Mach-O. Report `build-auth-runs/ci-7ec-macos-integrity/report.json`
has SHA-256 `b828883797bd4ca359cd2b8bb81de3fc6bd8a94282e6ec4b778c9fc0ac31b7c2`.
This is archive/architecture evidence, not native macOS execution or audio.
These candidates are unpublished and do not replace `v0.1.0`. Approved
immutable acquisition of the complete Demo input set also remains open.

## Historical private package for the published baseline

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

The next DLA task is the controlled production interruption and retained
recovery defined by:

- [Normative recovery specification](../../specs/firmware-download-interruption-recovery.spec.md)
- [Implementation plan](../next-development/firmware-interruption-recovery-plan.md)
- [Test plan](../../test-plans/firmware-download-tests.md)

## Prioritized unresolved emulator work

| Priority | Requirement | Current state | Completion evidence |
| --- | --- | --- | --- |
| Current Demo priority | Complete graphical cold INSTALL and fresh-state package | Open, complete required set under review | Normal full provisioning from blank writable state, required record ACKs and persistence, INSTALL checks, cabinet closure and separate warm service on the exact package |
| P0 | Production DLA packet interruption and retained reason-2 recovery | Open | Two correlated production code-server sessions, unchanged active flash after interruption, reason 2 without a second MT94, completed apply, restart, version, and service evidence |
| P1 | MTR 2.0 `NCA1X03` required-table INSTALL | Blocked during required table updates | Cold INSTALL and separate warm service with exact failing table identified and fixed |
| P2 | Long-frame ADSI stability | Controlled ten-call native gate passed; ordinary package continuity remains open | Consecutive complete calls in one default-launched package instance with normal window/audio and retained writable state |
| P3 | Graphical paid-call control | Ordinary no-payment control and scoped dial-then-card settlement/retry passed; card-first and final mapping remain open | Preserve exact paid tuple; qualify card-first contract, final namespace/profile mapping and final package binding separately |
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
