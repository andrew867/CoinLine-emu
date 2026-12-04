# Criterion binding review correction, 4 December 2026

Independent review found that the backed-up-sector helper treated any nonempty
`acceptedIntermediateCriteria` value as sufficient approval. The four local
controls reproduced acceptance of unrelated lists, a string and an object,
with evidence hashes refreshed. The original implementation and those failed
controls remain preserved. The physical saved-state checks did not change.

The helper now requires the exact supported five intermediate criteria and
all eight remaining requirements. A distinct derived application uses schema
`coinline.firmware.criterion-application.v1`, identifier
`backed-up-erased-sector-v1`, an explicit no-new-decision flag, and the original
decision's SHA-256 and byte count. The independently supplied original file
must match its separate SHA-256 pin and the proof's parent bytes. Original
decision mode requires exact equality with that pinned original. A derived
record cannot use the original decision schema.

The original user decision was not edited or replaced. The earlier incorrectly
labelled derived record is preserved and now refuses qualification. The new
application binds the same saved intermediate, causal evidence, first primary,
criterion lists and operating authorization. Its proof contains the exact
original decision as a separate part. No new criterion decision, native run,
host request or saved-state change occurred.

All 149 focused tests pass, without failures or skips, including the original
four failures and forged or missing parents, rehashed substitutions, schema
confusion, altered requirements and legacy-loader refusal controls. The
actual intermediate assessment passes the unchanged 11 physical checks, while
retaining `original_intermediate_active_unchanged=false`.

The final saved-evidence CLI returned 0 with both qualification fields true.
Its report SHA-256 is
`fe317e127be91bd4bfe12864c531a020fb9ba489139dd5396719abd30b396ed0`;
the exact tested-source execution receipt is
`67d91aa838d767772ce4b066362a160cecd7882b4f0ff123230f7ee847310134`.
The distinct derived application is
`569931f997fa07e075952606e02bdfeec3ada4c166fcfefee13f0d93ebe61e99`,
and its 11-part proof is
`e8fbe9316ea884923898e69c94d5f8c0f82821fc2f050a8331ddfbdc65076419`.
The prior reports remain historical evidence, superseded for this approval
binding by the corrected assessment.

Re-review of the exact successor is required before a review verdict is
claimed. Separate lower-priority notes about prefix control limits, local
evidence paths and version-helper hardening remain recorded as followups;
they are not represented as fixes in this milestone. Runtime source and Linux
package identities, full retained UART equality, NOR, target configuration
and service requirements remain unchanged.
