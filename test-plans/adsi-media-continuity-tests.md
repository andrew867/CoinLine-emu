# ADSI media continuity tests

Use the [media specification](../specs/adsi-media-continuity.spec.md) as the
acceptance contract. Keep raw captures and terminal state in ignored local
run directories. Build and run Windows tests through MSYS2 MINGW64.

| Test | Required observation |
| --- | --- |
| Registered fixtures | Exact length, checksum and SHA for both welcome frames; deterministic PCM and sample counts |
| Line-jack priming | Three real packets required initially; all samples preserved; transient starvation resumes without a second full hold; full-frame starvation re-primes |
| RTP order | Reordering, duplicates, sequence wrap, timestamp discontinuity and finite queue bounds are exercised independently |
| Talkspurt restart | Observed contiguous sequence with marked future timestamp succeeds after drain; unmarked jump and queued-audio discard fail |
| Socket ownership | Real RTP and jack sockets carry every decoded sample unchanged; controls retain ordering; worker shutdown restores the signaling writer |
| Missing runtime | Harness rejects unavailable SIP imports before creating a run or launching the emulator |
| Native readiness | Actual idle screen, correct controller identity, receiver lift and return; no telephony-board error |
| Single connected call | Exact 211-byte welcome, native D1, News, Back, Exit, release, idle, bounded clean transport counters |
| Repetition | Ten consecutive connected calls with the same executable, worker, service-frame identity and settings |
| Windows scheduling | Worker reports Audio scheduling registration; media and control threads release registration at exit; CO and emulator use the same configured priority |
| Package | Worker included and selected by default on all supported platforms; socket test is not skipped in CI; extracted-package acceptance passes |
| Persistent package continuity | At least two complete calls in one launched emulator with ordinary window/audio settings and the same writable state; no baseline restore between calls |

## Commands

Configure a new build directory if no compatible CMake directory exists.
Never clean or delete an existing build or evidence tree.

```sh
cmake -S . -B build-media -DCMAKE_BUILD_TYPE=Release
cmake --build build-media --target coinline-media-worker test_rtp_playout test_line_jack_pcm
ctest --test-dir build-media --output-on-failure -R 'test_rtp_playout|test_line_jack_pcm'
COINLINE_MEDIA_WORKER_TEST="$PWD/build-media/coinline-media-worker.exe" \
  python -m pytest tools/line-jack/test_media_worker.py -q
python -m pytest tests/fixtures/test_adsi_pcm_fixture.py tests/fixtures/test_graphic_session_cli.py -q
```

Use the platform's executable suffix and a Python environment containing the
pinned portable SIP requirements. On POSIX, the helper has no `.exe` suffix.

For native calls, `graphic_session.py` accepts the registered graphical image,
complete installed state, assembled controller, settings, input actions and
worker as explicit local inputs. Keep their paths and credentials out of public
reports. Use the physical-input sequence News, Back, Exit only after the
welcome is accepted; a snapshot filename does not establish its contents.

Inspect native serial bytes and checksum, carrier and UART ordering, actual
screens, genuine transmitted tones, service outcomes and transport telemetry.
Compare the resulting frame SHA with the manifest. Do not qualify a run that
never reaches SIP, CAS/A, or the current worker.

`tools/acceptance/adsi_reliability_probe.py` takes a local JSON plan containing
`session_args` and five `expected_frame_sha256` values. It creates a fresh run
for each call, retains native reports and screenshot hashes, and stops on the
first failed call or changed input identity. Its aggregate report deliberately
requires a separate screen review. Local plans contain input and service paths
and remain outside commits.

For a coordinated host hold, pass a unique local `--stop-file` path to the
repetition runner. Creating that file lets the current bounded call finish,
then records `stopped_at_call_boundary=true` without launching another
emulator. A stopped series is incomplete. Use a fresh uninterrupted sequence
for the ten-call gate after resuming.
