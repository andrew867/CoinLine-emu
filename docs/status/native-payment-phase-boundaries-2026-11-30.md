# Native payment phase boundaries

The current candidate has not passed charged-call acceptance. Three distinct
native failures remain preserved in local evidence.

- An approved authorization reached a local voice route whose explicitly
  configured credential was lost while constructing the child environment.
  Commit `7ec593a3` preserves selected credential references in both launch
  paths. The regression suite and extracted Linux package checks pass. A
  subsequent native answered call is still required to qualify that correction.
- A card presented before the destination produced a formatted authorization
  request with zero destination digits. The unchanged fixture matched; the
  provider declined the unsupported phase before creating a bank hold.
  Card-first validation remains a separate open provider contract.
- In the separately declared dial-then-card mode, the terminal displayed the
  positive payment prompt before one card presentation. It subsequently showed
  the restart prompt without sending an authorization request. Two rating
  exchanges occurred, with no SIP answer, uploaded call record or bank capture.

The last run ended normally at 19:53:03.497612 UTC. The emulator owner reviewed
the restored idle display. All 36 installed record hashes and CRCs matched the
downloaded configuration, and the program and EEPROM identities were preserved.
The backend independently confirmed no new authorization, hold or purchase.

The restart screenshot has a preserved modification timestamp of
19:50:57 UTC, before the second host quote was generated at
19:51:05.605343 UTC. This does not identify the exact guest state transition,
but it prevents attributing that screen to the later response. Modem wire
summaries establish receive delivery, not guest parsing or rate acceptance.

The installed user-inactivity setting is 3,000 ticks of 10 milliseconds,
or 30 seconds. Source inspection identifies the ordinary inactivity path as
one possible cause of the observed screen. Host quote generation and command
append timestamps cannot establish when the guest armed or expired its timer.
A bounded cardless control subsequently observed the positive rate being
stored, the inactivity state becoming ready at native calendar time 20:07:28,
and the hang-up state becoming active at 20:07:58. The user-interface task had
timer-four expiry set at that transition. The emulator owner reviewed both the
payment screen and resulting restart screen, then the normal idle screen.
The control preserved the configured deadline and performed no card
presentation or financial operation. It ended normally at 20:08:35.803511 UTC,
with all 36 installed records still matching.

This establishes the ordinary timeout path in the diagnostic control. The
earlier card attempt did not record these predicates, so its exact cause
remains a retrospective hypothesis. The next controller must admit card input
from a new quote and actual native payment UI without a manual review pause,
while retaining the configured deadline and recording the admission evidence.

Positive native MT53 reporting, genuine upload reconnect and receipt handling,
uncertain provider response recovery, and exactly one matching bank capture
remain open. Package build success does not close those gates.
