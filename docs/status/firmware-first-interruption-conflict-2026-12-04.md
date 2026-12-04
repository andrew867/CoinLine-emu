# First interruption, recovery gate remains open

The registered first download reached the configured boundary after packet 2
was written and packet 1 was acknowledged. The scoped arm fired once. The
emulator observed the code peer close, requested normal exit and stopped with
exit 0 and no out-of-memory event. The reported speed was 99.99 percent over
924 emulated seconds. This verifies the interruption boundary, not recovery.

The original unchanged-active-image assertion failed. The first 64 KiB of
physical program flash is erased to `0xFF`, with 64,873 changed bytes. The
64-byte seed header and remaining 960 KiB are unchanged. The NOR trace contains
one completed erase and no program operations. All 36 source configuration
records retain their expected body, type, initialization and CRC. The original
download record remains initialized and CRC-valid. All 32 designated retained
blocks are unchanged.

Offline inspection of the bound input establishes a header-consumer path that
backs up a sector and erases it before waiting for the complete 4 KiB application
block. The stopped SRAM contains the exact original 64 KiB sector, and two
identical, CRC-valid recovery-state copies identify block 0 pending with no
completed replacement block. The stopped common-RAM erase routine matches the
bound input. Its selected bank and address resolve to the observed physical
sector. These joined observations support an early guest-directed erase;
instruction-by-instruction runtime provenance was not captured. A backup is
recovery evidence, not an unchanged physical image.

The current interrupted transport/UART equality assertion also fails. The
socket received 2,062 bytes and delivered 1,147 bytes to the guest UART before
the interruption. The capture summary reports no truncation. Full raw inbound
NCC bytes were not captured by the summary-only trace, so native persistence
and the host acknowledgement do not establish raw inbound packet integrity.
No assertion has been relaxed.

The actual stopped state is preserved. Retained retry, reset, rearm and restore
remain on hold for an explicit decision on the acceptance conflict. Any
separately reviewed recovery criterion must retain the exact backup and valid
critical state, same-job reason 2, no replacement download record or rearm,
the complete 135-block plan, final NOR and image checks, target configuration
and default scheduling restoration, and separate normal and warm service.
Suppressing an accepted erase in the model would change the behavior under test.

Private evidence remains under `build-dla-gate8-20261204/`, outside commits:

| Report | SHA-256 |
| --- | --- |
| `first-interruption-primary-v1.json` | `056a2513dd2ec1c7028a06f8cc3f526380c9a9eced069b59c09f505a0a4befcc` |
| `failed-first-intermediate-manifest-v1.json` | `3d3ba102146e5cd3afe5fdcd48f6e08389a5322e108e21191e9ffd5f0017fb09` |
| `first-erase-cause-and-acceptance-conflict-v2.json` | `e7bab3204aa53ebcd29db1f2eba030c000592898d223963e05d60800177b9694` |
| `first-saved-state-audit-v1.json` | `30ef5c8ea59839967f5a74c3efcbac749a71d474a23176d6cd80b86f2d3bb9e2` |

The state audit intentionally returns failure for the active-image hash while
its 36 configuration-record checks pass. The full recovery gate, target apply,
restart/service and final release pairing remain unverified.
