# Release and private local-package runbook

**Internal procedure, not for redistribution.** This runbook records the
process used for `v0.1.0` and its matching private local-ROM package. Commands
assume the repository root is the current directory.

## Non-negotiable boundaries

- Build and test on Windows from MSYS2 MINGW64.
- Use a clean worktree at the exact release commit. Do not build a release from
  the main development tree when it has uncommitted work.
- Never delete or clean existing build, run, or evidence directories to fix a
  build. Create a new worktree or build directory.
- Public release assets must not contain local firmware, voice ROMs, configured
  routes, credentials, battery state, or persistent flash state.
- A `-local-roms` archive is private. Never upload it to GitHub or commit it.
- A successful compile is not release qualification. Verify the archive,
  internal manifest, launcher inputs, runtime imports, driver catalogue, and
  bounded package boots.

## 1. Establish the release commit

Fetch GitHub `main`, then prove the proposed tag commit is the intended merge:

```bash
git fetch https://github.com/andrew867/CoinLine-emu.git main
git show --no-patch --format=fuller FETCH_HEAD
git status --short
```

Create and push an annotated tag only after the target commit and CI state are
verified:

```bash
git tag -a vX.Y.Z <release-commit> -m "CoinLine Emulator vX.Y.Z"
git push git@github.com:andrew867/CoinLine-emu.git vX.Y.Z
```

The `v*` tag starts `.github/workflows/native-release.yml`. The release is not
finished until the controller, native Windows, native Linux, native macOS,
host-media, and publish jobs all pass.

```bash
gh run list --repo andrew867/CoinLine-emu --workflow native-release.yml --limit 5
gh release view vX.Y.Z --repo andrew867/CoinLine-emu
```

Expected public assets are three native packages, three matching checksum
sidecars, the source archive, and its checksum sidecar.

## 2. Retain the exact public Windows package locally

Download both the Windows ZIP and its checksum into a versioned directory.
Keep the original asset filename because its timestamp is part of the release
identity.

```bash
mkdir -p dist/vX.Y.Z
gh release download vX.Y.Z --repo andrew867/CoinLine-emu \
  --pattern 'CoinLine-Emulator-OEM-Windows-x64-*.zip' \
  --pattern 'CoinLine-Emulator-OEM-Windows-x64-*.zip.sha256' \
  --dir dist/vX.Y.Z
cd dist/vX.Y.Z
sha256sum --check CoinLine-Emulator-OEM-Windows-x64-*.zip.sha256
unzip -t CoinLine-Emulator-OEM-Windows-x64-*.zip
cd ../..
```

Also copy the exact ZIP and sidecar into `build/dist/`. Keep the versioned
`dist/vX.Y.Z/` pair as the unambiguous download record.

## 3. Prepare private inputs

Use this stable, ignored directory layout:

```text
build/package-inputs/local-release/
  adsi-routes.ini
  firmware/oem/flash.bin
  firmware/graphical/flash.bin
  roms/cl_millennium/voice_u16.bin
  roms/cl_millennium/voice_u26.bin
```

Required sizes are 256 KiB for OEM flash and 1 MiB for each graphical or voice
image. The graphical image is optional, but when present it must match a
registered 11-line entry in `fixtures/firmware/firmware-hashes.json`.

As of the `v0.1.0` build, the already validated private inputs remain at
`build/dist/ci-pr38-2fdc743/local-inputs/`. Copy them once to the neutral path
above. Do not change bytes merely to satisfy packaging validation.

Assemble the telephony controller model in the clean release worktree:

```bash
/usr/bin/python tools/tp8048/build_tp_rom.py
```

The output must be `firmware/tp_pcd3349a_behavioural.rom`, exactly 4096 bytes.
Do not use the placeholder option for an acceptance or distribution package.

## 4. Reuse the exact released emulator executable

Extract the verified public ZIP into a new versioned directory:

```bash
mkdir -p build/dist/vX.Y.Z-public-extracted
unzip -n dist/vX.Y.Z/CoinLine-Emulator-OEM-Windows-x64-<timestamp>.zip \
  -d build/dist/vX.Y.Z-public-extracted
```

Build the private package from the release source worktree while reusing that
exact executable:

```bash
/usr/bin/python tools/mingw64/build-portable.py \
  --mame-root third-party/mame \
  --mame-exe "build/dist/vX.Y.Z-public-extracted/CoinLine Emulator/bin/coinline-mame.exe" \
  --media-worker-exe "build/dist/vX.Y.Z-public-extracted/CoinLine Emulator/bin/coinline-media-worker.exe" \
  --rom-input build/package-inputs/local-release \
  --adsi-config build/package-inputs/local-release/adsi-routes.ini \
  --cache build/package-cache \
  --output build/dist
```

When the clean worktree and retained inputs are in different directories, pass
their explicit MSYS paths. Do not copy source changes into the release
worktree. The output name must include `Dual` when the registered graphical
image is present and must include `-local-roms` whenever private ROM inputs are
included.

## 5. Verify the private package

Set variables to the newly created archive and work directory:

```bash
LOCAL_ZIP=build/dist/CoinLine-Emulator-Dual-Windows-x64-<timestamp>-local-roms.zip
LOCAL_WORK=${LOCAL_ZIP%.zip}-work/'CoinLine Emulator'
```

Verify the outer checksum, compressed data, and every internal file:

```bash
sha256sum --check "$LOCAL_ZIP.sha256"
unzip -t "$LOCAL_ZIP"
cd "$LOCAL_WORK"
sha256sum --check SHA256SUMS.txt
```

Verify metadata and executable identity:

```bash
sed -n '1,8p' Package.txt
sha256sum bin/coinline-mame.exe
bin/coinline-mame.exe -listfull cl_millennium
runtime/python.exe -c 'import pyVoIP.RTP, pyVoIP.VoIP, pylibsrtp'
```

`Package.txt` must report all three of these as `yes` for the established local
dual-profile package:

- Local ROM inputs included
- Graphical ROM included
- Local shared ADSI service configuration included

Run input validation and bounded real package boots:

```bash
runtime/python.exe app/launch.py oem --check --adsi
runtime/python.exe app/launch.py graphical --check --adsi
runtime/python.exe app/launch.py oem --headless --seconds 2 --local
runtime/python.exe app/launch.py graphical --headless --seconds 2 --local
```

Both processes must exit with code zero. Inspect the two new run directories
for fatal errors, unhandled exceptions, and tracebacks. Confirm no
`coinline-mame` process remains.

Finally, compare every packaged private input byte-for-byte with its source and
compare both `bin/coinline-mame.exe` and `bin/coinline-media-worker.exe` with
the binaries extracted from the public release. Reuse both inputs explicitly;
rebuilding the helper with another toolchain does not establish byte identity.
A matching archive checksum alone does not prove these relationships.

## 6. Handoff checklist

- Record tag, release commit, workflow run, public asset names, and hashes in
  `current-development-handoff.md`.
- Record the private local-ROM ZIP name and SHA-256 there.
- Confirm `gh release view` lists no `-local-roms` asset.
- Keep private inputs, work directories, saved state, and raw logs ignored.
- Commit only source or documentation changes. Generated distribution archives
  remain local.
