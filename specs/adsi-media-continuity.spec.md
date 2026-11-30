# ADSI media continuity

## Scope and observable contract

The native terminal receives 8 kHz signed PCM through the line jack, detects
CAS and Bell 202, accepts bytes through its UART, and generates its own DTMF
responses and menu selections. The service uses PCMU RTP with 160 samples per
packet. A passing decoder or transport test alone does not qualify the native
terminal or a portable package.

The registered welcome fixtures are immutable:

| Frame | Bytes | SHA-256 |
| --- | ---: | --- |
| Compact welcome | 192 | `2ec81d075c3ad30a114dd575365cae347f969cd5a6a30eff68ebd15d544060aa` |
| Long welcome | 211 | `2ee129469116bb9886ca365650d4acfb8ea0ff419a0c1464cf197f80afcd24d9` |

The manifest is `fixtures/adsi/registered-frames.json`. Length, checksum, and
hash must pass before waveform generation. A mutable default screen with a
different frame identity is a separate scenario.

## Clock and transport ownership

The emulator owns the analogue sample clock. The native media worker receives
RTP, orders complete packets, and forwards their decoded samples to that
clock. It must not add a second periodic receive playout queue. Its independent
20 ms timer sends microphone audio and genuine requested DTMF toward the
service.

The emulator input cushion starts with three complete packets, 480 samples.
Samples retain their values and order. One late sample must not trigger
another full priming hold; a complete 160-sample starvation interval requires
a new prime. No active CAS or FSK qualification may conceal, repeat, discard,
or invent samples to obtain an acknowledgement.

RTP sequence numbers identify packet order. Timestamps identify sample time.
Within one continuous burst, 160-sample PCMU packets have a 160-sample timestamp
step. Suppressed silence may advance the timestamp without an equivalent
sequence gap. A marked future talkspurt may establish a new timestamp anchor
only after the prior packet queue drains. An unmarked discontinuity, or a
marker that would discard queued active audio, remains an error.

This follows [RFC 3551 section 4.1](https://www.rfc-editor.org/rfc/rfc3551.html#section-4.1).
The worker reports re-anchors separately from invalid timestamps. Silence
without a future packet is not evidence of a lost packet. An actual sequence
hole is bounded, counted, and cannot pass an active-waveform gate.

## Evidence and acceptance

Every native run records the firmware, controller, emulator, worker, and
starting-state hashes. A missing SIP runtime fails before a run directory or
emulator process is created. A terminal-ready idle screen is a prerequisite.

The current-code single-call gate requires:

1. Ordinary physical-input dialing and a distinct answered SIP dialog.
2. CAS/A and checksum-valid CONNECT accepted by the terminal.
3. The exact registered long welcome received through the native UART.
4. Genuine D1 responses, rendered long welcome and News screens, Back, Exit,
   release, and normal idle.
5. Five independently identified downlink frames and three standalone
   selections, distinct from acknowledgement count digits.
6. Zero active-transfer sample loss, framing errors, packet concealment,
   invalid timestamps, queue overflow, or missed worker deadlines.
7. Native execution at normal sample rate, with host and emulated timestamps
   kept separate. Whole-run speed alone does not prove continuity.

Quiet transfer boundaries are reported separately from active FSK intervals.
The final UART stop bit must precede exposed serial-carrier release. Neither
service deadlines nor firmware timers may be changed to obtain a pass.

On Windows, the native worker registers its media and control threads with
the system's Audio scheduling task for the life of each thread. Each thread
reverts that registration before exit. This changes host scheduling only;
the terminal sample rate and service deadlines remain fixed. The acceptance
harness and portable launcher give the emulator and local CO the same host
priority setting.

After the single-call gate, ten consecutive current-code calls must pass.
Any failure resets the consecutive-success count after its cause is corrected.
Then repeat the acceptance using the extracted portable package, its bundled
worker, and its default direct-PCMU selection. Repository-only success does
not close the package gate.
