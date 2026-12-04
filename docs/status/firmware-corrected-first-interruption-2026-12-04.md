# Corrected trial first interruption

The separate corrected trial has completed its first interruption and
accepted intermediate-state prerequisite. One exact 100-byte MT94 reached
the native consumer and received MT14. The actual reason-1 request selected
the approved 135 blocks. The host wrote packet 2 after ACK1 and closed before
reading ACK2, with one scoped arm claim. The job now has attempt 1 of 2 and
remains eligible for the same-job retained request.

The host cutpoint fired at 12:45:42.158023 UTC on 4 December 2026. The native
container stopped normally at 12:45:42.720216411 UTC, exit 0 without OOM.
All 116 collected files passed their byte checks, and all 20 starting inputs
remained unchanged. The original failed trial and its partial state remain
preserved separately.

The first physical 64 KiB sector is erased, and its exact original contents
remain in SRAM. Both pending recovery records are identical and CRC-valid.
No replacement block was completed and no programming event occurred.
Surrounding flash, all 36 source records, the original MT94 and all 32
retained blocks remain intact. All 11 unchanged intermediate-state checks
pass under the previously accepted backed-up-sector criterion. The original
full physical-flash equality assertion remains false.

The actual socket received 2,062 bytes and the UART received 1,142. Strict
proof matches both recorded counts and digests, verifies the complete first
packet and preserves the 109-byte incomplete second-packet prefix. The
literal log contains 1,141 UART reads. Its known read-mirror alignment and
two tail bytes were recovered against the complete recorded UART digest;
those recovered bytes are explicitly separate from literal capture. The
whole independently derived sender stream also matches the actual socket
digest. Full equality remains mandatory for the later complete transfer.

The trial-specific criterion record is a clearly labelled application of the
preserved user decision. It preserves the original decision bytes, text,
time and role, and binds the new job and actual stopped files. It does not
represent a new approval or a waiver.

Private reports under `build-dla-trial2-20261204/` bind this scoped result:

| Report | SHA-256 |
| --- | --- |
| `first-accepted-intermediate-primary-v1.json` | `aa4943d348b9527d9a08b27d3d4f1a8e727c4dada55a6860dcc91b4db77f6f6b` |
| `accepted-intermediate-state-assessment-v1.json` | `0ae0b43e7719b6906e80b611548939026829a729e767634f375f257116746e8d` |
| `derived-criterion-application-v1.json` | `25faee065170776dab13a20d6cfe49f112325e18d5bffc5ca01511b85a1eb3ed` |

The next retained input is
`build-dla-inputs/gate8-trial2-after-first-interruption-v1/manifest.json`,
SHA-256 `047b3dc668cc41058a01e7877baec9d9547d258830392d0a25916e8d0e17ec75`.
Use these exact stopped files. Same-job reason 2, all 135 blocks, complete
UART delivery, NOR/final image, retained blocks, target configuration and
default schedule, normal and separate warm service, and final Linux
source/package pairing remain required. Gate 8 remains open.
