import argparse
import signal
import sys
import time
from multiprocessing import shared_memory


def run_writer(name: str, size: int) -> None:
    shm = shared_memory.SharedMemory(name=name, create=True, size=size)
    buffer = shm.buf

    def cleanup():
        try:
            shm.close()
        finally:
            try:
                shm.unlink()
            except FileNotFoundError:
                pass

    def handle_sigint(_signum, _frame):
        print("\nStopping shared memory writer...")
        cleanup()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    print(f"Created shared memory '{name}' with size {size} bytes")
    print("Writing incrementing counters to the beginning of the buffer...")

    counter = 0
    while True:
        # Store a simple 8-byte little-endian counter at the start
        buffer[:8] = counter.to_bytes(8, byteorder="little", signed=False)
        counter = (counter + 1) % (1 << 63)
        time.sleep(0.1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="Shared memory block name")
    parser.add_argument("--size", type=int, default=1024 * 1024, help="Size in bytes")
    args = parser.parse_args()
    run_writer(args.name, args.size)


