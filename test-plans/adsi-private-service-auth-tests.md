# Private service admission and native banking checks

Run the portable-profile suite and the real UDP SIP/RTP suite using the pinned
SIP environment. Build the native media helper and set
`COINLINE_MEDIA_WORKER_TEST` when running all line-jack tests.

- Confirm the default direct route sends no REGISTER or Authorization.
- Admit a real 401/MD5 dialog and a 407/SHA-256 dialog. Verify the independent
  peer's digest check, incremented CSeq, new branch, PCMU, real received audio,
  in-band A, ACK and clean BYE.
- Duplicate the original challenge and confirm reuse of the authenticated
  transaction. Reject a challenge to a wrong-password retry without looping.
- Reject missing configuration, empty secret references and unsupported
  schemes or algorithms. Keep values out of serialized route data.
- Exercise two calls on one jack after the shared hook was installed by a
  different owner. Each actual helper must deliver PCM and stop with exit zero.

For native acceptance, record exact emulator, worker, controller, program,
initial storage, private configuration and service image identities. Use one
Docker daemon and a reachable private gateway/media address on its shared
network. Keep member inputs, raw media, SIP authentication headers and logs
private. The emulator owner alone runs the terminal.

Log in through genuine terminal input, inspect balance and history, cancel a
bounded transfer and verify no posting, then confirm a transfer and compare
its one debit/credit and operation identity against the real external ledger.
Do not invent or blindly regenerate an operation identity on a timeout.
Repeat in the same running terminal with retained state. Only after clearing
the call may the service owner restart the relevant services for persistence
checks. Record observed screens, genuine acknowledgements, release/on-hook
and a successful later call.

The cancellation witness must execute directly within the harness, followed
by a live-call check before confirmation input. Do not wait for a chat reply
while the application's existing menu timeout runs. A snapshot filename is
only a phase marker; inspect the actual displayed content and correlate it
with the independent ledger. If a call clears before confirmation, preserve
the failure and reconcile the ledger before any later transfer attempt.

Source `904ad4ac` passed the scoped admitted-alias two-call workflow and a
read-only native warm call after retained bank-stack/application restart.
The [dated native status](../docs/status/adsi-private-service-native-2026-11-30.md)
records exact report hashes, native frame/acknowledgement counts, performance,
screen review and the earlier failed continuation. These results establish
that scoped route on the recorded candidate. The final assigned bank aliases
must still arrive over genuine NCC, and ordinary package GUI/audio, charged
settlement and the final released tuple retain their separate acceptance.

The Demo browser/container acceptance is owned by Demo and remains separate
from this product's native package qualification. Neither isolated fixtures
nor a standalone SIP client closes that gate.
