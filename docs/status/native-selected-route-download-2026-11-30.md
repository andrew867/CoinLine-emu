# Native selected route-table delivery

An installed registered graphical terminal completed a normal maintenance
MT44 request against the isolated backend. The original attempt exposed a
host schedule-selection defect: the queued selected record was skipped and
a different full batch began. That attempt ended at its bound, and its
partial acknowledgements and unchanged native reference bodies remain
preserved separately.

The backend correction passed real PostgreSQL/API/TCP regression before the
native rerun. Runtime source `904ad4ac`, qualification-tool source `992178c7`
and backend source `01ad8b27` were bound separately in the recorded tuple.
The rerun used actual physical maintenance inputs and a transparent loopback
TCP forward. It generated no protocol responses or reconnects in that stream.

The host selected the original MT92-only batch, received only its MT14[92],
recorded completion and observed terminal clear followed by peer EOF. The
terminal persisted the exact assigned 3061-byte MT92 with matching stored
CRC and SHA-256:
`9fccd6a278661c701ca225e161b552a360c81083d01e0d319ce8fd7e6bf8e949`.
The other 19 reference record bodies and CRCs remained unchanged. Active
program flash and EEPROM also retained their starting hashes.

The terminal displayed `Completed:02`; this success display includes the
configured terminal type, which was 02. Cabinet close returned it to the
service-ready `Please lift receiver` screen. The run completed at 100.00
percent over 187 emulated seconds and exited cleanly. The protocol-bearing
connection recorded natural EOF in both directions. A later zero-byte
connection also closed and was corroborated as unbound with no frames or
additional batch; it is not qualified as a reporting dialogue.

Emulator-owner summary SHA-256:
`3314af1852e1614bf4512ecec4804a8cc4c46494eb17747cdf841b425193a923`.
Independent host receipt SHA-256:
`3bcdbd75fea522f10820835ae46e69c5cfce0f4e63c07a2b5ecff01597adc22f`.

This qualifies retained-state selected MT92 delivery. Actual intended-alias
calls, the unchanged ordinary paid-call control, cold INSTALL, charged native
settlement and final package/Demo release acceptance remain separate gates.
