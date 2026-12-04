# External modem transport work

Tracking references: **EMU-SIP-001** and **EMU-SERIAL-001**, coordinated with
the host owner's **NCC-SIP-001** and **NCC-SERIAL-001**. The existing Gate 8
qualification and its draft remain a separate frozen result. New transports
inherit no modem, hardware, package or application qualification from it.

The current manager path carries raw NCC bytes over TCP. Handset SIP audio
is a separate line-jack path; its fixed-frame lab probe is not a general
manager-data transport. The optional external-modem boundary carries dial,
carrier and failure events separately from UART bytes. Its process adapters
terminate either a SIP/G.711/minimodem FSK call or a configured serial AT
modem. The host NCC listener receives only its existing raw byte protocol.

The existing host serial answering service and SIP modem services are
counterparts, not mechanisms to duplicate in the emulator repository. An
actual enabled endpoint and serial device remain execution prerequisites.

| Criterion | Current state | Required evidence |
| --- | --- | --- |
| Default raw TCP behavior | Standalone regressions passed | Existing NCC, SSI and code-server controls |
| Explicit transport configuration | Local checks passed | Valid selection, fail-closed invalid/missing settings, no implicit fallback |
| Local control/data boundary | Standalone socket and process checks passed | Fragmented frames, exact binary bytes, carrier gating, bounded queues and malformed-frame refusal |
| Serial AT path | Implemented, PTY-qualified, hardware unrun | Configured device, 8N1/baud, CONNECT and carrier, binary transparency, timeout/failure, DTR hangup and cleanup |
| Serial PTY workflow | Actual Linux exchange passed | Exact binary data after CONNECT, busy/no-answer/error, next dial, termios restoration, owned process and descriptor cleanup |
| Physical serial modem | Unrun, device/peer not bound | Actual device identity, line controls, peer call, NCC framing and durable close |
| SIP/G.711 path | Local UDP fixture and real software-modem call passed | INVITE/answer/ACK, negotiated media endpoint, actual FSK binary exchange, local/remote BYE, CANCEL, carrier/timeout and RTP-gap controls |
| Minimodem process path | Actual minimodem 0.24 loopback passed | Tool identity, AU streaming, complete binary equality through PCMU and PCMA and bounded child cleanup |
| FSK versus DPSK boundary | Explicit | Bell 202/minimodem evidence does not establish Bell 212A DPSK interoperability |
| Actual host integration | Unrun, endpoint not bound | Native bytes and CRC-valid frames joined to the configured host session and closure |
| Launcher/package integration | Actual packaged-source PTY process passed, new native package pending | Explicit optional dependencies, process lifecycle, package input checks; rebuilt native executable and complete package still required |
| Resource admission | Not reserved | Fresh owner handoff before shared runtime; source work does not reserve a runtime slot |

Implementation proceeds in isolated milestones: boundary and adapter controls,
configured launcher integration, then actual transport and host workflows.
Every report identifies whether its peer is a fixture, PTY, software modem,
emulated terminal or physical modem. A component pass does not close the
connected or physical acceptance rows.

## Selection and dependencies

In either portable profile configuration, `[modem]` selects the manager data
transport independently of handset `[sip]` calling:

```ini
[modem]
mode = sip-minimodem
config = modem/sip-minimodem.json
```

The default `mode = tcp` retains the existing data path. External modes require
a JSON configuration whose `backend` matches the selected mode. Copy and edit
the corresponding `modem/*.example.json`; its loopback peer, example dial
destination and serial device are placeholders, not discovered endpoints.
The examples are disabled until selected. Unknown keys, unsupported modes,
missing devices/tools and inconsistent carrier policies fail before dialing.

The serial backend uses Linux termios or the pinned pyserial native implementation
on Windows/macOS. It requires the explicitly configured COM or `/dev` serial
device, exclusive ownership and functioning modem line controls. It sets raw
8N1 at the declared baud, issues the declared
AT initialization and dial commands, waits for an exact verbose CONNECT result
and actual DCD, then carries binary data without parsing payload text as AT
results. The final `AT&C1&D2` policy is enforced even with custom initialization.
Stale input is flushed before the new AT dialog; buffered received bytes are
delivered before carrier-loss EOF, and accepted output is drained before normal
hangup. DTR and RTS are dropped on close, Linux termios is restored and the
exclusive descriptor is released. `connect-result-fixture` is permitted only with explicit
`fixture_pty: true` and an actual PTY; it provides no hardware DCD evidence.

The SIP backend requires POSIX FIFOs and an installed `minimodem` executable.
It supports one directly configured IPv4 UDP SIP peer, G.711 PCMU or PCMA,
8 kHz mono audio and 160-sample packets. Its current contract does not include
registrar authentication, SIP proxies, route sets or SRTP. The existing host
SIP modem service is the intended counterpart; source defaults do not establish
an enabled peer. Received 1,200 Hz mark energy gates the initial software carrier,
separately from SIP answer. Retention distinguishes actual minimodem frame-sync
loss from a physical carrier assertion. The tool can report no decoded frames
during ordinary steady-mark idle. Only three fresh mark frames permit that
idle condition; child failure or unlocked non-mark activity still fails closed,
the latter within the existing ten-frame media-loss bound. This is not
continuous FSK lock or hardware training.
Seeded broadband-noise controls exercise initial carrier refusal over real
RTP/PCMU and actual minimodem decoder loss after valid data through both codecs.
The media-energy observer remains active on that noise after mark acquisition;
decoder loss is a separate guard. These chosen-waveform checks do not establish
arbitrary noisy-line behavior or physical modem training.

The external tool's transmitter uses 48 kHz audio before decimation to the
8 kHz media clock. This gives an exact number of samples per 1,200-bit/s bit.
The original 8 kHz transmitter failed the complete binary sequence; the
corrected path passed that sequence through both G.711 codecs. The receiver
runs at 8 kHz. This is Bell 202 FSK software-modem evidence. It does not qualify
Bell 212A DPSK training or interoperability. See the
[upstream minimodem documentation](https://github.com/kamalmostafa/minimodem)
for the supported FSK modes.

The launcher starts the selected helper, verifies its loopback readiness,
passes the ephemeral control port to the emulator and monitors both processes.
It stops the owned helper on emulator exit and stops the emulator if its helper
dies. Call journals contain directional byte counts and SHA-256 values; raw
destination values are excluded. A call report does not award qualification.

Use the packaged **Data Modem Settings** shortcut, `configure-modem.sh`, or
`start-oem.sh --configure-modem` to open the local settings screen. The screen
belongs to the emulator's data-process host. Its passive native discovery lists
Windows COM ports, Linux serial and USB serial devices, or macOS `/dev/cu.*`
devices using the operating system's catalog. It never guesses a numbered list
or enumerates a remote host from the browser. A saved disconnected selection
remains visible; it is not replaced automatically.

Save writes the actual serial device, baud, flow control, destinations,
initialization and finite deadlines into the profile's existing JSON/INI
configuration. These are the same settings consumed by the data adapter.
The profile must be stopped before save or the optional selected-port access
check. Changes apply at the next launch; a live modem is never silently changed.
Refresh opens no device. The optional access check briefly opens only the chosen
device and sends no bytes; the screen explains the control-line implications.
Missing, permission, busy/access-denied and other errors are explicit. Windows
can report access denied for an occupied port, so that result does not pretend
to distinguish ownership from permissions. Recent call status comes from the
actual profile call journal, without exposing its payload.

Windows packages include pyserial 3.5. POSIX packages provide `setup-modem.sh`
and its hash-pinned requirement file. The call deadline defaults to 7,200 seconds
and is configurable within the finite limit. Write limits detect a stall rather
than imposing a two-second total transfer budget. Adapter/tool children receive
a minimal environment that excludes unrelated SIP and service credentials.

## Reproducible checks and remaining acceptance

The native component target is `test_modem_external_bridge`; its existing
regression companions are `test_modem_ncc_tcp`, `test_modem_code_server` and
`test_modem_ssi`. These use the actual standalone modem model and sockets,
without booting an emulated terminal.

On Linux, with an explicit installed tool:

```sh
COINLINE_TEST_MINIMODEM="$(command -v minimodem)" \
  python3 -m unittest discover -s tests -p 'test_external_modem*.py' -v
python3 -m pytest -q tests/fixtures/test_modem_launcher.py \
  tests/fixtures/test_portable_profiles.py \
  tests/fixtures/test_external_card_profile.py \
  tests/fixtures/test_voice_credential_environment.py
```

Without the explicit tool variable, the real minimodem tests are marked skipped,
not passed. PTY tests require Linux. The SIP lifecycle fixture identifies its
fake modem separately from the actual two-process software-modem call.

The remaining connected workflow must bind a rebuilt native executable and
package to the selected configuration, boot the declared saved input, and join
actual UART byte hashes and CRC-valid NCC frames to the configured host session,
including durable close and a subsequent genuine dial. Physical serial acceptance
also requires a declared modem/device and peer, observed DCD/control lines,
carrier loss, timeout/hangup/reconnect and exact application bytes. Neither
workflow has been run for this feature. Shared runtime is admitted only after
the current owner releases it; no Gate 8 state or evidence is reused as a
transport result.
