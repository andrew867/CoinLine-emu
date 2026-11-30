# Loopback TCP forwarding for native qualification

The POSIX acceptance helper `tools/acceptance/loopback_tcp_forward.py` exposes
one configured lab TCP endpoint on loopback inside the emulator's namespace.
Join that namespace to the intended lab network before starting the emulator.
Use separate helper instances and ports for NCC and the code server.

```sh
mkdir -p build/runs/ncc-forward
python tools/acceptance/loopback_tcp_forward.py \
  --peer lab-ncc --peer-port 4000 --port 4000 \
  --report build/runs/ncc-forward/connections.jsonl \
  --ready build/runs/ncc-forward/ready.json
```

Use a new ready-file path for each run. It is written only after the listener
binds and includes the actual port, including when port zero was requested.
The helper opens the peer connection only when the terminal connects. Bytes
and ordering are preserved in both directions; backpressure is retained.
One direction's real EOF half-closes the opposite writer while reverse data
can continue. Application clear bytes are not interpreted as EOF. The helper
does not create acknowledgements, select jobs or reconnect a broken session.

Each connection records directional byte counts, SHA-256 hashes, observed EOF,
errors and start/end timestamps. It does not store payloads. Counts describe
relayed bytes, not application acceptance. Native table acknowledgements,
persisted state, firmware apply and post-restart service need their own proof.

The per-connection bound defaults to 300 seconds and can be set with
`--session-timeout`; choose the appropriate recorded lab-session bound.
SIGTERM and SIGINT stop the owned listener, cancel active relays, close their
writers and preserve partial receipts. Active relays are canceled before
waiting for server closure, so an idle open peer cannot deadlock shutdown.
This CLI runs on POSIX hosts, including the Linux lab container.

The real-socket regression transfers all byte values in a 256 KiB payload,
checks reverse data after a client half-close, and checks that an owned
SIGTERM preserves a partial receipt within the same three-second bound that
reproduced the cleanup failure. These component checks do not establish native
NCC or code-server acceptance.
