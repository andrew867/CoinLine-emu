# Linux package interface for the Demo wrapper

This is the emulator interface contract. The Demo project owns its container,
browser display and clean-host deployment qualification. A headless package
boot does not establish interactive display, microphone, payment, banking or
download recovery acceptance.

## Runtime and entry points

The Linux archive targets Ubuntu 24.04 x64. Install these runtime packages:

```sh
apt-get install python3 python3-venv ca-certificates libsdl2-2.0-0 libsdl2-ttf-2.0-0 libgl1 \
  libfontconfig1 libxi6 libxinerama1 libportaudio2
```

Python 3.11 or newer is required. `setup-sip.sh` creates `.venv` in the package
and installs the shipped `requirements-sip.txt`: pyVoIP 1.6.8, pylibsrtp 1.0.0,
cffi 2.0.0 and pycparser 2.23; Python 3.13 or newer also uses audioop-lts 0.2.2.
The package launchers select that environment automatically. A local CO boot
without SIP or ADSI routes does not require the SIP environment.

The entry points are `start-oem.sh` and `start-graphical.sh`. `--check` validates
package files, registered firmware, selected voice inputs, fixtures and any
enabled SIP runtime before starting an emulator. Missing or invalid inputs
produce a nonzero exit. A successful check does not connect to a service.

`--headless --seconds N` selects no video or speaker backend and exits after
the positive number of emulated seconds. Interactive Linux uses SDL through
`--video auto`, `soft`, `opengl` or `bgfx`, with a functioning display server.
It starts a window with automatic frame skipping and unchanged terminal
clocks. The default host speaker buffer is 240 ms. PortAudio captures the
default microphone unless `[audio] capture_enabled = false`; no available
microphone means silent handset input. Browser audio forwarding belongs to
the Demo wrapper and requires its own actual call test.

The Linux archive includes `runtime-linux-x64.json`, sourced from
`config/runtime-linux-x64.json`. It records the supported distribution,
architecture, complete direct runtime package list, SIP setup interface,
launch modes and persistent directory for the Demo release intake.

[Recorded package checks](status/linux-package-runtime-2026-11-30.md) cover
Ubuntu startup, retained storage, external inputs and pinned SIP setup.
Headless container runs can log missing desktop-runtime or ALSA sequencer
diagnostics without failing startup. The wrapper must supply its own display
and audio session for interactive acceptance.

## Input and state mounts

Extract to a writable package directory. Program images and voice inputs can
remain in an external read-only mount:

```sh
./start-oem.sh --firmware /inputs/oem/flash.bin --rompath /inputs/roms --check
./start-graphical.sh --firmware /inputs/graphical/flash.bin \
  --rompath /inputs/roms --headless --seconds 18 --local
```

`--rompath` contains `cl_millennium/voice_u16.bin` and `voice_u26.bin`, each
1 MiB. The selected program must match the packaged firmware registry.
The package supplies the assembled 4 KiB controller and hardware fixtures.
Public archives do not contain private program, voice or terminal state.

Mount the chosen `coinline.ini`, `coinline-graphical.ini`, and optional shared
`adsi-routes.ini` at the package root. `[hardware] flash`, `flash1` and
`rompath` accept absolute paths; command-line input paths override them. The
shared ADSI file replaces only service route settings. It does not replace
the profile's carrier credentials or terminal data.

Persist the complete `data/` directory. Each profile has a session lock and
separate state. Most state directories include the selected hardware preset,
mapped program SHA-256 and display variant. Qualified initial storage must be
bound to the exact program and controller identity. Reusing an unrelated
`program_flash` can change the active program and is not an input-discovery
test. Preserve the complete verified initial-state manifest and all required
storage files. Use a new data mount to qualify a fresh installation separately.

Each run creates timestamped `emulator.log` and `central-office.log` files
below the selected state directory. A bounded launch succeeds only when MAME
exits successfully and the CO log confirms the line-jack connection. The
launcher has no HTTP readiness endpoint. `--seconds` provides a bounded clean
shutdown; process exit alone does not prove receiver service or stored state.
Unbounded container shutdown and child-process cleanup require explicit
qualification by the wrapper, including storage persistence.

## NCC and code-server forwarding

The emulator is the TCP client. It connects to a loopback listener in its own
network namespace after the guest dials the selected route. `[line] ncc_port`
defaults to 4000. The optional `code_server_number` and `code_server_port`
must both be supplied, with a distinct ten-digit alias and valid separate
port; they are disabled by default. They do not select a remote hostname.

The Demo wrapper therefore supplies independent local TCP forwards to the
backend NCC and code endpoints. Preserve exact bytes, order, backpressure,
half-close and real peer closure. Modem carrier follows the guest's training
sequence; a proxy must not synthesize carrier, NCC replies, XMODEM ACKs,
replacement MT94 assignments or reconnects inside an existing stream.

The backend's ordinary defaults are NCC TCP 4000 and a separately enabled
code listener on TCP 4001. Code jobs retain their independent payload
registration and approval. A clear frame must not be converted to immediate
EOF. The backend drains terminal clear for a bounded period, normally three
seconds. A broken TCP session is not transparently resumable. Let the guest
and backend perform their actual retry protocol; qualify disconnect and
retained recovery against the backend separately.

## SIP and application admission

The existing direct ADSI route selects exact numeric aliases and a private
IPv4 service endpoint, with PCMU and in-band DTMF. It skips registration.
By default it rejects authentication challenges. Optional `[adsi]` settings
`username` and `password_env` enable INVITE Digest using an inherited secret
environment variable. Both are required together; a missing or empty variable
fails preflight. The service configuration contains the variable name only.
See the [admission specification](../specs/adsi-private-service-auth.spec.md)
and [test plan](../test-plans/adsi-private-service-auth-tests.md).
The carrier profile supplies `[sip]`
registrar, registrar_port, username, password, dtmf_mode, local_port,
local_address, rtp_port and rtp_public_address. It supports registration and
INVITE Digest challenges. These are distinct paths with distinct current
media qualification.

The standard external banking service requires authenticated SIP admission
and a separate application card/PIN gate. The [native banking status](status/adsi-private-service-native-2026-11-30.md)
records the admitted-alias two-call and retained-restart qualification.
[Selected MT92 delivery](status/native-selected-route-download-2026-11-30.md)
is qualified separately; intended-alias calls and final package acceptance
remain open. Neither a successful REGISTER nor a standalone SIP test
qualifies native terminal navigation or banking. Preserve the gateway
admission policy when selecting and testing that path.
