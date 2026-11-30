# Linux package startup and runtime checks

The extracted x86-64 package completed an OEM bounded boot and two graphical
retained-state starts on Ubuntu 24.04.5 LTS. Each command returned zero and
reported 100.00 percent emulation speed. The CO connected to the line jack;
the graphical runs loaded existing program flash and battery storage. The
persisted program-flash hash remained equal to the starting hash. External
program and voice inputs were mounted read-only and remained unchanged.

The checks used `start-oem.sh --check --local`,
`start-graphical.sh --check --local`, and each launcher's
`--headless --seconds 18 --local` mode. Complete starting storage was copied
once before the first graphical start and retained for the second start.

The original documented Ubuntu dependencies reproduced a loader failure for
`libGL.so.1`. Installing `libgl1` allowed the same executable to start. The
package instructions now include it. `runtime-linux-x64.json` records the
supported distribution, architecture, runtime packages and launch interfaces.
The full declared package list was checked against the installed inventory.

A separate archive built from a Windows checkout reproduced a CRLF failure
in `setup-sip.sh`. The packager now emits LF for this POSIX script. A newly
built and freshly extracted archive completed the unchanged setup command,
installed the pinned SIP requirements and passed both profile preflights with
an enabled private ADSI route. Fourteen portable-profile tests also passed.
Private packages can reuse the exact public emulator and native media worker;
both binary hashes were verified against the selected public package.

The corrected local Linux archive has SHA-256
`84d0db8b53fc01b784d77a1b33dedaed03051b8ef609d5f27ff5fab81d022e9d`.
Its runtime manifest has SHA-256
`230cfab3ae76f5f8d2c1fb0f31e40cb2db28b2a372fe1da9465761651ef978d5`.
The local qualification summary has SHA-256
`c34d1eba194b2596b40b5a76e3a4336292665dd26b4c3d84ee475d05452447de`.
Archive and complete internal manifests passed. These are candidate checks,
not a published release identity.

The headless container logged missing desktop-runtime and ALSA sequencer
diagnostics while returning zero. It supplied no display, speaker or capture
device. Interactive Linux display/audio, native Linux service navigation,
fresh graphical INSTALL, authenticated native banking and the Demo wrapper
remain separate acceptance gates. No SIP call is inferred from setup or
preflight success.
