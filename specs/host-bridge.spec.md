# Host bridge contract

This spec defines the host-bridge transport contract. See [`../docs/modem-uart-host-bridge.md`](../docs/modem-uart-host-bridge.md) for context. The bridge is the GPL/MIT process boundary documented in [`../docs/license-isolation.md`](../docs/license-isolation.md).

Implementation status: the native terminal defaults to its raw loopback NCC
TCP transport, with a separate central-office line jack. Its opt-in external
data modem uses the [CM-v1 contract](external-modem-bridge.spec.md) and explicit
serial AT or direct SIP/minimodem process adapters. CM-v1 control framing is
local to those processes and is removed before NCC application bytes reach
the external endpoint. It does not use the JSON contract below.

The historical
generic transport and optional JSON side-band contract below describes a
test harness, not the running NCC wire protocol. Its TCP helper resides
under `tests/support/`; WebSocket, named pipe and serial URL variants are not
implemented by that helper. The implemented serial adapter instead selects an
actual configured OS device, not a `serial://` URL.

## Purpose

Move modem UART byte traffic between the emulated terminal and an external endpoint (typically CoinLine Host) without synthesizing any application-layer behavior.

## Historical generic helper transports

| Transport | URL | Modes |
| --------- | --- | ----- |
| TCP | `tcp://host:port` | connect or listen |
| WebSocket | `ws://host:port[/path]` | connect or listen |
| Named pipe | `pipe://name` | listen on Unix sockets / Windows pipes |
| Serial | `serial:///dev/ttyUSB0` or `serial://COM3[,baud]` | direct |

The helper's `tcp://127.0.0.1:5210` listener is a test setting, not the native
board-profile default. The native NCC default is loopback port 4000; the CM-v1
adapter uses a separately allocated loopback port and explicit external settings.

## Wire protocol

The bridge is a transparent byte pipe. UART TX bytes go onto the transport unchanged; transport bytes go into UART RX unchanged.

## Historical optional JSON side-band protocol

When the peer signals support, an out-of-band side-band channel carries modem control signals. Side-band frames are framed JSON with a 4-byte length prefix:

```
+--------+--------+--------+--------+----------------------+
| len[3] | len[2] | len[1] | len[0] |   JSON frame         |
+--------+--------+--------+--------+----------------------+
```

Frame schema:

```jsonc
{
  "type": "control" | "negotiate",
  "ts":   "RFC 3339 UTC",
  "signal": "dcd|cts|rts|dtr|ring",
  "value":  true,
  "version": "1.0"
}
```

Negotiation:

- On TCP/WS connect, the bridge sends a `negotiate` frame.
- If the peer responds with a `negotiate` frame, side-band is enabled.
- Otherwise, side-band is disabled and modem signals follow board-profile defaults.

## Failure modes

| Failure | Behavior |
| ------- | -------- |
| Connection refused | Logged; firmware sees `no_carrier`. |
| Connection drop mid-call | Logged; firmware sees `carrier_lost`. |
| Side-band frame oversized | Connection terminated; logged. |
| Side-band JSON malformed | Connection terminated; logged. |

## Tests

- `tests/integration/test_host_bridge_loopback.cpp`
- `tests/devices/test_modem_ncc_tcp.cpp` (live modem transport failure handling)
- `tests/integration/test_host_bridge_sideband_negotiate.cpp`
- `tests/integration/test_host_bridge_no_sideband_default.cpp`

## Acceptance criteria

- Bytes round-trip with bit-for-bit fidelity.
- Modem control signals propagate when side-band is enabled.
- Defaults apply when side-band is disabled.
- The bridge introduces no protocol behavior beyond byte forwarding and signal propagation.

## License posture

The bridge is the only sanctioned cross-process communication channel between `coinline-emu` (GPL track) and `coinline` (MIT). It carries bytes only; no shared compiled artifact crosses the boundary.

## Cross-references

- [`../docs/license-isolation.md`](../docs/license-isolation.md).
- [`modem-uart-device.spec.md`](modem-uart-device.spec.md).
- [`scenario-runner.spec.md`](scenario-runner.spec.md).
