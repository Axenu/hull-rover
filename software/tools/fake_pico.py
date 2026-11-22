"""Simulated Pico on a virtual serial port (Linux/macOS), for trying the tools
without hardware. It runs the real firmware logic (fw_logic: parsing + 300 ms
watchdog) plus a simple motor model for drive L/R (encoders + current).

  python3 -m tools.fake_pico            # prints the port, e.g. /dev/pts/4
  python3 -m tools.motor_test sweep --port /dev/pts/4 --cpr 3000
  python3 -m rover.rover_service --serial /dev/pts/4 --ground 127.0.0.1

Model: 100 % duty = 3000 counts/s (60 rpm at cpr 3000), 50 ms time constant,
current 0.15 A + 0.9 A x duty. Numbers are made up; only the behaviour matters.
"""
import argparse
import os
import pty
import select
import sys
import time
import tty

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "firmware"))
import fw_logic as fw  # noqa: E402

CPS_FULL = 3000.0
TAU = 0.05


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=3600)
    a = ap.parse_args()
    master, slave = pty.openpty()
    tty.setraw(slave)
    print(os.ttyname(slave), flush=True)

    ctl, buf = fw.Controller(), b""
    enc, speed = [0.0, 0.0], [0.0, 0.0]
    t0 = last = time.monotonic()
    last_tx = 0
    while time.monotonic() - t0 < a.seconds:
        now = time.monotonic()
        ms, dt, last = int((now - t0) * 1000), now - last, now
        while select.select([master], [], [], 0)[0]:
            for ch in os.read(master, 1024):
                if ch in (10, 13):
                    if buf:
                        ctl.feed_line(buf.decode(errors="replace"), ms)
                    buf = b""
                elif len(buf) < 120:
                    buf += bytes([ch])
        out = ctl.outputs(ms)
        for i in (0, 1):
            target = out.motors[i] / 1000 * CPS_FULL if out.enable else 0.0
            speed[i] += (target - speed[i]) * min(1.0, dt / TAU)
            enc[i] += speed[i] * dt
        if ms - last_tx >= 50:
            last_tx = ms
            i_ma = [int(150 + abs(m) * 0.9) if out.enable else 0 for m in out.motors[:2]]
            line = fw.format_telemetry(ctl.last_seq, int(enc[0]), int(enc[1]), i_ma[0], i_ma[1],
                                       False, False, ctl.age_ms(ms))
            os.write(master, (line + "\n").encode())
        time.sleep(0.005)


if __name__ == "__main__":
    main()
