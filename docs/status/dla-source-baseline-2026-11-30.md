# DLA source baseline

The source baseline passed an isolated native boot, ordinary NCC exchange,
receiver cycle and saved-state review. This qualifies the source starting
point for the interruption test. Registered-job interruption and retained
recovery remain open.

The executed Linux package came from commit
`ca2b4e26af681cd91f45f3c6be37a6864ebddbba`. Its archive SHA-256 is
`6b238cc82c2367028b4826cedc65844be3b938ad75e6a15f2cde27613b87acee`.
All 65 manifest entries and all 856 tracked files in its matching source
archive were checked. The executed native binary is
`d6ede62f1546d10b28f91fc0a136dce0974358a4fdc4bd07fb5cf601e0ceac77`.
Windows and macOS coverage is archive-integrity-only; those checks do not
establish native execution, local GUI or audio acceptance.

The native run started at 23:45:16.260005573 UTC on 30 November 2026 and
stopped normally at 23:50:04.203190562 UTC. The terminal initially displayed
the receiver-lift prompt and later completed an ordinary NCC exchange.
The host recorded the actual registered source identity and version,
terminal clear, and normal session closure. No table batch, MT94 schedule
or code job was created.

The independent loopback forward and emulator summary agree on 3,396
terminal bytes and 169 host bytes. All 169 host bytes reached the guest
UART with the same SHA-256, without truncation. The native summary records
`tcp_connected` and `relay_release` for this ordinary NCC connection.
This does not establish the peer-close path required by the interrupted
code-server test.

After that exchange, ordinary emulated receiver inputs changed the native
display from the receiver-lift prompt to the customer interaction prompt
and back. The emulator owner inspected all three saved screenshots. A partial
live-text sample preceding the off-hook screenshot remains in the raw evidence;
the complete screenshot provides the display evidence.

All 36 initialized configuration bodies retained their expected types,
lengths, SHA-256 values and stored CRCs. The active source image and its
original persistent seed binding remained unchanged. The original input
files also remained unchanged. A proposed additional Craft sequence was
never dispatched; the final action file contains only the automatic
receiver sequence, snapshots and normal exit.

The measured average speed was 83.61% over 238 emulated seconds. A 100%
speed claim is not made.

The scoped primary report has SHA-256
`764b51cdb557484c1db3ce91626493cddeb50d0692ef7a1678582f7a01f00733`.
The saved configuration audit is
`6845cd72b1e31e15f005e17a64cff6cb26d27547db84d8bc96a38c2f669484d2`.
The independent host-contact receipt is
`0e84ce3591b65da55684fb90afa5f14fce6191fb9eb2aa20361bfa6e4618b506`.
Raw state, inputs and captures remain private and uncommitted.

The next gate still requires one normal MT94 delivery, actual reason-1
packet-2 interruption, an unchanged intermediate active image, retained
reason-2 recovery without another MT94, complete approved transfer and NOR
apply, target identity and configuration, and separate warm receiver service.
