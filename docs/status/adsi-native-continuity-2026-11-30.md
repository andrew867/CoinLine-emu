# Native ADSI continuity qualification

The graphical direct-PCMU bench completed ten uninterrupted native calls
with unchanged terminal clocks and service deadlines. Each call completed
CONNECT, the registered 211-byte welcome, News, Back, Exit, release and
return to on-hook advertising.

| Observation | Actual result |
| --- | ---: |
| Completed native calls | 10 |
| Checksum-valid native frames | 50 |
| Actual guest UART bytes consumed in order | 6,200 |
| Genuine D1 acknowledgements | 50 |
| Received and forwarded RTP packets | 4,220 |
| Active-signal PCM underruns | 0 |
| Decoder framing errors | 0 |
| Worker rejections, invalid timestamps, overflow, concealment, starvation and missed deadlines | 0 |
| Recorded whole-run emulation speed | 99.97 to 100.00 percent |

All calls used the same registered program, assembled controller, executable,
native worker, starting storage, settings and physical-input actions. Each
had genuine remote clear and final on-hook evidence. Welcome, News and Back
PNG hashes were identical across all ten calls. The reviewed captures matched
all 11,088 visible dots of their bus-observed display memory.

The bounded UART observer records completed guest reads separately from
driver-side injection. Its actual 620-byte sequence matched injection exactly
in each call. Complete injected frames alone cannot establish guest reads.

Independent wire analysis found ten SIP dialogs, the same 50 valid frames,
50 actual uplink D1 pairs, three menu selections and gateway clear in every
call. The preserved PCAP SHA-256 is
`4d8658fee3859ab30dc3530bf639a85a3972df120d309e5545a7ccf6ffd26362`.
Maximum observed contiguous source packet gap was 22.906262 ms. The decoder's
unrelated lab-fixture criterion was not used as an application pass; actual
frame events and actual uplink tones supplied the evidence.

The corrections handle marked future RTP talkspurts after the prior queue
drains, preserve control-before-PCM ordering, remove a second periodic receive
clock and use a three-packet native input cushion. Windows media and control
threads register with the Audio scheduling task for their lifetime. No host
acknowledgement substitutes for terminal behavior.

Earlier failed and interrupted series remain preserved. Five calls interrupted
by an operator host hold are not counted as the ten-call result. An apparent
partial-text difference was an agent visual reading error; direct PNG hash and
pixel comparisons found identical output. No display patch was made for it.

Reproduction uses `tools/acceptance/adsi_reliability_probe.py` with a local plan
and fresh output directory. The strict report also requires remote clear and
final on-hook state. `--stop-file` stops before the next launch and saves an
incomplete report; its preflight produced zero emulator launches.

An additional real-socket regression reproduced a later-call failure before
media startup: the shared RTP hook retained the first SIP call owner instead
of the owner of the reserved socket. The reservation now carries its current
call owner. Two sequential real SIP dialogs on the same jack each started
their own native worker, delivered PCM and stopped that worker with exit zero.
The test also installs the shared hook before a jack is supplied, which
previously failed with a missing-jack error. This is component evidence for
worker ownership; it does not substitute for consecutive native package calls.

This closes the controlled native repetition gate for the tested graphical
profile, with the same immutable installed state copied into each isolated
call. The extracted package and consecutive calls in one launched emulator
with normal window/audio settings remain separate acceptance. Linux runtime,
authenticated native banking, DLA recovery, alternate INSTALL and regional
cases remain separate gates. Arbitrary host contention and physical equipment
are not established by this controlled bench.
