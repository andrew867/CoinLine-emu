# Native download pickup refusal

The first registered-download attempt stopped before firmware delivery. The
host's normal current-time guard refused the prepared record because its
01:30:01 UTC start was no longer later than actual pickup. The first recorded
request arrived at 01:30:54.360865 UTC. The schedule was cancelled, with zero
code attempts and zero claims on the packet-2 arm. The guard was preserved.

Strict native wire decoding identifies two literal MT9 callback-return
requests, each with an MT13 response. MT9 uses the existing host's ordinary
call-in dispatch. The original plan expected MT8; that expectation was not
met and the requests are not relabeled. No MT94, MT14 for record 94, MT36,
MT20 or code-server session occurred in this run.

The emulator owner requested ordinary shutdown after confirming the refusal.
The emulator returned 0. The container wrapper returned 1 because its required
first-code-close condition was not reached. No forced stop occurred. Artifacts
were copied and all 24 original bound files remained unchanged. Actual speed
was 99.58 percent over 496 emulated seconds.

All 36 saved source records and CRCs still match the published operational
set. The source active image and seed binding are unchanged. The advanced
saved state is preserved for subsequent qualification; the earlier setup
baseline must not replace it.

The retained evidence also establishes a separate clock prerequisite. A
source-bound compiled guard and exact queue bounds identify the actual
runtime flags and active timer slot. Valid-time and completed-initialization
flags were set after the earlier setup, then absent in the warm run's initial
and final snapshots. Relative timers remained enabled, while absolute timer
scanning was disabled. An advancing stored clock alone did not establish
valid-time initialization.

The controller emitted the long-power-loss indication once and the CP UART
read it. The matching consumer path explains how startup can invalidate time;
the exact clearing instruction was not traced. This observation is distinct
from the established host pickup refusal. The normal MT8/MT9 time-response
contract is under backend review. Its next acceptance requires an actual
MT20, native acknowledgement, stored-clock and validity/init transition,
timer reconciliation and receiver service, with no firmware job or card
operation.

Primary local report
`build-dla-runs/coinline-emu-dla-first-interrupted-v1/first-pickup-refusal-primary-v2.json`
has SHA-256 `40148ee4d183c0645e38a5d047698f9d186fb7d163103a81a8af8bad5550c664`.
The original primary is preserved. Strict wire report is `5a05bf6c...`, saved
record audit is `99ce3bf4...`, and clock/queue evidence is `70532fc4...`.
Raw captures and private inputs remain local.

A separate owner-launch guard now enforces a declared pickup budget and the
complete quiet-window bound before starting a prepared container. Actual
Docker controls passed for an expired launch, which remained unstarted, and
an admitted fixture, which exited and preserved its output normally. These
are harness controls only. Another native attempt must establish delivery
with the corrected response contract and a sufficiently early launch; Gate 8
remains open.
