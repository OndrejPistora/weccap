import signal
import sys
import time

import zmq


def run_server(bind_address: str = "tcp://127.0.0.1:5555") -> None:
    context = zmq.Context.instance()
    socket = context.socket(zmq.REP)
    socket.bind(bind_address)

    def handle_sigint(_signum, _frame):
        print("\nStopping REP server...")
        socket.close(0)
        context.term()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"REP server listening on {bind_address}")

    while True:
        message = socket.recv_string()
        print(f"[server] received: {message}")
        # time.sleep(0.1)
        socket.send_string(f"ack: {message}")


if __name__ == "__main__":
    run_server()


