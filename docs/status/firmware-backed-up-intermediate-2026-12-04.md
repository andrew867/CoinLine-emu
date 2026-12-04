# Accepted backed-up erased-sector prerequisite

The explicit criterion decision accepts the observed first erased 64 KiB
sector only when the original sector backup and valid pending recovery state
are preserved. The original unchanged-active-image failure remains historical
evidence. This decision does not qualify recovery before an actual retained run.

The new evidence mode passes against the exact stopped first-phase files.
It verifies the approval-bound intermediate manifest and causal/primary reports,
all three saved-file hashes, the seed-bound container, erased first sector and
unchanged surrounding flash. It recomputes the exact source-sector backup,
identical critical recovery copies and their CRCs, pending block with no dirty
replacement, and zero programming. All 36 configuration records, original MT94
and all 32 retained blocks pass body/type/initialization/CRC or byte-equality
checks as applicable. The original literal active-image equality remains false.

The focused suite passes 95 controls with no failures or skips. Negative
controls cover changes outside the allowed sector, partial erase, wrong backup,
critical-copy/CRC/pending-state corruption, completed-block flags, programming,
record or MT94 changes, retained-block changes, wrong seed, unbound files and
approval mismatch. CLI controls require both proof and approval and retain an
overall refusal for an unfinished transfer. Earlier fixture digest and report
location failures remain in the private run output; checks were not relaxed.

Private evidence under `build-dla-gate8-20261204/`:

| Report | SHA-256 |
| --- | --- |
| `accepted-intermediate-state-assessment-v1.json` | `d1d334483f2669b3aed8b39eed8de5c2eac3358c4c2fddaabc16f23a6e022c0b` |
| `accepted-intermediate-proof-v1.json` | `2167eb9f0551370a5d0ce483609dd5dc62d43560649dc4e74267cb3aa255a4fd` |
| `failed-first-intermediate-manifest-v1.json` | `3d3ba102146e5cd3afe5fdcd48f6e08389a5322e108e21191e9ffd5f0017fb09` |

No native execution, emulator/firmware change or saved-state rewrite was part
of this check. The next phase must use the preserved intermediate state and
the same registered job, automatic reason 2, original MT94 and consumed arm.
Fresh live host, input, capacity and owner checks precede execution. Complete
135-block transfer/UART delivery, NOR/final image, retained blocks, target
identity/configuration/default scheduling, normal service, separate warm
service and final Linux source/package pairing remain open.

The later retained run is now recorded separately in the
[diagnostic-budget failure](firmware-retained-diagnostic-budget-2026-12-04.md).
It does not change this verified first-intermediate prerequisite or qualify
complete recovery.
