import socket
import struct
import signal
import sys
import time


def recv_exact(conn: socket.socket, num_bytes: int) -> bytes:
    data = bytearray()
    while len(data) < num_bytes:
        chunk = conn.recv(num_bytes - len(data))
        if not chunk:
            raise ConnectionError("connection closed")
        data.extend(chunk)
    return bytes(data)


def recv_frame(conn: socket.socket) -> bytes:
    header = recv_exact(conn, 4)
    (length,) = struct.unpack("!I", header)
    if length > 10_000_000:
        raise ValueError("frame too large")
    return recv_exact(conn, length)


def send_frame(conn: socket.socket, payload: bytes) -> None:
    header = struct.pack("!I", len(payload))
    conn.sendall(header + payload)


def run_client(host: str = "127.0.0.1", port: int = 6000, messages: int = 5) -> None:
    conn = socket.create_connection((host, port))

    def handle_sigint(_signum, _frame):
        print("\nStopping raw socket client...")
        conn.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"Connected to {host}:{port}")

    with conn:
        for i in range(messages):
            payload = f"hello {i}".encode()
            print(f"[client] sending: {payload!r}")
            send_frame(conn, payload)
            reply = recv_frame(conn)
            print(f"[client] got: {reply!r}")
            time.sleep(0.2)


if __name__ == "__main__":
    run_client()


