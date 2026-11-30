# Cold INSTALL connection-budget interruption

A fresh-state graphical INSTALL passed the native CO line check and answer
supervision with status 00. The terminal entered its new isolated identity
through physical input and requested a normal full configuration download.
The host selected all 35 published records, with no partial schedule or code
job. Sixteen distinct records received application acknowledgements.

The qualification namespace relay then reached its default 300-second total
connection limit while data was flowing. Its receipt records `TimeoutError`,
31,223 host bytes, 1,064 terminal bytes and no observed EOF in either direction.
The host subsequently reported a missing fragment link acknowledgement for
MT131. The terminal displayed failure 24. No MT131 application rejection was
observed, and no table-content defect is established by this interruption.

The exchange, failed batch and partial writable state were preserved. Some
other saved bodies match native defaults; those matches do not establish
delivery of the unacknowledged records. Full INSTALL and separate warm service
remain open.

The relay already supports an explicit finite session budget. The corrected
bench selects that budget separately from native and controller limits,
preserving terminal and server reply timers and all published payloads.
Four POSIX socket tests pass for active-transfer expiry, a complete transfer
under a larger budget, reverse traffic after half-close and owned shutdown.
An earlier bind-mounted test run had a timing failure and is retained; the
passing POSIX run used byte-identical helper and test files without changing
assertions. The corrected full native workflow remains to be executed.

The primary local summary has SHA-256
`3de6de12a5a41e8cde7f424e141e0505fc2ce31117ceb22be7f9f99e0736ce0c`.
The passing socket-regression report has SHA-256
`016d40a7fda3d9fe1c3d4dd105364ed50392a3c87077b6c05a132c79936e201c`.
