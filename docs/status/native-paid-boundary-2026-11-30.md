# Native paid-call boundary, 30 November 2026

The emulator owner ran four physical no-payment controls from the actual
NCC-installed state. The ordinary paid call reached a genuine USD0.03 deposit
prompt. Its only physical outpulse was the manager loopback for rating;
the requested voice destination was not outpulsed. Backend independently
confirmed the actual normalized request and Allowed/0.03 response. The
earlier static 0.05 API quote used a different, leading-digit input and is
retained separately. No rate was changed to make the results agree.

One adjacent number displayed No access. The short adjacent number remained
in incomplete-number correction and then requested hangup, so it is not an
explicit denial result. The long adjacent number reached Can't Rate Call;
backend confirmed DeniedUnknownPrefix for its transmitted normalized digits.
This differs from the earlier static paid-control lookup. Backend owns
reconciliation of its existing national-prefix restoration selection.

No payment, transfer, target voice outpulse or SIP dialog occurred. All four
hangups returned to idle graphics. All 20 retained record bodies and CRCs
matched their references, including the downloaded MT92 target. The Linux
headless run reported 100.00 percent over 187 emulated seconds and exited
zero. The original expected control matrix remains partially verified.

Private summary:
`build-auth-runs/coinline-emu-native-paid-controls-1726/native-paid-controls-summary.json`,
SHA-256 `7e6943d3c7382fbf5edc3d454f10bd2598ac8a42b292486e13dff513726dce6f`.
Raw screens, requests and state remain outside git. Runtime `904ad4ac`,
forwarding tool `992178c7` and backend `01ad8b27` are separate source tuples.

The ordinary no-payment boundary passed. A positive charged native MT53,
authorization/hold/capture with duplicate and reconnect controls, ordinary
package GUI/audio and the remaining release gates still require actual
qualification.
