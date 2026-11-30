# Native assigned bank aliases, 30 November 2026

The emulator owner qualified all three intended bank aliases from the actual
state produced by the selected MT92 NCC delivery. Physical dialing reached
the authenticated service and real card-entry prompt for each alias in one
running emulator process. The short alias completed naturally. The first
call also completed member login, balance/history and ordinary exit.
All three returned to the service-ready idle display. No payment or transfer
was submitted and the ledger and operation set remained unchanged.

Runtime source `904ad4ac`, acceptance forwarding source `992178c7`, and
backend source `01ad8b27` remain distinct. The Linux headless run reported
99.99 percent speed over 229 emulated seconds, 14 checksum-valid native serial
frames totaling 1,421 bytes and 14 genuine terminal D1 acknowledgements.
Three media workers stopped cleanly. Packet rejection, timestamp errors,
overflow, concealment, starvation, missed worker deadlines, active-signal
PCM underruns and serial framing errors were zero. Independent service-side
kernel capture corroborated three dialogs, 917 downlink RTP packets and the
same 14 frames and genuine acknowledgements.

The private emulator-owner summary is
`build-auth-runs/coinline-emu-native-final-aliases-1710/native-final-alias-summary.json`,
SHA-256 `b5afa139fd9454844305fde1a15c9b5e759f64b8358be7e135f635dd43232e89`.
Independent wire-report SHA-256 is
`1600b87bb24b5c95b5c50507f766ff82e1bda0772d0d3d32059b00b6fcdf5b9f`.
Raw captures, screens, state and member receipts stay outside git.

This closes the assigned-alias slice. Ordinary paid/adjacent controls,
charged native MT53 settlement, ordinary Windows package GUI/audio,
interrupted DLA recovery, alternate INSTALL, regional cases and the exact
final release/input delivery remain open. This run did not enable a dedicated
guest-RDR trace and makes no physical-terminal claim.
