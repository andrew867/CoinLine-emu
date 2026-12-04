# Criterion binding review correction, 4 December 2026

Independent review found that the backed-up-sector helper treated any nonempty
`acceptedIntermediateCriteria` value as sufficient approval. The four local
controls reproduced acceptance of unrelated lists, a string and an object,
with evidence hashes refreshed. The original implementation and those failed
controls remain preserved. The emulated saved-storage checks did not change.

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
actual intermediate assessment passes the unchanged 11 checks of emulated storage, while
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

The independent code reviewer closed B1 at commit `78e145f5` and returned
whole-PR scoped code GO with no blockers, combining the original range,
earlier base-range review and correction review. The reviewer separately
reported 149 focused and 178 firmware tests passing. Private native artifacts
were checked by the coordinator, rather than claimed as reviewer-verified.
Separate nonblocking notes about operating-receipt field validation, trusted
pin provenance, prefix control limits, local evidence paths and version-helper
hardening remain recorded as followups;
they are not represented as fixes in this milestone. Runtime source and Linux
package identities, full retained UART equality, NOR, target configuration
and service requirements remain unchanged.
The decision pin is recorded in the immutable coordinator receipt and final
CLI command. The helper checks the supplied bytes, pin and supported decision
semantics; it does not authenticate the human origin of that receipt. Code
GO does not authorize a merge or release.
