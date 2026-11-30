# Native paid-route credential failure, 30 November 2026

The emulator owner ran one synthetic magnetic-card attempt from the
NCC-installed payment configuration. The terminal accepted the card and
issued genuine rate and authorization requests. The host returned a
three-cent, sixty-second rate and approved one authorization. The terminal
then outpulsed the exact configured voice alias.

The local voice route failed before SIP answer with a ValueError. Independent
gateway capture contained no SIP or RTP packets. The emulator owner replaced
the receiver normally, reviewed the failure and idle screens, and exited.
The run reported 100.00 percent over 98 emulated seconds. There is no answered
call, positive call-detail upload or capture qualification from this attempt.

The configured password reference used a COINLINE-prefixed environment name.
Both the portable launcher and native acceptance launcher filtered inherited
COINLINE variables before starting their child processes. This also removed
the explicitly selected credential. Previous private-route qualification used
a different prefix and therefore did not expose this failure.

Both paths now restore only the credentials explicitly referenced by selected
local voice routes after filtering and runtime setup. Missing or empty
credentials fail before child startup. Credential references cannot replace
generated runtime settings. Portable input preflight also checks the filtered
credential environment. No service admission rule, tariff, table or native
clock was changed.

The fixture suite passed 112 cases with one existing platform-specific skip.
A regression launches an actual child process and verifies that the selected
credential survives, an unrelated inherited password remains absent, and the
selected hardware setting stays intact. These tests qualify environment
propagation, not native payment. Corrected package and native workflow
qualification remain required.

The host owner separately reconciled the unsuccessful authorization through
the released void semantics, preserving its audit identity and ledger.
Failed-operation fault controls were retained inactive. The actual failed
call records, if any, must be drained through the ordinary native path before
a new payment attempt; no additional charge is inferred from the quotation.
