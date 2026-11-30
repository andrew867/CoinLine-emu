# DLA recovery qualification ledger

Internal continuity record, not for redistribution. Updated 30 November 2026.

The completed cold graphical INSTALL and separate warm workflow remain
preserved. Their combined receipt is
`d1a78085612b495ed5870b2023e406bc845b291aae3e2c9d624d943c7f5c998d`.
No further paid call is required. GUI permission and final release pairing
remain open.

## Required acceptance

| Item | State | Evidence or next action |
| --- | --- | --- |
| Exact retained source/target and approved plan | Located and independently hashed | Source b09f9c64, target 43673e2a, 135 requested blocks, retain 208 through 239; full identities below |
| First-party registered incoming-job cutpoint | Open backend dependency | Existing standalone packet-interruption option is not an incoming-job option. Backend is reconciling the historical job and preparing separately tested support |
| Bounded per-session close and reset identity | Component verified | Missing cause and reset ID reuse each reproduced; corrected actual TCP control passes, with related NCC/SSI controls |
| Normal MT94/MT14 and first reason 1 session | Not run for this candidate | Freeze new backend/runtime tuple after readiness, preserve source baseline |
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
  Recorded hardware is multipay-v1.3 with the two-line display. Older input
  metadata omits binary/controller identities; a new candidate must bind them.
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
