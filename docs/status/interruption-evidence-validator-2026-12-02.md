# Interruption evidence validator

The offline evidence command now has an explicit interruption-recovery mode.
It checks a seed-bound intermediate flash snapshot against the pre-job image,
correlates both actual code-server summaries with the audited job sessions,
and requires reasons 1 then 2, packet-2 interruption after ACK1, the approved
block plan and no replacement MT94. The completed-transfer, NOR, separate
restart, version and receiver-service checks remain required.

The retained positive CLI control initially failed because its fixture used
the raw target image as the expected active image. The existing apply policy
also writes block CRC metadata. The fixture now uses that existing policy
and records the metadata program operation. Neither the apply policy nor
the validator assertions were weakened.

The two relevant Python test files pass 46 tests through MSYS2. They include
synthetic parser rejection cases and actual CLI success, missing-input and
failed-correlation controls. The original failed reports remain preserved.
These controls qualify the offline command only; they do not establish a
native interruption, retained retry, transfer or service result. Gate 8
remains open.
