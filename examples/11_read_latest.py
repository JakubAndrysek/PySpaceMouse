"""Reading from a slow loop or a background thread.

The SpaceMouse sends about 100 reports per second while moving. ``read()`` takes
one report per call, so a slower loop falls behind and returns stale data.
``read_latest()`` drains the queue and returns the newest state instead.

Here a background thread reads with a 50 ms timeout, so it doesn't busy-wait
while the device is idle and still stops promptly. The main loop runs at 10 Hz.
"""

import threading
import time

import pyspacemouse
from pyspacemouse import AxisConvention


def main():
    with pyspacemouse.open(axis_convention=AxisConvention.HID_Z_UP) as device:
        print(f"Connected to: {device.name}")
        print("Move the SpaceMouse, then let go: values return to zero right away.")
        print("Ctrl+C to exit")

        stop = threading.Event()
        latest = {}
        lock = threading.Lock()

        def reader():
            while not stop.is_set():
                state = device.read_latest(timeout=0.05)
                with lock:
                    latest.update(x=state.x, y=state.y, z=state.z, t=state.t)

        thread = threading.Thread(target=reader, daemon=True)
        thread.start()
        try:
            while True:
                with lock:
                    snapshot = dict(latest)
                if snapshot:
                    print(f"x={snapshot['x']:+.2f} y={snapshot['y']:+.2f} z={snapshot['z']:+.2f}")
                time.sleep(0.1)  # Simulate a 10 Hz consumer loop
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            thread.join()


if __name__ == "__main__":
    main()
