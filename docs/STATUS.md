# Project status

**Acceptance snapshot: 30 November 2026, firmware recovery updated 4 December 2026.** This page separates machine behavior from component tests, host integration and physical equipment. A record acknowledgment is not proof of an application feature; a successful synthetic transport test is not a live payment or call.

## Terminal families and installation

| Area | Verified | Remaining qualification |
|---|---|---|
| Earlier two-line Multi-Pay | Normal and demo MTR 1.9 cold INSTALL, actual NCC tables, keypad/stripe/coin checks and independent restart | Individual hardware revisions and variants still need their own acceptance |
| Later Multi-Pay | Both tested V1.1 and four tested V1.3 split-flash cases completed INSTALL and warm service | MTR 2.0 case `NCA1X03` is still blocked during required table updates |
| Desk and Card-only | Tested earlier/Desk profiles reached service through the native installation process | Additional variants and card application behavior |
| Coin Basic | Three tested images passed temporary-display INSTALL, restart with display detached and local call | Other hardware configurations |
| Eleven-line graphical | Native graphical controller, 16 exact downloaded bitmap frames, physical softkey input, clock synchronization, cold and retained-state service | Comprehensive production configuration parity |
| Inmate | Profile and candidate catalogued | No runnable image available for native acceptance |

The [firmware acceptance catalog](uat/firmware-acceptance-catalog.md) records 126 identifiers, 85 checked archived files in the original baseline, and 25 of 26 runnable cases with cold INSTALL and in-service restart evidence. The [automated runner](../tools/acceptance/README.md) ties each result to the exact program digest, hardware preset, controller, display, host configuration and retained storage.

For the earlier and later test flows, firmware started with erased EEPROM and blank SRAM. It wrote tables and installation state through emulated hardware and reloaded the resulting storage on a separate launch.

- [Initial end-to-end NCC and INSTALL](status/ncc-install-firmware-stx-handoff-2026-11-23.md)
- [Graphical controller and original profile](status/graphic-vfd-hardware-2026-11-25.md)
- [Full graphical qualification](status/proton-graphical-qualification-2026-11-25.md)
- [Selected downloads and NCC framing audit](status/ncc-audit-remediation-2026-11-26.md)

## Calls, sound and display

| Area | Verified | Remaining qualification |
|---|---|---|
| Line supervision | Native CO detection, answer reversal, handset and remote clearing, New Call behavior | Additional external line interfaces and physical supervision |
| SIP | Real Windows incoming/outgoing media and teardown; actual loopback SIP/RTP and connected DTMF on all three OSes | Physical microphone and external carrier acceptance on Linux/macOS |
| Voiceware | Native ADPCM and stand-alone waveform-element playback; dial, attention and feedback tones, completion interrupt | Unmeasured control/envelope details |
| Two-line / graphical displays | Native VFD rendering and brightness, bitmap transfer, hook-cycle advertising recovery | Additional display modules and host load conditions |
| Regional rating | Earlier native matrix 15/15; later local and national prices, ordinary host quotes and local quarter payment verified after corrections | Later 711/811 service classifications, shortened-number prompt, metered call holding/extension and physical equipment |
| Live ADSI | Independent wire-confirmed CAS/A, CONNECT, registered 211-byte welcome, News/Back/Exit and release; ten isolated native calls consumed 6,200 actual guest bytes with zero active-signal underruns | Extracted-package default launch and consecutive calls in one running instance, authenticated banking and other application menus remain open |
| Local service routes | Exact direct SIP routing, host quotes for 27 free aliases, genuine graphical short-code calls to two services | Remaining individual native extension trials; ordinary graphical paid-call control still fails |

[Host media and platform support](status/cross-platform-host-media-2026-11-27.md) details Windows WinMM and POSIX PortAudio capture, real SIP loopback tests and package validation. [ADSI navigation](status/connected-dtmf-adsi-welcome-2026-11-25.md), [direct extension routing](status/adsi-direct-lan-routing-2026-11-27.md), [native Voiceware playback](status/voiceware-waveform-2026-11-27.md), [audio reliability](status/host-audio-reliability-2026-11-26.md) and [advertising recovery](status/graphical-ad-hook-resume-2026-11-27.md) contain the more detailed evidence.

[Native ADSI continuity](status/adsi-native-continuity-2026-11-30.md) records the ten-call native and independent wire evidence and its package boundary.

## Coin and card behavior

The [regional tariff qualification](status/regional-rating-qualification-2026-11-27.md) records the independent two-line and graphical checks, ordinary NCC rate replies, and remaining service-code gates.

| Area | Verified | Remaining qualification |
|---|---|---|
| Coin validator and escrow | Physical gate motion, coin/reject/refund path, full/jam response and retained box contents | Unmeasured mechanical timing and capacity |
| Cashbox accounting | Native quarter-rated local call, matching record, collection report and empty replacement box | Additional terminal families and reconciliation cases |
| Magnetic stripe | Native swipe/reader checks; a prior local call received a simulated provider authorization and returned to service | Separate ShadyBank end-to-end lab authorization and CDR reconciliation |
| Smart card / modules | Native synchronous contact and persistence tests; generic asynchronous T=0/T=1 transport; distinct internal socket diagnostics | Historical issuer application and protected SAM behavior are not established |
| Virtual card wallet | Native magnetic entry, read and withdrawal indicators; independent contact insert/remove; selection lockout while occupied; primary synthetic contact memory retained across selection and restart | Additional funded synthetic account qualification is independent of reader operation |
| Simulated purse | Independent local nonredeemable ledger and accounting test vectors | Not a historical chip-card payment application |
| Forgotten card | Native reminder display and removal recovery on tested configurations | Audible hardware alarm in the eligible card condition |

Only synthetic instruments are used for payment qualification. A bank reservation is not a captured purchase. The prior ShadyBank integration separately verified one five-cent simulated reservation and its release; native terminal approval, rated connection and settlement are independent gates.

- [Native coin and cashbox evidence](status/coin-cashbox-qualification-2026-11-26.md)
- [Card and payment qualification](status/smartcard-contact-2026-11-25.md)
- [Native contact transport](status/smartcard-native-transport-2026-11-25.md)
- [Simulated purse model](lab-purse.md)

## Firmware storage and recovery

The later-board model includes two persistent NOR flash chips, common SRAM and resident bootstrap address mapping. The corrected owned-lab Linux trial now passes [packet-interruption and same-job reason-2 recovery](status/firmware-interruption-recovery-qualified-2026-12-04.md) under the explicitly accepted backed-up erased-sector criterion. One ordinary MT94 and MT14 preceded the genuine packet-2 interruption; automatic retained recovery completed all 135 approved blocks with full recorded socket/UART equality, balanced NOR operations and the exact planned image. Ordinary NCC established target identity and activated all 36 assigned records, including default record 35. Normal target and separate warm receiver cycles passed, with exact image and record persistence. Final Linux source/package pairing and the actual evidence CLI passed. The original literal unchanged-intermediate comparison and earlier failed runs remain historical failures; other platform and physical qualification retain their separate scope.

[Firmware download qualification correction](status/firmware-download-qualification-2026-11-28.md) records the retracted fixture result and subsequent production evidence. [Remote firmware download and storage](firmware-download-storage.md) records the model and qualification boundaries. [Peripheral handoff evidence](status/peripheral-handoff-implementation-2026-11-25.md) covers other board signals, enclosure warning and data-jack relay probes; unrelated external data-modem sessions remain unqualified.

## Builds and verification

Native Windows x64, Linux x64 and macOS Apple Silicon builds are available through [GitHub Actions](https://github.com/andrew867/CoinLine-emu/actions/workflows/native-release.yml). The public verification suite includes native C++ tests, fixture validation and loopback SIP/media tests. Linux and macOS have native PortAudio capture-adapter tests using a deterministic device fixture. Physical equipment and provider interoperability are tested separately.

- [Build and package](../BUILDING.md)
- [Tests and evidence](../TESTING.md)
- [CI and release procedure](ci-and-release.md)
- [Hardware reference requests](../specs/hardware/hardware-reference-request-checklist.md)
