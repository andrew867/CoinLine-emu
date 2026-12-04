# Retained download stopped by its diagnostic budget

The actual retained run sent a CRC-valid reason-2 request for the approved
135 blocks on the same registered job. The host acknowledged 59 application
blocks before the trace-budget watcher requested an ordinary exit. Saved flash
blocks 0 through 58 exactly match the registered target, and all 32 retained
blocks still match the source. This is partial transfer evidence, not a final
image, recovery or service qualification.

The combined diagnostic budget was 320 MiB. Automatic VFD snapshot logging
grew to 226,203,410 bytes and consumed much of that allowance; the preserved
NOR trace is 103,217,429 bytes. The emulator exited normally with code 0,
while the wrapper returned 1 for the exceeded budget and incomplete code
connection. No OOM occurred. The complete retained socket/UART equality
requirement fails on this interrupted output and remains mandatory.

The first data-only logging draft used `--quiet --modem-trace`, but source
review found that quiet mode also omits the final CPU-register artifact used
for saved-state mapping. That unexecuted draft is superseded. A narrow outer
launcher instead selects the existing `COINLINE_VFD_SNAPSHOTS` path as
`/dev/null` for the native child only. It keeps boot tracing, final CPU and
display artifacts, raw modem bytes, wire and NOR capture. The outer launcher
bytes are bound separately from the unchanged emulator and original harness.
No firmware, serial timing, NOR behavior or acceptance check changes. The
first outer-launcher invocation failed before the emulator started because
the original harness's sibling module was absent from Python's search path.
Supplying the original script directory corrected that invocation. The
[separate source prerequisite](firmware-corrected-trial-source-2026-12-04.md)
has now exercised the capture selection and preserved its required outputs.
The corrected full retained transfer is still unrun. Normal target and
warm-service phases retain their separate boot and display evidence.

Both configured attempts are consumed. The actual partial files, original
failed trial and job history are preserved; no third attempt, rearm, reset or
restoration has run. A separate corrected qualification trial is being
prepared with the original first-interruption and same-new-job
reason-2 sequence. All 135 blocks, NOR/final image, retained blocks, target
configuration and scheduling, normal service, separate warm service and
Linux source/package pairing remain required.

Private evidence is under `build-dla-gate8-20261204/`:

| Report | SHA-256 |
| --- | --- |
| `retained-intake-v1.json` | `33a88b2eb8b2de632daf952e53703a5266c41dd6f3e78e78d1bd308714bc2b01` |
| `retained-failed-partial-state-v1.json` | `80ecd22c50421bf6f3425789a9ffc1b76337699c8fa79727570d3afb9acb6548` |
| `retained-result-v1.tar.gz` | `0fb55f466cbafb180e05bbd2c168616bdd66b4dcaf52f12cb53f16c0122e3a99` |
