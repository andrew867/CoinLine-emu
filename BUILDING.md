# Build and package the emulator

The public repository builds Windows x64, Ubuntu Linux x64, and macOS Apple Silicon packages in GitHub Actions. See [CI and release](docs/ci-and-release.md) for artifact and source downloads. All three platforms support the local CO and SIP transport; Linux and macOS additionally use the system PortAudio microphone runtime, and Windows retains its bundled SIP runtime and existing microphone capture.

Before packaging from source, [assemble the original telephony controller model](tools/tp8048/). The CI workflow assembles this model and adds it to each package.

## Windows x64

The OEM Windows x64 package uses the MAME subtarget `coinline` and machine `cl_millennium`. Build it from an MSYS2 **MINGW64** shell. The existing bootstrap script prepares the compiler, build tools, and MAME checkout. Open the shell and change to the `coinline-emu` directory before running the commands below.

### Build a ZIP

```bash
/usr/bin/python tools/mingw64/build-portable.py
```

This builds the driver and prepares a ZIP in `build/dist/`, with its SHA-256 sidecar. Each invocation has a separate work directory and build log. It uses the MAME checkout under `third-party/mame`; pass `--mame-root` for a different prepared checkout. To package an existing Windows x64 CoinLine MAME binary, pass `--mame-exe /path/to/coinline-mame.exe`.

The package includes the launcher, front panel, telephony-processor image, card fixture, embedded Python, and central-office and SIP software. On the first build, the packager downloads pinned Windows Python and SIP wheels into `build/package-cache/` and checks their digests. Future builds can use that cache offline. It records the MAME base revision and hashes the packaged files.

The packager also compiles and includes `coinline-media-worker` using the
platform C++20 compiler. `CXX` may select a different compiler executable.
Direct ADSI routes select the bundled helper automatically; `--check` rejects
an incomplete package before starting a terminal.

## Linux x64 and macOS Apple Silicon

Use the MAME revision in `config/mame-pinned.ref`. On Ubuntu 24.04 install `build-essential`, `python3`, `python3-venv`, `libsdl2-dev`, `libsdl2-ttf-dev`, `libfontconfig1-dev`, `libxi-dev`, `libxinerama-dev`, and `libportaudio2`. On macOS 15 install Xcode Command Line Tools and the Homebrew `python`, `pkgconf`, `sdl3`, and `portaudio` packages. The capture driver uses PortAudio's public API header in the pinned MAME tree and loads the system library at runtime; native MAME speaker playback remains independent.

```bash
python3 tools/mingw64/build-portable.py --mame-root /path/to/mame
```

The build produces a `.tar.gz` package and a SHA-256 checksum. Use Python 3.11 or newer to build the packages. POSIX packages include a `setup-sip.sh` script and pinned requirements. Run the script from the extracted package to create its own `.venv`; both launchers then use that interpreter. No dependencies are installed globally or automatically by the launchers. Local CO mode remains available with system Python alone.

## Include your local ROM inputs

By default the ZIP leaves the terminal firmware and Voiceware files for the operator to add. To make a local, ready-to-launch copy, prepare a private input directory using these names and pass its path explicitly.

| File under the input directory | Size |
| --- | --- |
| `firmware/oem/flash.bin` | 256 KiB |
| `firmware/graphical/flash.bin` (optional) | 1 MiB |
| `roms/cl_millennium/voice_u16.bin` | 1 MiB |
| `roms/cl_millennium/voice_u26.bin` | 1 MiB |

```bash
/usr/bin/python tools/mingw64/build-portable.py --rom-input /path/to/local-roms
```

This variant has `-local-roms` in its archive name. Keep it private and use only ROM images you are authorized to use. The OEM profile starts with empty battery state. The package carries no credentials or terminal data from the build machine. On any platform, an optional service-only `--adsi-config /path/to/adsi-routes.ini` may be included in an explicitly local package; public artifacts contain only the example.

If the optional registered graphical image is present in the input layout,
the package includes it automatically; alternatively provide `--graphical-rom
<path-to-1MiB-image>`. The resulting dual-profile package includes both launchers,
each with separate saved state and INI defaults. Public CI packages include
the launchers and examples, not proprietary firmware or Voiceware images.

## Build the executable only

From PowerShell, the existing wrapper runs the compile inside MSYS2/MINGW64.

```powershell
.\tools\windows\build-mame-coinline.ps1
```

It places the binary at `build/bin/coinline-mame.exe`. See [toolchain setup](docs/building-on-windows-msys2.md), [runtime](RUNNING.md), and [tests](TESTING.md).
