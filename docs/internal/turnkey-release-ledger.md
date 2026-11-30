# Turnkey emulator release ledger

Internal continuity record, not for redistribution. Updated 30 November 2026.

CoinLine-demo coordinates the release. The CoinLine-emu owner alone runs the
emulator, acceptance benches, packaging, and release publication. Backend and
ADSI agents supply their own service changes and evidence.

## Required acceptance

| Requirement | State | Evidence or next action |
| --- | --- | --- |
| P2 terminal-ready starting state | Verified input set | Source flash `11280055...`; controller assembled from current source is `f9a49a1e...`; copied state is `build-alpha-demo-runs/native-adsi-baseline/20261130T012745.794757Z/nvram` |
| P2 current worker receives complete 211-byte welcome | Open | Complete the current talkspurt-correction native call and compare actual received bytes with the registered fixture |
| P2 genuine acknowledgements and News, Back, Exit | Open | Five D1 responses, three distinct selections, expected screens, release and idle |
| P2 repeated reliability | Open | Ten connected calls after the single-call gate, with waveform continuity and explicit transport counters |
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
