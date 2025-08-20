import argparse
import signal
import sys
import time
from multiprocessing import shared_memory


def run_reader(name: str) -> None:
    shm = shared_memory.SharedMemory(name=name, create=False)
    buffer = shm.buf

    def cleanup():
        try:
            shm.close()
        except FileNotFoundError:
            pass

    def handle_sigint(_signum, _frame):
        print("\nStopping shared memory reader...")
        cleanup()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"Attached to shared memory '{name}'")

    while True:
        value = int.from_bytes(buffer[:8], byteorder="little", signed=False)
        print(f"[reader] counter: {value}")
        time.sleep(0.2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="Shared memory block name")
    args = parser.parse_args()
    run_reader(args.name)


