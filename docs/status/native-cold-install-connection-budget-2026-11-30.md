# Cold INSTALL connection-budget correction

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
delivery of the unacknowledged records.

The relay already supports an explicit finite session budget. The corrected
bench selects that budget separately from native and controller limits,
preserving terminal and server reply timers and all published payloads.
Four POSIX socket tests pass for active-transfer expiry, a complete transfer
under a larger budget, reverse traffic after half-close and owned shutdown.
An earlier bind-mounted test run had a timing failure and is retained; the
passing POSIX run used byte-identical helper and test files without changing
assertions.

A subsequent blank-state run used explicit finite relay, native and controller
bounds. The full host batch completed with all 35 distinct application
acknowledgements, natural terminal clear and EOF. Every saved body, initialized
flag, type and CRC matched the published set. Native CO and answer checks
completed with status 00. The keypad workflow rendered key labels and advanced
on-hook; the unchanged synthetic magnetic fixture displayed data, and the
contact-card self-test reported Okay.

The coin test exposed missed timed deposit inputs, recorded as status 65.
Those failures remain preserved. A controller then admitted ordinary coin
inputs from the actual fresh calibration and escrow prompts, preserving the
original timeout. Coin/escrow completed with status 00. Cabinet closure and
ordinary test-card removal reached the receiver-service graphic and rotating
idle display. The saved installed markers match. The run exited normally,
averaging 97.74 percent over 1,628 emulated seconds.

A separate warm launch copied only that completed cold state into another
writable volume, leaving its source read-only and unchanged. It displayed
the receiver-service prompt, accepted receiver off-hook with the normal
deposit/card/dial prompt, and returned on-hook to receiver service. All 35
saved bodies/CRCs and installed markers remained valid. The warm run exited
normally, averaging 98.19 percent over 123 emulated seconds. It made no NCC
connection and used no dial, card, coin or financial input. These scoped cold
and warm acceptance items are verified; broader package and release gates
remain open.

The corrected cold primary has SHA-256
`5fb2b13fa4d5bb20f89a470b45df38452773ddf48a899bad8dc66e2928bf2d75`.
The saved 35-record audit has SHA-256
`d22cdebf6a296006c70c1ce35a8757b7d1d0133c89ff3451e3a80fc110fc23bc`.
The separate warm primary has SHA-256
`dcaeb96589c7bd63a9dd4811442f5a7787e95de2496da1189a362cf74dbbc80f`.
The combined acceptance receipt has SHA-256
`d1a78085612b495ed5870b2023e406bc845b291aae3e2c9d624d943c7f5c998d`.

The preserved interrupted-run primary has SHA-256
`3de6de12a5a41e8cde7f424e141e0505fc2ce31117ceb22be7f9f99e0736ce0c`.
The passing socket-regression report has SHA-256
`016d40a7fda3d9fe1c3d4dd105364ed50392a3c87077b6c05a132c79936e201c`.
