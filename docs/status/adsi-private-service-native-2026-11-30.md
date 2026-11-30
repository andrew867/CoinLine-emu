# Private service admission and native banking

The private direct route supports optional INVITE Digest admission using
`username` and an inherited `password_env` reference. Default routes remain
unauthenticated. Actual UDP tests cover 401/MD5, 407/SHA-256, a duplicated
challenge, wrong or absent credentials, unsupported schemes/algorithms,
PCMU media and release. The merged candidate passed 38 line-jack tests with
the actual native helper and 15 portable-profile tests.

Native testing used the registered graphical profile, assembled controller,
complete installed storage and actual released synthetic bank service. The
intended bank alias was rejected by the retained terminal tables before SIP.
A separately labelled diagnostic mapped an existing admitted alias to the
bank extension without changing or bypassing those tables. Final bank-alias
publication and native NCC delivery remain open.

The admitted-alias prompt run used source `a4d0c210` and the selected public
Linux emulator and worker binaries. It completed real 401/200 admission,
displayed the native card-entry screen, consumed all 149 received bytes and
issued two genuine D1s. There were no framing errors or active-signal PCM
underruns. The worker stopped with exit zero, SIP BYE received 200, and the
terminal ended on-hook at 100.00 percent emulation speed. Summary SHA-256:
`489e652ede32558a27a14fade603cb622eb2cc8a77cccf11b6fdd5657c05cf6e`.

The later member run displayed login, balance, history, transfer confirmation
and return to the menu after Cancel. An independent read-only database
witness verified unchanged balances and transfer count. Confirmation was
withheld until that witness, but the service had already cleared the call.
The subsequent file named `posted.png` displayed `Please hang up`; it is not
posting evidence. Repeated read-only reconciliation found no new posting.
No transfer was retried or replaced.

That full run's final speed was **95.33 percent**, with 14 received frames,
14 genuine D1s, zero active-signal underruns and a clean worker shutdown.
An initial internal handoff incorrectly carried forward the prompt-only
100.00 percent figure; it was corrected from the full run's final log.
Summary SHA-256:
`26127461aa0bbda039fbccc8a3053cdf1be2581ab770a4b452f256b854ab9066`.
These are functional observations, not normal-speed banking qualification.

Independent kernel capture resolved the clear as the existing main-menu
inactivity timeout. The last main-menu count packet was at 14:52:14.701996 UTC;
the next server alert began at 14:53:14.747955 UTC, a 60.045959-second interval
with no application key. GOODBYE, release and BYE followed before the Cancel
SQL witness and later confirmation commands. The bank transfer was never
submitted in that continuation. Wire-report SHA-256 is
`8e8b93f9773e9ebb6e46d93b162800705faf1b5021557822974b423d2fd49326`.

The emulator exited cleanly and all coordinated host holds were released.
The failed continuation and earlier invalid CRLF attempt remain preserved.
The action reader now accepts Windows-authored CRLF files on POSIX. A direct
invocation of the service owner's existing read-only witness CLI was verified
for the next gated bench; service deadlines remain unchanged.

A later run on source `904ad4ac` completed native login, balance/history,
Cancel, one confirmed transfer and a second call in the same running emulator.
The controller took the existing read-only witness directly after Cancel,
checked that the call was still live, and appended one confirmation sequence.
Cancel preserved the ledger. The native posted screen and independent
request-ID/transaction join established exactly one new synthetic transfer.
The second call displayed the updated balance and history; its ledger and
operation audit remained unchanged.

Both calls used the same emulator process and writable state. Two media
workers stopped with exit zero, two remote clears completed and the terminal
returned on-hook. Final speed was 100.00 percent over 332 emulated seconds.
There were 31 checksum-valid serial frames containing 3,814 bytes and 31
genuine D1 responses, with no incomplete frames, framing errors, active-signal
underruns, worker rejection, timestamp errors, overflow, concealment,
starvation or missed deadlines. Actual menu, balance, history, cancellation,
posting and final idle snapshots were reviewed. No dedicated guest RDR trace
was enabled in this run. Summary SHA-256:
`ef59ad28a3cc54b3a50e6ba3b941fc9f05d24ee6f662dc592b36a389fc8a665d`.

The bank DB, Redis, API/TLS and ADSI application were then restarted with
their volumes retained. Gateway and ADSI DB were unchanged. A fresh native
warm start used the actual post-transfer emulator state. Its read-only
login/balance/history call displayed the retained balance and new activity,
completed 10 valid frames containing 1,123 bytes with 10 genuine D1s and no
framing, active-signal or worker errors, then cleared and returned on-hook.
Final speed was 100.00 percent over 115 emulated seconds. Actual before/after
ledger and request rows were unchanged; no new transfer was submitted.
Restart summary SHA-256:
`8e3712f1116d72929d1a2000b2f2bcd15e58e0fa2828f77708486d6865db9eab`.

This qualifies the admitted-alias native two-call and scoped retained-restart
workflows on that exact candidate. Genuine final route assignment and NCC
delivery, charged native settlement, ordinary Windows package GUI/audio and
final Demo acceptance remain open. Earlier failures remain preserved
separately; service deadlines were unchanged.
