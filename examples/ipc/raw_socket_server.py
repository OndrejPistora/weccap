import socket
import struct
import signal
import sys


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


def run_server(host: str = "127.0.0.1", port: int = 6000) -> None:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(1)

    def handle_sigint(_signum, _frame):
        print("\nStopping raw socket server...")
        srv.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"Raw socket server listening on {host}:{port}")

    conn, addr = srv.accept()
    print(f"Accepted connection from {addr}")
    with conn:
        while True:
            payload = recv_frame(conn)
            print(f"[server] received: {payload!r}")
            send_frame(conn, b"ack: " + payload)


if __name__ == "__main__":
    run_server()


