# Private ADSI service authentication

The exact direct-service route may use SIP INVITE Digest admission while
retaining the native PCMU media worker. It must not require REGISTER. The
default route remains unauthenticated with identity `co` and rejects an
authentication challenge. Carrier account configuration remains independent.

An authenticated route supplies `username` and `password_env` together under
`[adsi]`. The latter names an inherited environment variable, never its value.
The launcher rejects missing or empty secrets before starting the emulator.
The CO also checks the reference before starting its SIP endpoint. Route JSON
and serialized settings contain only the reference. Public example files and
evidence must not contain credentials or synthetic member secrets.

The configured private IPv4 host, exact numeric aliases, PCMU-only offer,
in-band terminal tones, Contact/media endpoint checks and native worker are
unchanged. No failed route may fall through to a carrier. SIP admission does
not replace the application's member card/PIN gate.

A 401 or 407 response is acknowledged. Configured Digest admission supports
MD5 or SHA-256 with the existing `auth` protection and legacy no-qop behavior.
The retry uses a new branch and incremented INVITE sequence. Retransmission
of the original challenge resends the same authenticated transaction. A
challenge to the authenticated retry is rejected without an unbounded loop.
Missing credentials and unsupported schemes or algorithms must not admit a
call. Authentication headers and secret values must not be logged.

Socket reservations carry the current SIP owner. Each call must stop its
own native worker and release its jack writer before another call starts.

Component tests establish signalling and worker behavior only. Native banking
acceptance requires the released external bank, actual terminal input,
reviewed screens and independent ledger evidence, including cancellation,
confirmation, a retained-state second call and coordinated restart.
