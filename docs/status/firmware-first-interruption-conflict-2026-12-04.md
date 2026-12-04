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

The original interrupted transport/UART equality assertion also failed. The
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
remains incomplete at the UART. Literal full socket/UART equality is false.

A focused helper correction now distinguishes interrupted prefix evidence
from complete retained receipt, matching the specification's session scopes.
It requires actual byte inputs matching both recorded hashes and counts,
an exact prefix, two CRC-valid socket packets in sequence, a complete first
UART packet, and an explicit incomplete second tail. The audited packet-2
write and ACK1 guard remains mandatory. Retained success still requires full
equality. The 72 focused fixture checks pass, including corrupt-byte, count,
role, missing-proof and retained-partial refusals. Offline assessment of the
preserved first-session bytes passes this narrow correlation rule. The original
physical-flash criterion remains a historical failure, and overall recovery
qualification remains open.

The actual stopped state is preserved. The explicit criterion decision now
accepts only the backed-up erased sector with valid recovery state, while
retaining the original failure. See
[the accepted intermediate-state milestone](firmware-backed-up-intermediate-2026-12-04.md).
Actual same-job reason-2 recovery, no replacement record or rearm, the complete
135-block plan, final NOR/image, target configuration/default scheduling, and
separate normal and warm service remain mandatory and unexecuted. A future
retained phase uses this actual stopped state under fresh host/resource checks;
it must not restore the starting image. The erase model is unchanged.

Private evidence remains under `build-dla-gate8-20261204/`, outside commits:

| Report | SHA-256 |
| --- | --- |
| `first-interruption-primary-v2.json` | `060feeeb0ea77712016cbd0f609088d72a21585f50242d601c2710c398893be9` |
| `first-interrupted-byte-evidence-v1.json` | `9e06c9f9686120ce3cf245a98841baa614e17b4b2877284b36666d9f0e95a13d` |
| `interrupted-uart-actual-assessment-v1.json` | `19c3dbbfdebb1cfcf317b3b8ab7d7ffae77fc312899bb34c463f6978b4f2ae6e` |
| `failed-first-intermediate-manifest-v1.json` | `3d3ba102146e5cd3afe5fdcd48f6e08389a5322e108e21191e9ffd5f0017fb09` |
| `first-erase-cause-and-acceptance-conflict-v2.json` | `e7bab3204aa53ebcd29db1f2eba030c000592898d223963e05d60800177b9694` |
| `first-saved-state-audit-v1.json` | `30ef5c8ea59839967f5a74c3efcbac749a71d474a23176d6cd80b86f2d3bb9e2` |

The state audit intentionally returns failure for the active-image hash while
its 36 configuration-record checks pass. The full recovery gate, target apply,
restart/service and final release pairing remain unverified.

The preserved primary version 1 incorrectly classified raw inbound NCC evidence
as absent. Version 2 corrects that availability statement using existing logs;
the original physical-flash and old full socket/UART equality failures remain
preserved. The helper correction is separately assessed, with no new native
execution or change to firmware, runtime, flash, battery or retry state.
