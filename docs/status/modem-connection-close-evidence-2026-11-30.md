# Modem connection close evidence

Bounded modem summaries now record `open_cause` and `close_cause` alongside
the existing connection number, route, byte counts and SHA-256 values.
Connection numbers remain monotonic for the model lifetime, including guest
resets that append to the same trace. A new process still has its own trace
and connection sequence; the run identity remains part of correlation.

Close causes distinguish relay release, peer EOF, socket send/receive errors,
model reset and model shutdown. The fields observe the existing socket-close
paths. They add no protocol bytes or changes to modem training, carrier-loss
handling, UART gating or target state.

An actual TCP control reproduced the missing-cause failure. After adding the
causes, the same control exposed connection-number reuse across reset. The
corrected control passes transparent bidirectional bytes and hashes, peer EOF
with carrier loss, no reconnect on the same dial, a subsequent connection,
and exactly one correctly identified summary for each closed connection.
Related ordinary NCC and SSI controls also pass, three tests in total.

These are component results. Registered-job packet-2 interruption, retained
reason-2 recovery, exact flash apply, target restart and receiver service
remain required before DLA recovery acceptance.

The separately executed [source baseline](dla-source-baseline-2026-11-30.md)
also records the new fields on an actual ordinary NCC connection. Its
normal relay release does not replace the required interrupted code-server
peer-close evidence.
