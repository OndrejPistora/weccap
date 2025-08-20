# IPC Examples

Minimal, runnable examples demonstrating three inter-process communication approaches:

- ZeroMQ (REQ/REP)
- Raw TCP sockets (length-prefixed frames)
- Shared memory (multiprocessing.shared_memory)

## Setup

- Optional dependency for ZeroMQ: enable the `examples` extra or install `pyzmq` directly.

```bash
# Using uv
uv pip install .[examples]

# Or install pyzmq only
uv pip install pyzmq
```

## ZeroMQ (REQ/REP)

Terminal 1:
```bash
python examples/ipc/zeromq_rep_server.py
```

Terminal 2:
```bash
python examples/ipc/zeromq_req_client.py
```

## Raw TCP sockets (localhost only in this example)

Terminal 1:
```bash
python examples/ipc/raw_socket_server.py
```

Terminal 2:
```bash
python examples/ipc/raw_socket_client.py
```

## Shared memory

Terminal 1 (writer):
```bash
python examples/ipc/shared_memory_writer.py --name demo_shm --size 1048576
```

Terminal 2 (reader):
```bash
python examples/ipc/shared_memory_reader.py --name demo_shm
```

Press Ctrl+C to stop. The writer unlinks the shared memory on exit.


