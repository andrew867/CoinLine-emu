# DLA recovery qualification ledger

Internal continuity record, not for redistribution. Updated 4 December 2026.

## Current result

The [corrected Linux recovery trial](../status/firmware-interruption-recovery-qualified-2026-12-04.md)
passes every recorded Gate 8 acceptance criterion under the accepted
backed-up erased-sector mode. Aggregate `e50bb31d`, actual final verifier
`fe317e12` and Linux pairing `dec79651` bind the first interruption, same-job
reason-2 recovery, 135 records, complete UART equality, NOR replay, final image,
32 retained blocks, genuine target version, full 36-record configuration,
default 35, normal target and separate warm service. All 149 focused tests pass.
The review's B1 criterion-binding bug was reproduced, fixed and rechecked on
the saved actual data. The immutable original decision is independently pinned;
the distinct derived application binds its exact bytes without a new decision.
The earlier NO-GO and old incorrectly labelled application remain preserved.
The independent reviewer closed B1 and returned whole-PR scoped code GO at
`78e145f5`, with private evidence separately checked by the coordinator.
Nonblocking hardening notes and operator review remain separate.

The literal unchanged-intermediate criterion remains failed and all earlier
failed operations remain preserved. Runtime source `ca2b4e26` and later helper
source `d3cb5d8e` have distinct roles. The latest actual saved manifest is
`build-dla-inputs/gate8-trial2-after-warm-v1/manifest.json`, SHA-256
`09ddb2536779939387306bb0ca8234c43ae89f14c1a0f56029e61bd46ba0c5c6`.
No owned native, controller, collector or transfer remains active. Native
Windows GUI, other platform execution and combined product alpha retain
their separate gates. Existing draft review does not authorize merge/release.

The following sections preserve the earlier 30 November checkpoint and its
historical open states; the current result above supersedes those states.

The completed cold graphical INSTALL and separate warm workflow remain
preserved. Their combined receipt is
`d1a78085612b495ed5870b2023e406bc845b291aae3e2c9d624d943c7f5c998d`.
No further paid call is required. GUI permission and final release pairing
remain open.

## Required acceptance

| Item | State | Evidence or next action |
| --- | --- | --- |
| Exact retained source/target and approved plan | Located and independently hashed | Source b09f9c64, target 43673e2a, 135 requested blocks, retain 208 through 239; full identities below |
| First-party registered incoming-job cutpoint | Backend component controls passed; native job not run | Separately tested job-scoped first-session cutpoint uses the existing packet-2 sender boundary. A checked combined host and actual registered native job remain required |
| Bounded per-session close and reset identity | Component verified | Missing cause and reset ID reuse each reproduced; corrected actual TCP control passes, with related NCC/SSI controls |
| New source baseline | Scoped pass | Primary 764b51cd, actual NCC identity, receiver cycle and all 36 saved bodies/CRCs; measured 83.61%, no 100% claim |
| Product call-in schedule setup | Scoped pass | Primary 2d44b449, original selected MT35/MT14, all 36 saved records/CRCs, source unchanged, actual clock/timer states and distinct timed MT8; measured 99.00%, no 100% claim |
| Normal MT94/MT14 and first reason 1 session | Not run for this candidate | Freeze new backend/runtime tuple after readiness, preserve source baseline |
| First current schedule pickup | Failed before delivery | Actual two MT9 requests reached normal dispatch; host refused the expired pickup window, no MT94/code attempt or arm claim. Preserve advanced fad state |
| Warm ordinary clock-response contract | Runtime prerequisite identified | Actual source flags disable valid-time/init/absolute scan after warm boot; backend reply contract review and bounded clock-only native acceptance required |
| Packet 2 interruption and unchanged active flash | Not run | Actual recorded cutpoint and intermediate state required |
| Retained reason 2, same approved blocks, no second MT94 | Not run | Restart only from the interrupted state, require exact first-party session proof |
| Complete transfer, NOR begin/complete counts, exact active/container hashes | Not run | All required blocks and untruncated guest UART receipt required |
| Target identity/configuration and separate warm receiver service | Not run | Actual target restart, ordinary configuration, receiver off/on and saved state required |

## Retained standard-profile inputs

- Historical worktree is `../coinline-emu-dla-pr/`. Its private
  `build/firmware/mtr2-production-task-ledger.md` records the earlier compatible
  135-block transfer and later configuration/service qualification. This
  continuity claim is not readiness for another job.
- Exact plan `build/firmware/candidate-later-v13-plan-v5.json` has SHA-256
  `1aab64abed31a99cd9c583c4a19018fab17169a96540f111796621eb3c4ff79d`.
  Source is `b09f9c64817f52522cdb4a01f43cdfe5422eb65cd087defeec2906e597d60e34`;
  target is `43673e2afe85b8122c73b52c8232d04b539f7d674b487c96660174f3cb6027cf`.
  The target file was independently hashed. The requested blocks are
  0 through 99 and 101 through 135, with 208 through 239 retained. Expected active
  image is `0ce358a8b5781ab20471170ba9f814aa3e62e1ef7c3ab6dd465f782cf0269fa1`.
- Source baseline is
  `build/firmware-acceptance/production-dla-live-v26-preflight/20261129T144220.076190Z/`.
  Its saved `flash.bin` hashes to the source above. Its seed-bound
  `program_flash` is `b10d1a744df6b4b06a0682e0fc4ed77e6c0bcb6a9231cc2bde1b12fbefd33ca5`;
  battery is `9c65e02b464f634e3c1ab48c236c782074dce614568aa5405f103e1269cad999`.
  The recorded emulated board profile is multipay-v1.3 with the two-line
  display. Older input metadata omits binary/controller identities; a new
  candidate must bind them.
- The historical target run is
  `build/firmware-acceptance/production-dla-live-v26-target-install-settings/20261129T154751.400186Z/`.
  Its saved container independently hashes to
  `cb9e245820f49e82a52a43988350538f53c7289a15d56b5071291bd722d41795`.
  The unrelated `build/firmware/flash-image.bin` does not match the source;
  it must not substitute for the verified baseline.

## Trace regression

New isolated branch: `emu/dla-wire-close-evidence`. Qualified executed
runtime 7ec593a3 and all cold/paid states remain unchanged.

- Missing-cause baseline failed, report
  `build-dla-wire/baseline-missing-cause/report.json`, SHA-256
  `2d2f23c6a17fc3ef8352783cf8de05dc9d68ea8511ea61ea18901841512fc3f4`.
- Cause-only intermediate failed at reset identity, report
  `build-dla-wire/cause-added-reset-id-control/report.json`, SHA-256
  `c496bd091c4b60ad870cc9a7cde5309b8809b4c5804c7e2e814e16ce9b620feb`.
- Corrected actual TCP control passed, report
  `build-dla-wire/close-cause-and-reset-id-fixed/report.json`, SHA-256
  `aa768d55a0e9e5d72f9f28557e7458e54393d02221f60312dabef4944c8e4282`.
- MSYS2 command `ctest --test-dir build-dla-wire -R '^test_modem_(code_server|ncc_tcp|ssi)$' --output-on-failure`
  passed all three tests. Raw reports remain local and uncommitted.

Gate 8 remains open. These observations do not replace native interruption,
retained recovery or final service evidence. No native window is active.

## New source baseline and next-state chain

The source-only run used the ca2b Linux package, image
`85c24060411225dd9e01768890c3c841d98ed2c7bbb573183d5b73bb56082e66`,
with the exact source state described above. Its frozen plan is
`build-dla-plans/source-preflight-v1.json`, SHA-256
`564bf5c6b5a304b245058f694faf7b41989b1f12118f80deec326314ee7f46fe`.
The finite native, wall-controller and per-connection relay bounds were
1,200, 1,320 and 1,320 seconds respectively, with 60 wall seconds reserved
for cleanup. Actual normal exit occurred well inside the bound.

Primary `build-dla-runs/coinline-emu-dla-source-preflight-v1/source-preflight-primary-v2.json`
has SHA-256 `764b51cdb557484c1db3ce91626493cddeb50d0692ef7a1678582f7a01f00733`.
It preserves v1 and corrects an unsupported literal off-hook transcription
to descriptive customer-prompt wording. The actual screenshots are unchanged.
The initially absent NCC contact was superseded by a later actual automatic
exchange; a proposed Craft entry never reached the guest. No further source
run is needed just to repeat this proof.

The new baseline is the run's
`native-output/native/20261130T234517.330494Z/nvram/cl_millennium/` directory:

- battery `682fba51dee54fd568a7c0ce90fb63382c8059b9b2052e073aacf7a99a199518`;
- nvram `a2f3f5defb517819be6070529196dffdf88d46a32a90cde3e5d761fcd9d3628d`;
- source-bound program flash
  `b10d1a744df6b4b06a0682e0fc4ed77e6c0bcb6a9231cc2bde1b12fbefd33ca5`.

The new isolated host is source 09393229, image 58cb2353. Its checked source
receipt 6cbc8b8a reports published source and target sets with 36 records each,
exact payload readback, source assignment, and zero schedules or jobs.
Actual host contact 0e84ce35 joins native session a760c713 and two observed
source-version records. Post-run publication c66146af rehashed all 72 bodies
unchanged. This is source readiness, not a registered interruption job.

The post-apply retained MT94 reference is cleared and cannot establish the
original schedule settings. Original incoming evidence was subsequently
recovered in `build-dla-inputs/historical-incoming-mt94-v2/report.json`,
SHA-256 `8e959bbac2279bb3f2307e1dcdaa7b0bed36e5afb397883501eb0bcf7adbefab`.
Its legacy port mirror needed the same uniquely corroborated one-byte
alignment recovery used by the retained payment evidence. The independent
TCP/UART count and SHA-256, followed by strict framing and CRC checks, match.
No captured file or guest state was changed. Existing backend-codec confirmation
of the exact recovered schedule subsequently confirmed the requested labels,
speed field and 135-block selection. Its expired time and endpoint fields do
not authorize a current job. The expected applied target report identity is
separate from those requested wire labels.

## Product call-in setup preparation

The source baseline above remains unchanged. The coordinator authorized a
separately versioned MT35 through the normal product editor and selected-data
download. The target assignment retains the original default MT35. Neither
configuration is a memory patch or an injected call-in reason.

The initial host candidate reproduced an ordinary Craft selection defect in
an actual API/TCP control: the selected MT35 was expected, but the full-set
MT50 arrived first. The backend integrated its previously qualified ordinary
Craft fix into a separate checked successor before native setup. The original
pending batch was preserved. This failed control and the subsequent passing
host controls remain separate from the actual native result below.

Offline report `build-dla-wire/mt35-offline-preparation-v1.json`, SHA-256
`3ce01126d4294968107fee2724b845901cdcb6f147b14892f119531397c47f9f`,
records ten passing admission controls and no native execution. It binds
prepared ordinary input phases to the existing source state. Actual prompt
review and delivery are still required. Draft `mt35-setup-draft-v1.json`
declares 1,200 emulated native seconds, 1,620 wall-controller seconds including
60 seconds reserved for cleanup, and 1,620 seconds from each accepted relay
connection. It is not a frozen launch contract or a quiet-window ACK.

Read-only extraction of the completed source preflight now also joins the
actual native MT36 and MT8, incoming MT20 calendar, complete strict frame
coverage and independent transport/UART counts and digests. The report is
`build-dla-runs/coinline-emu-dla-source-preflight-v1/source-ncc-clock-wire-evidence-v1.json`,
SHA-256 `0f04249a6104bad6eccb3b86333e985f24b19f09101120bd7e47ee00094a6134`.
The incoming MT20 calendar was 23:49:14 on 30 November 2026. The preserved
source state's calendar and binary clock both represent 23:49:57 that day.
These are historical observations, not the current running clock. A
source-specific passive observation binding is prepared; actual new samples
must be reviewed before claiming that observation works in the setup run.

## Completed MT35 setup and new source state

The setup ran on executed emulator source ca2b4e26 and image 85c24060,
with checked backend f78401d9 and image 007ae554. Final envelope f3961cfa
preserved base e39997ca and its 32 bound files, adding only the backend's
metadata clarification. Both owners explicitly ACKed the bounded window.

Actual ordinary Craft entry reached the native maintenance menu, then the
force-download item and separate start prompt. The original selected batch
completed with MT14 for record 35 alone. The native result displayed
Completed: 02, and closing/locking the cabinet returned it to receiver idle.
The later distinct MT8 carried no additional tables. It was joined to the
same-run clock and checksum-valid call-in timer states, with no further
emulated input after cabinet closure. See the
[scoped status report](../status/native-call-in-setup-2026-12-01.md).

Primary `build-dla-runs/coinline-emu-dla-mt35-setup-v1/mt35-setup-primary-v1.json`
has SHA-256 `2d44b44979682678532003a153eac68d0443c3477614e10fd57f0e18d30fb8bf`.
Saved audit `3f8b56e7...` verifies all 36 operational bodies and CRCs; the
source image and seed remain unchanged. Strict wire report `5efaafc0...`
joins native MT36/MT20, sole MT14[35], and distinct MT8. Timer report
`26266689...` joins an active checksum-valid call-in entry due at 01:02:49
and the same slot rearmed for 01:07:49. The passive read-watch produced only
a header and remains unqualified; immutable normal atomic battery snapshots
supply the clock and timer observations. No direct expiry instruction trace
was captured. Actual speed was 99.00 percent over 482 emulated seconds.

The exact next baseline is staged under
`build-dla-inputs/source-after-mt35-v1/nvram/cl_millennium/`:

- battery `0f2cfc3690f42a820cecdfc93ea1d9ec578135369a6faa1817dc556d2d82f8ca`;
- nvram `a2f3f5defb517819be6070529196dffdf88d46a32a90cde3e5d761fcd9d3628d`;
- program flash `b10d1a744df6b4b06a0682e0fc4ed77e6c0bcb6a9231cc2bde1b12fbefd33ca5`.

Its manifest is `a17b02097cd6a99e3b55e2d1aed25584b0d5ecd449c09be697553025f6c5e4be`.
The final snapshot clock is 01:05:16 UTC on 1 December 2026 and is stopped.
The plain timed MT8 requested no new time synchronization. The native initial
MT94 consumer requires its start to be strictly later than the actual native
clock; an equal or past initial start resets download state. The product job
must also use its supported current future-start contract. Do not infer
wall-clock catch-up. Declare finite phase bounds from both observed inputs.

The setup exited normally at 01:05:22.248661034 UTC, cleanup completed at
01:05:22.470274, and both support holds were explicitly released. No firmware
job or MT94 was created in this phase. Next is one checked registered-job
envelope, actual first-session packet-2 interruption and retained reason-2
recovery. Preserve the setup baseline; after interruption, only the actual
interrupted output may feed the retained phase.

## First pickup refusal and warm clock prerequisite

The prepared first phase used the existing executed emulator and checked
f784 host. Its normal native callback arrived after the current MT94 start,
and the host refused delivery through its existing pickup guard. The original
schedule was cancelled; no code attempt or packet-2 arm claim occurred.
Strict decoding reports two actual MT9 requests with MT13 responses only.
The host accepts MT9 through its existing ordinary call-in dispatch. Preserve
the original expected-MT8 plan as unsuccessful; do not rewrite the request.

Primary v2 is
`build-dla-runs/coinline-emu-dla-first-interrupted-v1/first-pickup-refusal-primary-v2.json`,
SHA-256 `40148ee4d183c0645e38a5d047698f9d186fb7d163103a81a8af8bad5550c664`.
See [pickup refusal](../status/native-download-pickup-refusal-2026-12-01.md).
The emulator exited 0, the unfulfilled close-watcher made the container
wrapper exit 1, and ordinary cleanup/preservation completed. Both support
holds were released. Actual speed was 99.58 percent over 496 emulated seconds.

New state is staged under
`build-dla-inputs/source-after-pickup-refusal-v1/nvram/cl_millennium/`:

- battery `fad7582f6bd28f222f9fb996b3bfcc5d6b2816446e1cf19665c0be986db0af3d`;
- nvram and source-bound program flash are unchanged at a2f3f5de and b10d1a74;
- manifest-v3 `8908c88804c39930a6825355ecfb8785c1d9c744462810f70788d1be4f797af7`;
- actual stopped clock is 01:13:32 UTC on 1 December 2026.

All 36 operational bodies and CRCs still match, with unchanged source active
image and seed. This state is after pickup refusal, not after a firmware
interruption. Do not replace it with the earlier setup baseline.

Clock evidence 70532fc4 joins source-bound runtime flags and actual queue
ownership. The setup snapshot has valid-time/init flags; warm initial and
final snapshots do not. Absolute scanning is disabled while relative
scanning remains enabled. The observed power-loss indication and CP UART read
support the startup explanation, with no direct flag-clear instruction trace.
The initial host pickup refusal remains a separate established cause.

Next is a bounded ordinary warm call-in clock-only acceptance after a
qualified backend response successor. It requires actual MT20/link ACK,
stored clock plus validity/init/absolute-scan transition, owned timer/service,
normal exit and saved state. No firmware job, card operation, request-type
forcing or clock/state injection is allowed in that phase. Draft e0e9ae6f
declares 900 emulated native seconds, 1,200 wall-controller seconds including
60 seconds cleanup, and 1,200 seconds from each accepted NCC connection.
No new native hold is active.

The subsequent code job must be authored only after preparation is complete,
with an explicit latest owner launch and pickup budget before its start. New
guard component report cd7ded85 preserves actual positive and expired Docker
controls; it does not qualify native delivery. The old job, schedule, unused
arm and all failed evidence remain preserved pending ordinary reconciliation.
