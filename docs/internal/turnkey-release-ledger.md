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
| P2 genuine acknowledgements and News, Back, Exit | Single-dialogue verified | Five D1 responses and selections 1, 0, 0; native welcome, News, Back and idle reviewed. All 11,088 visible PNG dots match bus-observed display memory; the partial-text concern was a visual reading error |
| P2 repeated reliability | Controlled native gate verified | `owner-quiet-series1307` completed ten uninterrupted isolated calls, exact guest reads, remote clear and on-hook; independent wire confirms all 50 frames/D1s. Same-instance package continuity remains open |
| P2 turnkey media worker packaging | Implemented, qualification open | Packager builds and includes the worker, launcher selects it for direct PCMU, CI requires its socket test; extracted-package and native matrix validation remain |
| P3 paid-call boundary | Ordinary native boundary verified; matrix partial | Actual native rating returned USD0.03 and a deposit prompt, with only NCC loopback outpulse before hangup. One adjacent denial passed, short adjacent stayed incomplete, long adjacent was denied by the actual normalized host lookup; preserve static/native prefix distinction |
| PAY-01 charged native settlement | Scoped single-call workflow verified | Source 7ec593a3 produced actual MT53 sequence24, 12 seconds, 3 minor units. Deliberate upload-response loss retained the record; a genuine reconnect retransmitted the identical body, received MT5 and drained the queue. Provider response replay retained one purchase/capture. Final namespace/profile and package gates remain open |
| Card-first native validation | Open backend phase contract | Actual formatted MT2 with the unchanged fixture and zero destination digits was declined before a later rate request. A separately declared dial-then-card mode may qualify PAY-01; it cannot close card-first usability or imply all input orders work |
| PAY-01 selected configuration | Native installation verified | Ordinary MT44/0x81 delivered exactly MT26 and MT92 with MT14 acknowledgements, natural clear and idle. All 36 saved bodies/CRCs checked; only those two changed. Capture stayed off during installation; the later charged workflow is separately verified above |
| External card-profile seam | Scoped native workflow verified | Versioned program/fixture SHA binding and external reader selection passed the actual Linux dial-then-card workflow. Final namespace/profile and package binding remain open; classification metadata is not a track profile |
| Complete graphical cold INSTALL | Scoped cold and separate warm verified | Blank-state normal full NCC delivered all 35 records; all saved bodies/CRCs and installed markers match. Native peripheral workflow and cabinet closure reached service. Separate warm launch used only that cold state, completed receiver off/on and retained all 35 records. Aggregate d1a78085 preserves late status 65/controller failures, declared keypad scope, and measured 97.74%/98.19% speeds; broader package and release gates remain open |
| Linux extracted package and external inputs | Startup verified | Ubuntu 24.04.5 x64 OEM boot, graphical retained-state start/restart, external read-only inputs, pinned SIP setup and enabled-route preflights passed; interactive media and final release tuple remain open |
| Authenticated native banking | Two-call, restart and final-alias slices verified | Source `904ad4ac` completed login/balance/history, Cancel with no posting, one confirmed transfer and same-PID second call. Retained bank-stack/app and native warm restart passed read-only acceptance; final aliases subsequently passed from the NCC-installed state |
| Final banking alias | Three native aliases verified | All three intended aliases reached authenticated SIP and real card prompts in one emulator PID. First call also read balance/history; all three cleared to idle. Independent wire confirms 14 frames and actual D1s; paid and adjacent controls remain separate |
| DLA recovery | Open | PR42 is the evidence validator only; two live code-server sessions, retained retry and final service still required |
| Alternate INSTALL and regional cases | Open | No new closure evidence |
| Focused commits and PRs | In progress | PR42/43 retain their scoped evidence changes; PR44 contains native media continuity, PR45 contains optional private admission and its native bank evidence |
| Native release matrix | Open | Exact candidate commit, Windows/Linux/macOS packages and matching sources |
| Public and private local ZIPs | Current candidates checked; final native gates open | Source 7ec593a3 public/local-ROM Windows ZIPs pass archive, full manifests and both profile input preflights. New Windows executable/worker identities still need native GUI/audio acceptance and final input/state binding |

## Current cold INSTALL qualification

- The first-stop handoff was corrected in `083e5f9a` after the scoped payment
  milestone. Complete graphical cold INSTALL and separate warm service are
  the next Demo priority; payment state and its ledger remain preserved.
- The exact target catalogue has SHA-256
  `f60d560bdfd47e00463e9c97120a847b8ddfc7de1f67e878c6076f6ea98bea01`.
  It declares nine normal-service table types and one card-service type.
  MT35 is optional with a 21-byte default; MT85/86 are optional at 8001 bytes
  each; MT136 is required for normal service. Keep this distinct from the
  generic product-family checklist.
- Backend supplied a new isolated cold project with payments disabled, no
  bank network, no queued partial schedules or code jobs. The published
  35-record set preserves the current 33-record contents except for the new
  MT21 identity fields and adds the exact optional MT85/86 references. The
  owner independently checked every published body length and SHA-256.
  Verified backend handoff SHA-256 is
  `2f935387a8154dab3dcfc127262fc7a4d5e6179a65d26554ce18380fc63a4625`.
- The first controller stopped before MAME because the fresh volume lacked
  its `runs` parent. Its startup failure and empty volume are preserved.
  Corrected controller binding
  `4e8a33f1edfa6304a4177e2960a4c7f8e729f83adccc6aeff6c603c172357e70`
  used another blank volume, no battery/EEPROM import and read-only mounted
  program/voice/controller inputs. Source `7ec593a3` and image `2842b495...`
  were unchanged.
- Run `coinline-emu-cold-install-2102` actually started at
  21:02:34.421841278 UTC and exited zero, with cleanup recorded at
  21:06:09.621192 UTC. Both support holds were released. It is incomplete
  before CO, identity entry and NCC, with no table-download failure inferred.
  The initial bitmap glyph was misread as star; source confirms hash selects
  INSTALL. One star and the later corrected hash are retained with their
  actual input receipts. No live tracker/timer observation establishes when
  or why the earlier menu exited.
- Primary `build-auth-runs/coinline-emu-cold-install-2102/cold-install-entry-summary-v2.json`
  has SHA-256 `c69d1545252a82d885081a9379c51dc21c1289f9840038c845b3e787bcd90f2a`.
  Read-only saved-state audit `cold-entry-state-audit-v1.json` has SHA-256
  `02ccd822b1f18e30971a6c0cdc0df54f73e92e4567e7eeab19a86aaa7a9bc2c4`.
  Its tracker is the initial access handler, not INSTALL or CO. Final battery
  is `59e53e31d6fd89585e517a5f8e9ef195c7d3ff74e088e5637ab6fbd0829e43c1`.
  The next control observes actual menu/prompt/exit/timer ordering from fresh
  state before another full INSTALL attempt. No deadline or configuration
  change is implied.
- Fresh-state control `coinline-emu-cold-entry-2113` subsequently started at
  21:16:11.900829836 UTC and ended normally, with cleanup at
  21:17:40.287667 UTC. Its single hash input at frame2922 reached the native
  menu handler at frame2927. The tracker was still in the INSTALL-entry
  menu, then changed to INSTALL/CO at frame3075 and rendered the genuine
  C.O. line-check prompt. No menu exit or timer expiry before that input was
  observed. This does not support an early-timeout explanation for the prior
  attempt; its earlier star input remains a separate uncontrolled difference.
  Read-only taps stayed below their sample cap. The owner personally viewed
  the before/after screens. No identity, card or call input occurred.
  Primary `cold-entry-predicate-summary-v1.json` in that run has SHA-256
  `f9d69f0cebff51cde6e5c92ceacc34e57040960eb7c34f9d12ccc9bb20297c76`.
  Both holds were explicitly released. The next full blank-state run retains
  the confirmed hash action and the read-only predicates; no timeout change
  or state substitution is needed. This entry control does not close INSTALL.
- Full fresh-state run `coinline-emu-cold-install-2124` started at
  21:24:21.462725302 UTC and passed native CO and answer detection with
  status00. Its identity fields were entered separately from reviewed prompts.
  Physical NCC Start was appended at 21:29:24.827029 UTC. The actual host
  session selected all35 published records under reason0x86, with no partial
  schedule or code job. Sixteen distinct MT14s matched sixteen completed items.
- The namespace relay hit its default 300-second total connection limit,
  recording start21:29:28.451599 and TimeoutError end21:34:28.441674 UTC,
  31,223 host bytes and1,064 terminal bytes, with neither EOF observed.
  Host failure followed at21:34:28.456813 UTC, missing the MT131 fragment
  link ACK. No native MT131 application rejection was observed. The terminal
  displayed Failed24; cleanup at21:36:58.937379 UTC exited zero and both
  support holds were released. Payloads and protocol deadlines were unchanged.
- Primary `build-auth-runs/coinline-emu-cold-install-2124/cold-install-relay-failure-summary-v1.json`
  has SHA-256 `3de6de12a5a41e8cde7f424e141e0505fc2ce31117ceb22be7f9f99e0736ce0c`.
  Actual `forward.jsonl` SHA-256 is
  `7797f0e607376870ad06fa0efe708369bc15e621d0a99de10d91e61ad73e0272`.
  Backend host receiptv2 SHA-256 is
  `d119d55367390d8ead78bc02b242534aef13ec8f277c65b5543ef54ac6730d67`.
  Partial record audit `451299ecee2eafb4338b941c1efe058e827bce066e6a2b23b17a70df075a84ed`
  finds29 matching expected bodies/CRCs, including native defaults; only the
  sixteen application-ACKed types are claimed delivered.
- The relay's existing explicit session-budget option is the required harness
  correction. Four socket cases pass on POSIX with no skips, report
  `build-auth-runs/forward-session-budget-regression-v2/report.json`, SHA-256
  `016d40a7fda3d9fe1c3d4dd105364ed50392a3c87077b6c05a132c79936e201c`.
  The original bind-mounted POSIX run failed its larger-budget timing case and
  remains retained as `dcf3615b6f0b7fa3f9c0eb662e46e274ad9a15c97cbeba5b42cf1863512c2348`.
  Passing tests used byte-identical private POSIX copies; no assertion or
  payload changed. The corrected full bench declares separate relay1800,
  native1800 and controller1850-second bounds. Native results follow below.
- Corrected run `coinline-emu-cold-install-budget-v4` started at
  21:52:12.078055665 UTC on another blank volume, with binding
  `c1924bb90657db740d66facce792227f3272d18b1e691c629b5d476f1e3682c1`.
  Both owners acknowledged quiet through 22:26 UTC. Native CO and answer
  checks each completed with status 00; all three identity fields were entered
  individually from reviewed prompts. The owner reviewed the actual NCC-start
  prompt, SHA-256
  `7902d65d94874ec7f4c9f78205b873b921f3a1756e47473187e845813e9d1348`,
  then appended the physical Start at 22:01:13.556990 UTC. The new full batch
  delivered all 35 records with 35 distinct MT14s, terminal clear and natural
  EOF. Host receipt SHA-256 is
  `2d2985e6f4ee0aa5ccc56d439bf204db7ba5c6b6e86e168f5c289105609b09be`.
- The keypad workflow rendered native key labels and progressed on-hook to
  the magnetic test. No individual guest-read trace for every key is claimed.
  The unchanged synthetic magnetic fixture displayed data and Continue; the
  contact test displayed Smart Card Test Okay. The initial coin stage and two
  late manually driven inputs produced status 65. Source defines this status
  as waiting-coin timeout; these failures and their actual inputs are retained.
  A separate prompt-responsive controller admitted ordinary calibration and
  escrow inputs from fresh, exact native PNGs without changing any deadline.
  The native coin/escrow result was Completed 00. Its first version's final
  owner-review notification raced an empty PNG write and is preserved; that
  notification did not authorize input. The corrected version additionally
  requires a valid PNG signature and the exact observed deposit prompt.
- After completing INSTALL, closing and locking the cabinet, and ordinary
  contact-card removal, the owner reviewed Please lift receiver and normal
  rotating idle graphics. Saved EEPROM and RAM installed markers match the
  target's installed value. All 35 saved bodies, flags, types and CRCs match,
  audit SHA-256
  `d22cdebf6a296006c70c1ce35a8757b7d1d0133c89ff3451e3a80fc110fc23bc`.
  Cleanup at 22:20:00.979591 UTC exited zero; artifact preservation succeeded
  and both supports were explicitly released. Actual average speed is 97.74
  percent over 1,628 emulated seconds, with no 100-percent claim.
- Primary `build-auth-runs/coinline-emu-cold-install-budget-v4/native-cold-install-primary-v1.json`
  has SHA-256 `5fb2b13fa4d5bb20f89a470b45df38452773ddf48a899bad8dc66e2928bf2d75`.
  It maps each frozen acceptance item and explicitly leaves separate warm
  service open. Cold battery is
  `a4dba0b0f664f4ec2e9eee75462260cbe524d83dbace15de191f69e8b810bb54`.
  The separate warm container used only this cold state mounted read-only
  and a fresh writable volume. Its binding is
  `eddd849f448976839b62e2ccd5a2ca251cff013cff654bce84c7d87806590e9a`;
  native 300/controller 350-second bounds had fresh support acknowledgements.
- Separate warm run `coinline-emu-cold-warm-v1` started at
  22:30:13.299878073 UTC and completed cleanup at 22:32:22.097573 UTC,
  exit zero with artifacts copied. Actual input hashes match the cold
  battery, EEPROM and program-flash files, and the original cold state
  remains unchanged. Its only physical inputs were receiver off and on.
  The owner reviewed Please lift receiver, the off-hook deposit/card/dial
  prompt, and return to Please lift receiver with normal idle graphics.
  No NCC connection, dial, card, coin or financial action occurred.
- Warm audit `d9035061397f9dfca674a7a88b706ddf03aff7e0c6758dfd271fa6ecd8d34d03`
  confirms all 35 saved bodies/CRCs and installed markers. Actual speed was
  98.19 percent over 123 emulated seconds. Warm primary is
  `build-auth-runs/coinline-emu-cold-warm-v1/native-cold-warm-primary-v1.json`,
  SHA-256 `dcaeb96589c7bd63a9dd4811442f5a7787e95de2496da1189a362cf74dbbc80f`.
  Aggregate `cold-install-complete-acceptance-v1.json` beside it has SHA-256
  `d1a78085612b495ed5870b2023e406bc845b291aae3e2c9d624d943c7f5c998d`.
  It closes the frozen cold/warm items with the declared keypad and fixture
  scopes, and explicitly keeps full release incomplete. No new tag or
  package publication followed. Both support holds were explicitly released.

## Current payment qualification

- The primary paid-call summary is
  `build-auth-runs/coinline-emu-native-payment-2020/native-paid-call-qualification-summary.json`,
  SHA-256 `c2f326f9fb3b9d043253c2faf47ce9c04a7d2fb6b91587b43ad4103d56e84b05`.
  It records one actual answered call, positive native reporting, both actual
  response-loss events, same-record reconnect and exactly one bank capture.
  The run ended normally at 20:29:39.128297 UTC; both support holds were released.
- Actual MT53 body SHA-256 is
  `537cef28b710d035ad81e32b6037f178afa656ac9b818b61fb6e35ffe398d67d`,
  identical across the first and retry sessions. The same run's
  `native-mt5-retry-wire-evidence-v2.json`, SHA-256
  `dfb6db268f66e5cfe47c3f4bc2b4ea6b21119ac9692a6f898c0c641775d62ebc`,
  verifies MT5 sequence24, native ACK3, clear and ordinary MT36/20 receipt.
  Its explicit hash-based recovery method accounts for the mirrored-register
  trace boundary; no expected packet bytes or guest state were substituted.
- The persisted queue report `native-cdr-queue-after-retry.json` has SHA-256
  `a4513f395287510eb4e70a2efd11f92a3e9481d01801e42da36a5b106ee4a1ae`.
  Saved, unsent and outstanding-ACK counts are zero. `config-after.json` has
  SHA-256 `3483ad890bcdabd9e0b5632af1b459ffbdd54e8f41862be06970143785dfc2de`,
  with all36 records matching. The new battery is
  `691cda1ac09a219c4a32fad83a7a912716b7adb37ce1e1801dade48b19ccd970`;
  counter24/calendar20:29:37 are shutdown snapshots only.
- Completion evidence is the later `live-retry-in-progress-1.png`, SHA-256
  `534b3334586f7b3877d688d2d3fdeb23e0f0d43ce43046fe655855446b05f548`.
  The raw run's `final-idle.png` has SHA-256
  `8415ffadd17a66c45b606a5bdb8188882a19597dc15de104bb22a2ebe75d5d25`.
  The earlier `upload-retry-result.png` shows only Please wait. An initial
  numeric1 was ignored at a hash-confirmation prompt; the actual first upload
  hash input was 20:26:33.234901 UTC and the retry hash was 20:28:40.215130 UTC.
- The backend financial report `native-financial-correlation-20261130T203137873029Z.json`
  has SHA-256 `57f685c7ee9a00e72668f107bb19d2164d52669ac02f85c4d337824bf37585d9`.
  Both actual fault receipts are bound by `native-fault-fire-witness-v1.json`,
  SHA-256 `0982822f82d19eb3d417a9a18b1378d0bd90658bd1ef08f7e9a8aa4a135c1bcb`.
  Media report `native-pay-2020/closed-report-r2.json` has SHA-256
  `c8baa7a28b7d4f84b4122a55aa58dbc74ae05ac8ce8c3cb856c6b2b5817b2150`.
  Its failed extra app-uplink assertion remains explicit; the scoped gate uses
  actual SIP/PCMU progression, digit5 and caller clear, without a speech claim.

- Runtime `7ec593a3`, image `2842b495...`, remains the current executable
  candidate. All platform package jobs in workflow `46490585857` passed after
  the hosted macOS runner retry; publication was skipped.
- The matching macOS arm64 archive was subsequently downloaded and checked:
  16,124,853 bytes, SHA-256
  `8137a77e124d036624af765cd871077a375057644c691923b3cf170d4f1a0a07`.
  All64 manifest entries and packaged launcher/profile modules match. Both
  native binaries identify as arm64 Mach-O. Integrity report
  `build-auth-runs/ci-7ec-macos-integrity/report.json` has SHA-256
  `b828883797bd4ca359cd2b8bb81de3fc6bd8a94282e6ec4b778c9fc0ac31b7c2`.
  No native macOS process, GUI or audio was exercised.
- `build-auth-runs/coinline-emu-native-payment-1945/native-post-card-failure-summary.json`,
  SHA-256 `08e52887706798c077d152c2803b9ed5b9362c522a16a84ce61613121f83eeb4`,
  records the failed dial-then-card run and explicit cleanup at
  19:53:03.497612 UTC. Actual native message types were 36, 63, 63, with no
  authorization, SIP answer or upload.
- The all-record report in that run's `config-after.json` has SHA-256
  `3858f0e665c889f2b2ea8942f778dec442cec61eb1ab4ec914b7051e0ef2940d`.
  All 36 bodies and CRCs matched. Battery SHA-256 is
  `2565d61601de6f3b5d226eada93438c9bb44e7781206fec98ae26e5abacfb646`.
  Sequence 22 and calendar 19:53:00 are shutdown snapshots only.
- `payment-timeout-source-review.json` in the same run has SHA-256
  `41c4f596561320a7833cb61a3a2548a56e01f294d8378dfcd89e14265109e7f3`.
  It reads the actual 30-second MT30 inactivity setting and identifies the
  timer hypothesis without claiming guest expiry was observed. The cardless
  predicate control is prepared separately; PAY readiness remains suspended.
- The current public and local-ROM Windows archives remain in the direct
  `build/dist/` directory with sidecars and `latest-candidates.json`. They are
  unpublished candidates, with new executable/worker identities that have not
  passed the ordinary Windows GUI and audio gate.
- The cardless timer control ended normally at 20:08:35.803511 UTC.
  `build-auth-runs/coinline-emu-payment-timeout-control-2006/native-payment-timeout-control-summary.json`
  has SHA-256 `442f92155ca3f1aefd858d7222141652977fc56fcc8a87663eedc5f3200c1134`.
  Read-only observations show rate storage at frame 4627, inactivity ready at
  frame 4647 and active at frame 6449, with user-interface timer-four expiry
  set. Native calendar advanced from 20:07:28 to 20:07:58. No card was presented.
  This proves the control path, without retroactively establishing the exact
  earlier failure predicate.
- That control's `config-after.json` has SHA-256
  `4e181da21bed48d057b7070110c0bd207fedf45a4dcd266ae0117ba28a0a68cc`;
  all 36 records and CRCs match. The new battery identity is
  `0fd5077fd3ab5d4f3a9c09e06f358c449ae7c39541aeff348ace480c608c9ec1`.
  Counter 23 and calendar 20:08:32 are shutdown snapshots only. Preserve this
  advanced state for the next separately frozen qualification.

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

## Resumption at 13:04 UTC

- Demo relayed the user's release of the host hold. Commit `f7dff15f` was
  pushed to PR44; no native process was running before resumption.
- The fifth preserved post-update call passed the native and guest-read
  validators. `owner-post-update-series-bus/paused-series-summary.json`
  records five completed and verified calls, with `all_ten_complete=false`.
- The supposed partial-text difference was an agent visual reading error.
  The earlier healthy and post-update News PNGs are byte-identical at SHA-256
  `3754a3f2df68198b871a03fd3024a3589e50df437964b9db05d3f963631ecdb3`;
  their Back PNGs are byte-identical at
  `d5ba808d9e3f641cda9cd17f4865d317f36438e47c253a2b98fe439f0ffd3dbd`.
  Independent comparison of each native PNG against the bus-observed visible
  page found zero differences at all 11,088 visible dots for welcome, News
  and Back in both runs. No rendering or hardware-semantics patch is needed
  for that uncorroborated concern. Earlier screen concerns above are retained
  as investigation history, not current defect evidence.
- Requested a new coordinated quiet window at 13:07 through 13:22 UTC for an
  uninterrupted ten-call series. Do not append five later calls to the
  interrupted sequence and report it as ten consecutive passes.

## Native repetition completed at 13:20 UTC

- `owner-quiet-series1307/qualified-summary.json` SHA-256 is
  `574f00214abff375e3d102d9169c0bce14d9bc9462b7443f3f3b7e135cc8ab27`.
  Actual totals: 10 calls, 50 frames, 6,200 guest bytes, 50 D1s, 4,220 RTP
  packets; zero active PCM underruns, framing errors or worker error counters.
  Recorded speed range is 99.97 through 100.00 percent. Every call cleared
  remotely and ended on-hook. All welcome, News and Back PNGs match the
  reviewed reference hashes. Both final idle advertising variants were viewed.
- Independent ADSI wire report is retained under the ADSI worktree's
  `build/alpha-qualification/remote-ten-call-series-1307/`. Its actual packet
  and tone counts match the native result. PCAP SHA-256 is
  `4d8658fee3859ab30dc3530bf639a85a3972df120d309e5545a7ccf6ffd26362`.
- `build-alpha-demo-inputs/p2-qualified-tuple.json`, SHA-256
  `f348d3807b29e4f3a801565398ef4d5ebd4a1195c5df8afba294ffdc24e30954`,
  contains complete executable, worker, controller, program, initial storage,
  settings, actions and harness identities, plus package launch differences.
  Source reference is `f7dff15f006ea02e922ed45ec22a8c5e9f1befc4`.
- Explicit process inspection at 13:24:31 UTC found no local MAME, media worker
  or bench process. Backend and ADSI quiet holds were released. Later Linux
  package boots are owned by this emulator session.
- Demo requires consecutive complete calls in one default-launched package
  instance with normal window/audio settings and writable retained state,
  without restoring the baseline between calls. This is still open and does
  not require rerunning the passed isolated harness sequence.
- CI run `46424706372` is green after retrying a Linux dependency-download
  HTTP 503. The extracted Windows package uses MAME SHA-256
  `006c8a516dfc03f04fcbd6ddff3d40e33b3ca3d2aa6a311eeca52f910a2e9cb2`
  and worker `7ecdff1a34b0d5ac3d691d86540c41db59ba7bfb48a486e423fdaaf6917e633c`.
  These differ from the local native tuple and require their own package gate.
- Linux f7 artifact was extracted under `build-linux-smoke-f7/`. On Debian 13
  WSL, outer/internal manifests, external config/input checks, an OEM bounded
  boot and two graphical bounded launches returned zero. Log/storage review
  and a clean documented Ubuntu runtime check remain in progress. These boots
  are not Linux SIP/media qualification.

## Linux runtime and package continuation

- Clean Ubuntu 24.04.5 x64 completed OEM startup and two retained graphical
  starts with the f7 public binaries. All three runs returned zero and
  reported 100.00 percent speed. Program flash remained equal to the starting
  hash; read-only external program and voice inputs remained unchanged.
- The original dependency instructions reproduced missing `libGL.so.1`.
  Adding `libgl1` fixed the exact executable's startup. A Windows-checkout
  repack then exposed CRLF in `setup-sip.sh`; the packager now emits LF, and a
  new archive completed setup with all pinned imports and both enabled-route
  profile preflights. The complete structured runtime inventory was checked.
- `build-linux-runtime-candidate-lf-check/qualification-summary.json` has
  SHA-256 `c34d1eba194b2596b40b5a76e3a4336292665dd26b4c3d84ee475d05452447de`.
  It records exact archive, manifest, binaries, installed packages, retained
  flash and boot-log identities. Failed attempts remain preserved separately.
- The private Windows candidate under `build/dist/demo-candidate-f7dff15f/`
  reuses both public binaries. Archive/internal manifests, imports and both
  input preflights passed. Its ordinary window/audio launch at
  `20261130T134230.754018Z` made no service call: Computer Use app access timed
  out before any input. The bounded instance exited; explicit process review
  found no remaining candidate child. This is not package continuity evidence.
  App-access approval is pending. No quiet hold is active.
- The MT22/MT134 prefix consumer audit was delivered directly to backend.
  Packed BCD is confirmed for the scoped row layouts; frozen fixture prefixes
  contain decimal-pair bytes instead. The original pack remains unchanged.
  A separately versioned operational correction belongs to backend; actual
  native card/payment execution is not established by source inspection.

## Same-process worker ownership correction

The new `test_native_direct_calls.py` reproduced the global RTP hook retaining
the first SIP owner. A later direct call failed before starting media when
that owner had no jack. Carrying the current owner in each socket reservation
fixes the failure. Two sequential real SIP calls on one jack now start their
own actual native worker, deliver PCM, clear and stop each helper with exit
zero. The ordinary package GUI gate remains pending; this component result
does not close it. The separate Digest worktree consumes the same correction.

## Private admission and native bank continuation

- PR45 is based on PR44, in the separate `coinline-emu-private-auth` worktree.
  Source `a4d0c210` includes optional username/secret-environment references,
  bounded Digest retry, exact existing media restrictions, the current-owner
  fix and CRLF physical-input parsing. The merged 38 line-jack tests and 15
  portable-profile tests passed with the actual worker.
- The admitted-alias native prompt at `bank-permitted-prompt/20261130T144501.827457Z`
  consumed 149 guest bytes, issued two D1s and ended on-hook at 100.00 percent.
  Its summary SHA-256 is `489e652ede32558a27a14fade603cb622eb2cc8a77cccf11b6fdd5657c05cf6e`.
- Member run `bank-native-session/20261130T144936.026587Z` observed native login,
  balance/history and Cancel. Independent SQL showed no posting before or
  after the failed confirmation continuation. The actual posting snapshot
  says `Please hang up`. Final speed is 95.33 percent, not 100.00 percent;
  the initial internal handoff's carried-forward figure was corrected to
  every owner. The summary SHA-256 is
  `26127461aa0bbda039fbccc8a3053cdf1be2581ab770a4b452f256b854ab9066`.
- At 14:56:47 UTC the owned container was verified exited with code zero;
  helper exit zero and final on-hook were recorded. All host-heavy holds
  were explicitly released. No second native call or restart was performed.
- Root directly verified the ADSI owner's existing read-only SQL witness
  command at database 14:59:27 UTC. Next cancellation checks can run inside
  the bench instead of waiting for a chat round trip. This does not extend
  the application's existing deadlines or authorize a blind transfer retry.
- Remaining investigation: correlate actual source teardown with native
  input timestamps, then qualify normal-speed operation. The harness polls
  its command file at EOF on the Windows bind mount; compare with native
  Linux storage before assigning filesystem overhead as a cause. This is a
  hypothesis, not an established defect. Backend heavy jobs are now released;
  request a new bounded quiet window before further native timing runs.

- The paired 60-second idle controls completed at 99.97 percent on a Windows
  bind mount and 100.00 percent on native Linux storage. Both exited zero.
  These short controls did not reproduce the prior full-dialogue slowdown;
  they do not establish filesystem I/O as its cause. Artifacts remain under
  `build-auth-runs/fs-controls-bind/` and `fs-controls-native-copied/`.
- The next automated attempt, `coinline-emu-bank-gated-1538`, failed when its
  host controller queried Docker before the container existed. No Confirm
  phase was appended. The owned container was stopped, evidence retained,
  and the gateway was verified to have zero active calls. The controller now
  explicitly waits for container readiness before polling actual markers.
  This attempt remains incomplete; the corrected workflow is not yet passed.

## Teardown correlation and private input candidate

- ADSI's actual kernel wire report resolved the failed continuation as the
  existing 60-second main-menu inactivity timeout. Last count packet was
  14:52:14.701996 UTC; next alert began 14:53:14.747955 UTC. GOODBYE/release and
  BYE at 14:53:18.024683 preceded the Cancel SQL witness and fresh Confirm
  phase. No application key arrived during that interval. This was neither
  the 300-second whole-call bound nor a submitted-transfer failure.
  Wire-report SHA-256 is
  `8e8b93f9773e9ebb6e46d93b162800705faf1b5021557822974b423d2fd49326`.
- The read-only witness driver is supplied by ADSI at its local
  `build/alpha-qualification/witness-native-bank.py <unique-stage>`. Root
  verified direct execution from MSYS2. The next runner must use that command
  promptly after actual Cancel/main-menu completion and check the live call
  before continuing. Never extend service deadlines or blindly retry a transfer.
- Exact retained MT62/353 and MT92/3061 records were exported read-only, with
  matching stored CRCs, under `build-auth-inputs/retained-route-tables-v1/`.
  Backend has both hashes, the Later packed profile binding and all three
  intended exact aliases. It owns versioned authoring; no storage, assignment
  or native record was changed by this extraction.
- Local private input asset `build/dist/demo-inputs-candidate-20261130.1/`
  contains both registered programs, voice pair, controller and all three
  exact graphical initial storage files. Archive length is 2,241,957 bytes;
  SHA-256 `0dc6cf3930763c9e7045cf3ab7bb0cb958b106b2d7491148fe17bbbf4d656e8f`;
  manifest SHA-256
  `562a5c1c1f278f568ec0b440ba09eb09bbc474d75b7eb3b53d46ebc99fc6a6ad`.
  Fresh extraction, complete lengths/hashes and seed/active-program binding
  passed. Service credentials and member receipts are excluded; retained
  terminal state remains private. No upload or remote acquisition is approved.
  OEM installed state, final released runtime binding and final service gates
  remain explicit limitations. Demo received the exact local artifact handoff.

## Native bank two-call qualification

- Corrected controller `run-gated-bank-probe.py` was executed through MSYS2
  with `--name coinline-emu-bank-gated-1550`. The readiness gate passed before
  polling the actual native session. Source `904ad4ac`, preparation tuple
  `28b3156e230a006dad3ab804c21908a22fc954921cd2ba6b80cdc56f45a74178`,
  image `50643ad1` and the immutable input set are recorded in the summary.
- Actual native launch was 15:50:10.896590 UTC and cleanup 15:55:45.120237 UTC.
  Container and controller exited zero. Both service owners received explicit
  quiet release. One emulator process, PID15 in its namespace, served both
  calls without replacing writable state between them. Two workers started
  and stopped zero, two remote BYEs were acknowledged and final hook was zero.
- The real Cancel returned to the native main menu. Its immediate direct
  read-only witness preserved 18.75/1.25 balances and one prior transfer. Only
  then did the controller append one fresh Confirm sequence. The native
  posted screen showed 1.25/ref3; actual ledger and request-UUID join proved
  exactly one new transaction. Balances became 17.50/2.50 and count2.
- Native second-call balance and history displayed 17.50 and activity1/3.
  Direct after-second ledger and operation audit remained unchanged. Database
  timestamps in the private receipts retain their explicit offsets; controller
  event timestamps are completion observations in UTC, not database timestamps.
- Final log reports 100.00 percent over 332 emulated seconds. 31 checksum-valid
  serial frames contained 3814 bytes and matched 31 genuine D1 pairs, 21 in the
  first call and 10 in the second. There were no incomplete frames, framing
  errors, active-signal underruns, worker packet rejection, timestamp errors,
  overflow, concealment, starvation or missed deadlines. No dedicated guest
  RDR trace was enabled, so this run does not claim byte-for-byte RDR tracing.
- Root reviewed the actual login/menu, initial balance/history, cancellation,
  fresh confirmation, posted screen, updated balance, second balance/history
  and final idle snapshots. Private raw screens and operation IDs stay local.
  `build-auth-runs/coinline-emu-bank-gated-1550/native-bank-two-call-summary.json`
  SHA-256 is `ef59ad28a3cc54b3a50e6ba3b941fc9f05d24ee6f662dc592b36a389fc8a665d`.
- This closes the admitted-alias native two-call slice. Bank/app and native
  restart, final alias via genuine NCC, charged MT53 settlement, Windows
  ordinary package GUI/audio and the final Demo release tuple remain open.
- Read-only array export recovered CRC-valid MT131/132/133 at 9224 bytes each
  and MT136 at 203 bytes, plus other initialized rating slots. The first export
  had omitted array elements and the dedicated DMA section. Original records
  remain unchanged. Backend has the separate versioned export and must finish
  required-profile completeness; no cold INSTALL is inferred from this export.

## Retained bank and native restart

- ADSI restarted the bank DB, Redis, API/TLS and its application with their
  volumes retained. Gateway and ADSI DB were unchanged. Actual before/after
  ledger and request rows matched; CA-verified TLS and application readiness
  passed. Its report SHA-256 is
  `8b009b54fa3653be145b347c4a97c300b38c99449d4df1add318e03f91e7c33d`.
- Root executed `run-bank-restart-readonly.py --name coinline-emu-bank-restart-1604`
  through MSYS2 with source `904ad4ac` and the same qualified Linux image.
  Preparation tuple SHA-256 is
  `5abe071539a77241026d850200731ae9d6499e9ed7062f81c4e121c323850a2d`.
  The input was the actual prior post-transfer state, including battery
  `82c1ef3fabea7c2347a04063bc94a34050528573c5e7e2e04f64fc73ea794136`,
  rather than the earlier initial state. No Send action was present.
- Native launch at 16:04:07.408725 UTC and container cleanup at
  16:06:03.856950 UTC were recorded. Container/controller exited zero. Direct after-SQL and
  actual operation audit matched the posted ledger. All quiet holds were
  explicitly released. No emulator remained running.
- Root reviewed native member menu, balance 17.50, activity 1/3 with the new
  transfer and final service-ready idle graphic. The run completed 10 valid
  frames/1123 bytes with 10 genuine D1s, zero framing or active-signal errors,
  a clean worker stop, remote BYE and on-hook at 100.00 percent over 115
  emulated seconds. Summary is
  `build-auth-runs/coinline-emu-bank-restart-1604/native-bank-restart-summary.json`,
  SHA-256 `8e3712f1116d72929d1a2000b2f2bcd15e58e0fa2828f77708486d6865db9eab`.
  No physical-terminal or dedicated RDR-trace claim is made.
- The exact compiled native descriptors resolved the missing visual-table
  geometry: MT85 and MT86 are 8001 bytes each in this program. Both immutable
  baseline records were initialized and matched stored CRCs. Separate export
  `retained-visual-records-v3/handoff.json` has SHA-256
  `18587212e4705cc297d852216ba516cff61a9d2fceff11d5cfa8b3e61f25e662`.
  Backend has both files; no original bytes, table assignments or terminal
  state were changed by extraction. Cold INSTALL remains a separate gate.

## Normal NCC route delivery, first attempt incomplete

- Backend published the retained reference and a separate candidate through
  product APIs, assigned the matching isolated terminal, and queued selected
  MT92 only. The candidate is `9fccd6a2...`; original MT62 and other records are
  unchanged. There was no native table substitution or MT94 dispatch.
- Owner-controlled native run `coinline-emu-native-ncc-1615` used the same
  immutable Linux runtime and actual retained 1604 state. Both networks were
  joined before start. A same-namespace loopback TCP forward targeted the
  unique backend alias and preserved stream bytes and actual half-close.
  An independent real-socket control verified all byte values, 256 KiB ordered
  transfer, reverse data after half-close and no preconnected host session.
- The existing Admin API supplied the unchanged seven-digit MT31 access
  field privately. A separately chosen synthetic five-digit technician
  identifier used the native maintenance class. Neither is represented as
  a backend password. Native maintenance entry succeeded.
- Initial input `369*` selected then advanced to the next menu item. Actual
  screenshots established that `369` selects Force download, `1` opens it and
  a separate `*` starts NCC. Corrective physical phases and their hashes remain
  preserved; the smart-card test was never executed.
- Actual Start append was 16:17:44.268980 UTC. Backend matched session
  `20fb1bff-e9d4-446e-9d74-47deb528b860` to the correct terminal at
  16:17:48.134970 UTC. Native cleanup occurred at 16:18:17.263577 UTC with exit zero
  at 100.00 percent over 179 emulated seconds. Final observed screen was
  Please wait. No selected MT92 delivery or acknowledgement was established;
  that batch remained queued/unbound. Native stored MT92 remained original `082065f7...` with a
  matching CRC. Summary SHA-256 is
  `89cf20b94985fd3c4329f7a4f8c3c4f3150501474ac6365f6c34df2f00b71400`.
- The forward's first SIGTERM shutdown lost its connection-finally summary;
  raw native logs remain preserved. Graceful owned shutdown now cancels and
  joins connection tasks so partial byte counts/hashes are retained. The
  real duplex control still passes. No protocol data, ACK or resume behavior
  was added.
- A corrected physical sequence and explicit 240-emulated/280-host-second
  bound are prepared as tuple
  `57762782e77ec38a5021263925b701c20f7896d4f39bc2152d6dc830d9f5c0a1`.
  The unchanged native table and queued backend batch were reconciled first.
  The planned retry was held after the backend's deeper session inspection.
- Backend subsequently reported a normal MT44 request followed by a different
  full 33-record batch, with MT14s for 21/26/29/30/31/33/49 before the native
  bound. Its queued selected-MT92 schedule was skipped by a call-in-only
  predicate; automatic selection fell back to full delivery without a fresh
  DB baseline. The earlier broad statement that there were no MT14s was
  incorrect. It is superseded by this selected-MT92 versus full-batch distinction.
- Root independently compared all 20 originally exported native record bodies
  and their stored CRCs after the partial run. All matched their immutable
  references. Reconciliation report SHA-256 is
  `8b3a9a9d81f36b324277b41bab3601e73c0410391a333136bd7de289ab39e6e6`.
- Backend owns a focused API-to-normal-MT44 TCP regression and product fix.
  No retry, requeue, reason-code workaround or state patch is authorized by
  this observation. The new quiet request was canceled and no emulator remains
  active. Continue only after checked isolated host readiness, a new exact
  image/batch tuple, and a newly acknowledged quiet window. Final acceptance
  still needs actual dispatch/MT14, persisted CRC/hash and route/payment results.

## Fixed selected MT92 delivery, qualified

- Backend source `01ad8b27d152e77c21104e3d6d01f5b522cdffaa`, image
  `3d6d0f40114fc5cb113c22eaaa2f4f98c8bba88ae479380e18ff2cff9799c57b`,
  passed its real PostgreSQL/API/TCP regression and verified restore before
  API-only replacement. Original selected and failed batches stayed preserved.
  The emulator owner independently inspected the running image and network
  alias before freezing tuple
  `77b143dbebae19f3733f60bd1034ba86d2d12c08ac6ce312f0b51bf2381b8ba0`.
- `run-native-ncc-v3.py --name coinline-emu-native-ncc-fixed-1649` executed
  through MSYS2. Runtime image/source `904ad4ac` and the public forwarding
  tool's source `992178c7` are explicitly distinct. Both owners acknowledged
  the fresh quiet window. Physical maintenance entry reached the reviewed
  Start prompt on the first sequence; Start was appended once at
  16:50:59.222981 UTC. There was no callback-reason workaround or table patch.
- Host observed normal MT44 reason 129/0x81, then only MT14[92], completion of
  the original selected batch and terminal clear/peer EOF. Its bounded receipt
  `output/seed-contract-release-handoff/native-route-qual/fixed-selected-dialogue.json`
  has SHA-256 `3bcdbd75fea522f10820835ae46e69c5cfce0f4e63c07a2b5ecff01597adc22f`.
- Native saved MT92 matches target
  `9fccd6a278661c701ca225e161b552a360c81083d01e0d319ce8fd7e6bf8e949`
  with its independently recomputed stored CRC. The other 19 reference bodies
  and CRCs remained unchanged. Program flash and EEPROM hashes also match
  the input state. Updated battery is
  `af196e0525983005d8d3c16dcd66a42d299d119631d289501bed5b40d0b1b233`.
- The actual success display was `Completed:02`. The native success consumer
  reports the configured terminal type in this position; stored type is 02.
  Its failure display is a separate branch. Cabinet close returned the actual
  VFD to `Please lift receiver` with its service-ready idle graphic.
- One protocol-bearing forward connection carried 268 bytes to the host and
  3315 to the terminal, ending with natural EOF in both directions. A later
  connection after cabinet close carried zero bytes in either direction and
  also reached EOF. Backend corroborated its unbound/null terminal and zero
  frames; it was not a second download or a qualified reporting dialogue.
- Native run reported 100.00 percent over 187 emulated seconds. Container and
  controller exited zero at 16:53:13.802715 UTC, and all quiet holds were
  explicitly released. No emulator is active.
- Emulator-owner receipt:
  `build-auth-runs/coinline-emu-native-ncc-fixed-1649/native-selected-mt92-summary.json`,
  SHA-256 `3314af1852e1614bf4512ecec4804a8cc4c46494eb17747cdf841b425193a923`.
  Preserve its `native-output/native/20261130T165003.896266Z/nvram` as the
  actual downloaded input for the next alias and paid-control bench. No extra
  download is needed. Cold INSTALL, charged settlement, DLA recovery, ordinary
  package GUI/audio and final release remain open.

## Forwarding tool and candidate artifacts

- The tested POSIX loopback helper and its real-socket regressions are committed
  in `992178c7`, under `tools/acceptance/loopback_tcp_forward.py`. The first
  owned-shutdown control reproduced a deadlock. Canceling relays before waiting
  for server closure fixed it within the unchanged three-second test bound.
  Ubuntu passed both real-socket cases; Windows passed the portable duplex
  case with the POSIX termination case explicitly skipped. Failed, invalid
  MSYS-path and passed controls remain separate. This is qualification-only
  repository tooling, not a packaged runtime entrypoint or native proof alone.
- All jobs in Actions run 46458493740 passed at source
  `04d847dec5eb1723f8c83308d8ad24d7b5650069`. Downloaded Windows/Linux/macOS
  candidates and matching MAME source are under
  `coinline-emu/build/dist/alpha-candidates/04d847de/ci` in the workspace.
  Archive checksums and internal file manifests passed. Windows verified 180
  entries, Linux 63 and macOS 62. These are unpublished candidates.
- Candidate integrity reports under `build-auth-runs/` are
  `ci-candidate-04-integrity.json` SHA8216eb7fe7151ee2f48a432708af05b366af99a5cac4f9f8d7516b6fc11f7ae6
  and `ci-windows-04-integrity.json`
  SHAb28a8e97e2c810e8232eca40b536a361eeb350aec4be181318c8a74038cd44bc.
  Linux executable/worker/controller match the qualified native binaries byte
  for byte. The remaining text differences from the locally built qualified
  archive are CRLF/LF only, including separately checked XML artwork. This
  comparison does not close ordinary default-launcher or GUI/audio acceptance.

## Assigned native bank aliases, qualified

- All three assigned aliases completed actual outpulse, authenticated SIP and
  real card prompts from the downloaded MT92 state, in the same MAME PID 22.
  The first call also read balance/history. The emulator owner reviewed every
  prompt and final idle screen; the four-digit alias completed naturally.
- `run-final-aliases.py --name coinline-emu-native-final-aliases-1710` ran
  through MSYS2 with tuple
  `511cf0ca26f02ca90923095e26a4ccb3c90f64989d8466653f256533d5f8eda1`.
  Actual launch was 17:10:36.244475 UTC and cleanup 17:14:28.329745 UTC,
  controller/container exit zero. Both support holds were explicitly released.
- Native speed was 99.99 percent over 229 emulated seconds. Fourteen complete
  frames, 1,421 bytes and fourteen genuine D1 pairs passed with three clean
  worker stops and zero active signal, framing or worker loss errors.
  First call cleared remotely; the other two cleared on physical hangup.
- Direct read-only SQL and actual operation-row audits before/after remained
  unchanged. There was no transfer, payment, extra download or table patch.
- Summary path is
  `build-auth-runs/coinline-emu-native-final-aliases-1710/native-final-alias-summary.json`,
  SHA-256 `b5afa139fd9454844305fde1a15c9b5e759f64b8358be7e135f635dd43232e89`.
  ADSI independently corroborated three dialogs, 917 downlink packets and the
  same frames/D1s, report SHA
  `1600b87bb24b5c95b5c50507f766ff82e1bda0772d0d3d32059b00b6fcdf5b9f`.
- Next prepared gate is ordinary paid and adjacent controls without payment,
  using the actual post-alias state. Charged settlement and package/release
  gates stay open. Native Linux headless evidence does not close GUI/audio.

## Native paid and adjacent controls, partial matrix

- `run-paid-controls.py --name coinline-emu-native-paid-controls-1726` ran
  through MSYS2 from the actual post-alias state, runtime `904ad4ac`, tool
  `992178c7`, fixed backend `01ad8b27`, prepared tuple
  `8517b37bfe1519169b517d33968aa43a07f4bc8a71579414f951270ed5f245f5`.
  Actual launch was 17:26:48.624075 UTC, cleanup 17:29:59.266208 UTC,
  controller/container zero. Both owners explicitly received quiet release.
- Native speed was 100.00 percent over 187 emulated seconds. The ordinary
  paid input first requested a card or rating, then displayed a USD0.03
  deposit. Actual NCC request omitted the entered leading national digit;
  backend independently confirmed Allowed/0.03 for those transmitted digits.
  Its earlier 0.05 static API quote used different, leading-digit input.
- Physical line outpulses by the four calls were NCC-loopback, empty, empty,
  NCC-loopback. No target voice digits, SIP dialog or payment input occurred.
  All 20 installed reference bodies and CRCs remained unchanged, including
  the downloaded MT92 target. All four hangups returned to idle graphics.
- First adjacent control displayed No access. Short adjacent displayed an
  incomplete-number/correction prompt and later requested hangup. It is not
  an explicit denial pass. Long adjacent reached rating then Can't Rate Call;
  actual host normalized lookup was DeniedUnknownPrefix. It is not a paid pass.
  Backend is reconciling its existing national-prefix restoration selection,
  currently false. No rule, tariff or terminal state was changed for equality.
- Reviewed summary is
  `build-auth-runs/coinline-emu-native-paid-controls-1726/native-paid-controls-summary.json`,
  SHA-256 `7e6943d3c7382fbf5edc3d454f10bd2598ac8a42b292486e13dff513726dce6f`.
  The ordinary payment boundary passed; the initial expected control matrix
  did not. PAY-01 charged settlement is the next shared native gate and needs
  the backend's concrete versioned instrument/profile/provider contract.

## Existing card fixture and rated-CDR preparation

- The unchanged synthetic magnetic fixture is privately exported under
  `build-auth-inputs/paid-card-fixture-v1/`. Exact fixture SHA is
  `a001ce037146adbcdd84c8948e92c513149f1cef947423e57c22bec0a0fc8e69`;
  handoff SHA is
  `372423e25ea2b42472653e8cc7fa7a80553becf22719b720e4d0876cd2cf304d`.
  This preserves existing reader encoding and makes no new payment claim.
- Matching native consumer and retained MT26 inspection found the rated
  credit-card CDR option disabled: offset 8 is 0x0f, option mask 0x40.
  The option gates native rate/authorization coordination and current-period
  charge accumulation on established magnetic-call termination. MT53 copies
  the actual accumulator. Waiting longer without this supported option is
  not a general remedy for an MT2-only zero-charge result.
  Source/config audit SHA is
  `c805def453e19840efce5226350050a9acf4c5f8295cfc1bfa413992c8715188`,
  `build-auth-runs/native-card-rating-source-audit-v1.json`.
  Backend owns the separate product-authored MT26 candidate and normal NCC;
  no terminal state or CDR amount is patched.
- External profile v1 binds explicit unchanged fixture files to the selected
  mapped program SHA and feeds the existing magnetic/contact device inputs.
  Package and native acceptance launchers share the loader. Classification
  metadata cannot replace the manifest and no payload encoder was added.
- Targeted regressions passed 28 tests. Full fixture suite passed 106 with
  the existing POSIX-only SIGTERM case skipped on Windows; its separate
  Ubuntu real-socket result remains preserved. Actual Ubuntu package launcher
  preflight accepted the matching external profile and rejected a wrong
  program binding, exits 0/1. Preflight report SHA is
  `72c0c01a07e74b74a8a441cb70488802566b07df9921f2f9047d97e13be94bf4`,
  `build-auth-runs/external-card-profile-preflight-v1/report.json`.
- Current private manifest SHA is
  `5f84ca8afe4289777340e6efe7142ba187e76df86700353149135277f913f493`.
  Native reader/auth/rate/answer/positive-MT53/capture and reconnect remain
  open until the checked isolated backend/instrument candidate is ready.

## External-profile Linux candidate

- PR46 source `f8ab714ad4849a9f83bcbb91ca25e2326d84e728` produced an
  unpublished public-input-free Linux archive with the normal packager:
  `coinline-emu/build/dist/alpha-candidates/f8ab714a/local/linux/CoinLine-Emulator-OEM-Linux-x64-20261130T174422.743490Z.tar.gz`.
  Length is 18,750,536 bytes; SHA-256 is
  `7eab6d9bdd503a3f3f726710e13ed2efbf5b0a9a28cc8de0a203b6cacdb79798`.
  All 65 internal manifest entries passed. Emulator, native media worker and
  controller match their previously qualified byte identities exactly.
- Qualification image is
  `ee4b1ae365572e14e36821082565b2ad2f12a7f1ada4c348b909fbc7e308313d`.
  Source archive SHA is
  `d5d3aa6f51e77fb6c6854fab3a2f644da48adc528386a20d5568958300a42e2d`.
  Runtime remains on the prior pinned Ubuntu/SIP environment, with the new
  package/source overlaid and no private inputs included.
- Actual image file checks and package launcher preflights accepted the
  matching external profile and rejected the wrong program, exits 0/1.
  Report `build-auth-runs/profile-runtime-image-f8/report.json` has SHA
  `50b8ca56b3866cb5ca2b479a9d959e2aeb18571b57a80f98a557edbc3527a8ba`.
  Package integrity and preflight remain separate from native payment and
  ordinary display/audio acceptance.
- Preserve the existing qualified coin-only control. PAY-01 needs a
  separately identified card-capable reserved row plus the existing rated-CDR
  option, normal NCC delivery, and checked isolated merchant readiness.
  No paid call or new assignment is inferred from the authored drafts.

## Selected payment configuration, native result

- Run `coinline-emu-payment-ncc-1840` launched at 18:40:10.869960 UTC and
  completed owned cleanup at 18:43:36.880477 UTC. Both service owners were
  explicitly released. Source `f8ab714a` and backend `14a2cef2` stayed pinned.
- The original two-record batch completed with MT14[26,92], terminal clear
  and peer EOF. The emulator owner reviewed Completed: 02 and the final idle
  screen. All 36 saved bodies/CRCs passed, with only the declared MT26/MT92
  changes and unchanged program/EEPROM. Average speed was 100.00 percent over
  203 emulated seconds; exit was zero.
- Summary `build-auth-runs/coinline-emu-payment-ncc-1840/native-payment-config-summary.json`
  has SHA-256 `19de3713da8e58414799d6a64a100aa534f6735373f85efb1e0798fd1720ac31`.
  See `docs/status/native-payment-config-2026-11-30.md` for installed identities
  and the separate host/configuration receipts. The earlier `1833` attempt
  reached Start but no Start input was sent before its bound; it remains
  incomplete with all 36 records unchanged.
- Poststate battery SHA is
  `75ae28fe7f0762e95db6f91c71efc738718db5878c4f6f759aee1ea4703c6c66`.
  Saved counter is 18 and binary calendar is [126,11,30,18,43,35]. These are
  shutdown observations, not a future authorization ID or proof of a future
  call clock. Natural rating MT36/MT20 and actual CDR start must establish
  same-run freshness during PAY-01. No clock offset or record patch is allowed.
- Authorization was on and capture off. No swipe or voice call occurred.
  The next phase requires the backend's separate checked payment receipt and
  explicit arming contracts bound to the actual authorization, followed by one
  charged call, real positive MT53 retry and independent single-capture proof.
