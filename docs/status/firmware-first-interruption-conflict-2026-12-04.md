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
NCC evidence is available in the preserved UART-read log. The existing strict
decoder verifies all four NCC sessions against independent byte counts and
hashes, with full frame/CRC coverage and explicit unique read-mirror alignment.
It establishes one exact 100-byte download record and its native acknowledgement.

The interrupted code connection has a complete, CRC-valid first 1,024-byte
packet followed by a 114-byte prefix of packet 2. Its recovered UART bytes match
the saved UART hash and an exact prefix of the sender stream. That sender stream
is derived from the pinned sender and registered target, with the observed
control prefix; its full hash independently matches the saved socket hash.
This is derived content correlation, not a new raw socket capture. Packet 2
remains incomplete at the UART. Full socket/UART equality still fails, and no
assertion has been relaxed.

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
| `first-interruption-primary-v2.json` | `060feeeb0ea77712016cbd0f609088d72a21585f50242d601c2710c398893be9` |
| `first-interrupted-byte-evidence-v1.json` | `9e06c9f9686120ce3cf245a98841baa614e17b4b2877284b36666d9f0e95a13d` |
| `failed-first-intermediate-manifest-v1.json` | `3d3ba102146e5cd3afe5fdcd48f6e08389a5322e108e21191e9ffd5f0017fb09` |
| `first-erase-cause-and-acceptance-conflict-v2.json` | `e7bab3204aa53ebcd29db1f2eba030c000592898d223963e05d60800177b9694` |
| `first-saved-state-audit-v1.json` | `30ef5c8ea59839967f5a74c3efcbac749a71d474a23176d6cd80b86f2d3bb9e2` |

The state audit intentionally returns failure for the active-image hash while
its 36 configuration-record checks pass. The full recovery gate, target apply,
restart/service and final release pairing remain unverified.

The preserved primary version 1 incorrectly classified raw inbound NCC evidence
as absent. Version 2 corrects that availability statement using existing logs;
both original physical-flash and full socket/UART equality failures remain.
