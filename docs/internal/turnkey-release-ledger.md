# Turnkey emulator release ledger

Internal continuity record, not for redistribution. Updated 30 November 2026.

CoinLine-demo coordinates the release. The CoinLine-emu owner alone runs the
emulator, acceptance benches, packaging, and release publication. Backend and
ADSI agents supply their own service changes and evidence.

## Required acceptance

| Requirement | State | Evidence or next action |
| --- | --- | --- |
| P2 terminal-ready starting state | Verified input set | Source flash `11280055...`; controller assembled from current source is `f9a49a1e...`; copied state is `build-alpha-demo-runs/native-adsi-baseline/20261130T012745.794757Z/nvram` |
| P2 current worker receives complete 211-byte welcome | Single-call verified | `owner-remote-latency480/20261130T095626.069117Z` and `owner-mmcss480/call-01/20261130T100735.788215Z` contain five exact native UART frames, genuine D1 responses and independent wire confirmation |
| P2 genuine acknowledgements and News, Back, Exit | Transport verified, screen review open | Five D1 responses and standalone selections 1, 0, 0; idle returns. Some Back screenshot characters are partially drawn and still need diagnosis |
| P2 repeated reliability | Open; paused for host reboot | `owner-reliability480` failed call 2; `owner-reliability-mmcss480` passed five and failed call 6. Post-update `owner-post-update-series-bus` has four validated passes and a fifth completed raw run, interrupted by the user hold before call 6 |
| P2 turnkey media worker packaging | Implemented, qualification open | Packager builds and includes the worker, launcher selects it for direct PCMU, CI requires its socket test; extracted-package and native matrix validation remain |
| P3 paid-call boundary | Backend dependency | Backend agent has not yet delivered a valid payment-selection contract for the native charged-call bench |
| External card-profile seam | Backend dependency | Consume a versioned backend definition; application classification metadata is not a physical account-number or track profile |
| Linux extracted package and external inputs | Open | Actual package startup, firmware/config discovery, writable saved state and restart |
| DLA recovery | Open | PR42 is the evidence validator only; two live code-server sessions, retained retry and final service still required |
| Alternate INSTALL and regional cases | Open | No new closure evidence |
| Focused commits and PRs | In progress | PR42 and PR43 exist; P2 changes require verified milestone commits and their own PR |
| Native release matrix | Open | Exact candidate commit, Windows/Linux/macOS packages and matching sources |
| Public and private local ZIPs | Open | Archive and complete manifest checks, runtime imports, both package profile boots, matching executable and private-input hashes |

## Reproduction inputs and rejected runs

- The root-level controller image `8f0a96ec...` is stale for this bench. It
  caused a telephony-board failure before an InfoLine call. The source-built
  model `f9a49a1e...` restores terminal readiness.
- The system Python interpreter lacked the SIP dependencies. The ignored
  `build-demo-runtime` environment contains the pinned portable requirements.
  The harness now checks these imports before creating a run.
- `owner-live-worker/20261130T091937.693230Z` ran at 99.92 percent average
  speed but failed media acceptance: 1,299 timestamp rejections, no complete
  terminal handshake.
- `owner-rtp-boundary-diagnostic/20261130T092312.016808Z` recorded sequence
  35466 at timestamp 1760, followed by sequence 35467 at timestamp 4640 with
  marker 1. The old permanent sequence-to-timestamp anchor rejected this
  marked talkspurt and subsequent packets.
- The correction re-anchors a marked future talkspurt only after the prior
  queue drains. Unmarked jumps and jumps that would discard queued audio
  remain errors. The observed timestamp transition is covered by the native
  regression. The native RTP test and the real socket worker test pass.
- `owner-single-clock640/20261130T093511.040642Z` ran at 99.96 percent
  speed. CONNECT and its D1 passed. The worker forwarded all 131 packets with
  zero rejected packets, concealment, starvation, overflow or missed
  deadlines. A measured 173 ms ingress gap interrupted the welcome waveform
  inside the native receive path. The generated native report is false.
- The existing remote service comparison uses the same 211-byte frame but
  an older application without the local candidate's 20 ms PCM postroll.
  Its CONNECT response missed the service deadline. It is not a current
  service-candidate acceptance run. ADSI support is investigating an isolated
  remote comparison with matching application behavior.
- Current component results: 56 Python tests and four subtests passed;
  standard-library discovery passed 35 cases including the native worker
  socket test; telephony CTest passed 31 cases with one capture-dependent
  case skipped.

Raw captures, complete saved state, runtime environments, generated controller
images, and distribution archives remain in ignored local build directories.

## Current diagnostic and release inputs

- Native three-packet candidate executable SHA-256:
  `fc73482acf77ef8b23b7279a8d2c97ba4a3b0a86a48df1ad3b0ed143235ce489`.
  The earlier extracted smoke package contains the four-packet executable,
  so it cannot be promoted as the selected three-packet release package.
- `owner-reliability480/call-02` received only CONNECT. It recorded an active
  CAS underrun and one missed worker deadline. The remote kernel capture
  showed clean 20 ms source pacing; its D packets arrived after BYE. The
  first series is failed, regardless of its first successful call.
- The native worker now registers both media and control threads with Windows
  Audio scheduling. `owner-mmcss480` completed all five native frames with
  zero active underruns, framing errors, rejected packets, concealment,
  overflow, starvation or missed deadlines. Average emulation speed was
  recorded in its native report. One diagnostic pass does not close P2.
- The acceptance harness previously changed only the emulator's priority.
  It now applies the same setting to the CO, matching the portable launcher.
  Each new run records settings and physical-input action hashes as well as
  executable, worker, controller, firmware and initial storage hashes.
- P2 implementation PR44 remains draft. Package checksum fix `fd2fbe0e`
  emits LF-only manifests, and overlay fix `535e9132` preserves unchanged
  source timestamps for incremental MAME builds.
- Linux PR artifact `coinline-linux-x64`, workflow run `46393563207`, is
  downloaded under `build-linux-smoke-6f9e`. It is supporting package evidence
  for commit `6f9e7674`, not a final three-packet candidate release.
- Backend seed PR226 is reported ready at `4339ed946c13d8121aff000ca356fab59b2f8c47`.
  Genuine payment selection and a complete versioned physical card profile
  remain backend dependencies. Demo owns scheduling those interfaces.

## Reboot continuity, 30 November 2026 at 13:02 UTC

- Windows event logs record an update-requested restart at 10:23:59 UTC and
  boot at 10:24:38 UTC. The earlier failed call 6 ended before that restart;
  a causal attribution to the restart is not established.
- Current committed branch head before this handoff was `4539536c`. All
  Windows, Linux, macOS, host-media, fixture and CTest PR44 checks passed in
  workflow run `46397941911`. No new release or tag was created.
- `owner-bus-diagnostic/call-01/20261130T102148.312515Z` completed the native
  five-frame dialogue at 99.98 percent. Its actual guest RDR reads consumed
  all 620 injected bytes in order, combined SHA-256
  `b73745ffd331b51e5c7212df6c0122081ae7457496d0837e55d78b8df8faf6f2`,
  with no UART error status. Replaying observed display writes matched all
  four final display pages.
- The first post-update call at `owner-post-update-series-bus/call-01/20261130T125530.585634Z`
  also verified 620 actual guest reads. Calls 1 through 4 have passing
  `native-evidence.json` reports including guest-consumption checks. Call 5
  at `20261130T130037.752905Z` finished normally at 99.99 percent, but its
  aggregate validator did not run because the series launcher was stopped.
  Validate its preserved raw evidence on resumption; do not count it as a
  verified pass before doing so. No call 6 directory exists.
- Intermediate display memory replayed from the first post-update call and
  the earlier complete-looking diagnostic was identical for welcome, News
  and Back. Some native PNGs still show partial characters. Compare actual
  PNG pixels and render/snapshot timing before changing hardware semantics.
  This remains an open screen gate.
- The optional `--adsi-bus-trace` stores bounded UART-read and display-write
  records in memory until stop. Each read records the previous RDR shadow;
  the next read and final state close the actual consumption sequence.
  Its validator rejects missing final state, capture overflow, wrong bytes,
  missing reads and UART error flags. Five focused CLI/evidence tests passed.
- At 13:01 UTC Demo relayed the user's host-problem/reboot hold. Only owned
  series launcher PID 22152 and filtered capture PID 6236 were stopped.
  The fifth bounded emulator call finished cleanly. At 13:01:59 UTC none of
  its emulator, media-worker or bench Python processes remained. No debugger
  was opened or attached; every native invocation used `-nodebug`.
- Local filtered captures are in `owner-post-update-capture/`. Numeric capture
  interface indexes changed after reboot. `host.pcapng` is the mistaken
  empty-interface capture; `ethernet.pcapng` uses the verified adapter GUID
  and starts partway through call 1. ADSI's remote kernel capture covers the
  series from before its first call. Preserve that distinction.
- Next after the user resumes: validate call 5, finish the display diagnosis,
  then run a fresh uninterrupted ten-call series and extracted-package gate.
  Coordinate a new quiet window. Actual Linux package/input/state startup
  remains unrun; `docs/demo-linux-runtime.md` is a source interface contract,
  not qualification evidence. Do not repeat builds that already passed
  unless source changes require them.
- The standard external-bank gateway supports authenticated INVITE but its
  registration probe returned 501 after the challenge. Current direct ADSI
  rejects challenges; current carrier mode expects registration and has a
  separate media path. A supported authenticated native-media path remains
  open. Preserve gateway admission and the separate application PIN gate.
