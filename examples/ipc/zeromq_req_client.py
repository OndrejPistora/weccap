import signal
import sys
import time

import zmq


def run_client(connect_address: str = "tcp://127.0.0.1:5555", messages: int = 5) -> None:
    context = zmq.Context.instance()
    socket = context.socket(zmq.REQ)
    socket.connect(connect_address)

    def handle_sigint(_signum, _frame):
        print("\nStopping REQ client...")
        socket.close(0)
        context.term()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"REQ client connected to {connect_address}")

    for i in range(messages):
        payload = f"hello {i}"
        print(f"[client] sending: {payload}")
        socket.send_string(payload)
        reply = socket.recv_string()
        print(f"[client] got: {reply}")
        time.sleep(0.2)


if __name__ == "__main__":
    run_client()


