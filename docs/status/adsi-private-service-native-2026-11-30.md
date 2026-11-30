# Private service admission and partial native banking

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

The emulator exited cleanly and all coordinated host holds were released.
The failed continuation and earlier invalid CRLF attempt remain preserved.
The action reader now accepts Windows-authored CRLF files on POSIX. A direct
invocation of the service owner's existing read-only witness CLI was verified
for the next gated bench; service deadlines remain unchanged.

Normal-speed confirmation, same-instance second call, retained restart,
complete final route assignment and final package/Demo acceptance remain
open. Performance and exact teardown cause are under investigation. The
native prompt result does not close those requirements.
