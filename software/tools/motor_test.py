"""Bench / land-test tool: drives the Pico directly over USB (no Pi, no ground app).

Run from software/ with the Pico firmware running and motor power on:

  python3 -m tools.motor_test monitor                     # live encoder/current/fault readout
  python3 -m tools.motor_test spin --motor 1 --duty 0.3 --time 5
  python3 -m tools.motor_test sweep --motor 1 --cpr 2970  # rpm + current at 25/50/75/100 %, both ways
  python3 -m tools.motor_test stall --motor 1 --duty 1.0  # max 3 s: hold the track, read current/force
  python3 -m tools.motor_test watchdog --motor 1          # stop sending: must stop within 0.6 s

Motors: 1 drive-left, 2 drive-right, 3 brush-left, 4 brush-right.
Encoders and current sense exist for motors 1 and 2 only.
--cpr = encoder counts per OUTPUT-shaft revolution (find it with `monitor` + 10 hand turns).
Ctrl-C always stops the motor (sends "S"; the Pico watchdog stops it anyway after 0.3 s).
Results are appended to land-test-log.csv for docs/land-test.md.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from dataclasses import dataclass

SEND_PERIOD = 0.05            # 20 Hz, well inside the Pico's 300 ms watchdog
RAMP_S = 0.5
STALL_MAX_S = 3.0
WATCHDOG_PASS_S = 0.6           # 0.3 s Pico timeout + coast + 50 ms telemetry resolution


# ---------------- pure helpers (tested in tests/test_all.py) ----------------

def counts_to_rpm(delta_counts: int, dt: float, cpr: float | None) -> float | None:
    """Output-shaft rpm from an encoder delta; None without a known cpr."""
    if not cpr or dt <= 0:
        return None
    return delta_counts / cpr / dt * 60.0


def ramp_duty(duty: float, t: float, hold_s: float, ramp_s: float = RAMP_S) -> float:
    """Trapezoid: ramp up over ramp_s, hold, ramp down over ramp_s; 0 outside."""
    if t < 0 or t > hold_s + 2 * ramp_s:
        return 0.0
    if t < ramp_s:
        return duty * t / ramp_s
    if t <= ramp_s + hold_s:
        return duty
    return duty * (hold_s + 2 * ramp_s - t) / ramp_s


def motor_tuple(motor: int, duty: float) -> tuple:
    """PicoCommand motors tuple with one motor at duty (-1..1)."""
    if motor not in (1, 2, 3, 4):
        raise ValueError("motor must be 1..4")
    d = max(-1.0, min(1.0, duty))
    m = [0, 0, 0, 0]
    m[motor - 1] = int(round(d * 1000))
    return tuple(m)


@dataclass
class Sample:
    t: float
    enc: int
    current_a: float | None
    fault: bool


def stop_time(samples: list[Sample], t_stop: float, still_counts: int = 2) -> float | None:
    """Seconds after t_stop until the encoder is seen standing still (the first
    sample that moved <= still_counts since the previous one). Conservative:
    the true stop lies up to one sample period earlier. None if it never settles."""
    after = [s for s in samples if s.t >= t_stop]
    for a, b in zip(after, after[1:]):
        if abs(b.enc - a.enc) <= still_counts:
            return b.t - t_stop
    return None


def summarize(samples: list[Sample], cpr: float | None) -> dict:
    """Mean rpm (first-to-last), mean/peak current, any fault."""
    if len(samples) < 2:
        return {"rpm": None, "counts_per_s": None, "i_mean": None, "i_peak": None, "fault": False}
    dt = samples[-1].t - samples[0].t
    dc = samples[-1].enc - samples[0].enc
    cur = [s.current_a for s in samples if s.current_a is not None]
    return {
        "rpm": counts_to_rpm(dc, dt, cpr),
        "counts_per_s": dc / dt if dt > 0 else None,
        "i_mean": sum(cur) / len(cur) if cur else None,
        "i_peak": max(cur) if cur else None,
        "fault": any(s.fault for s in samples),
    }


def fmt(x, nd=2):
    return "--" if x is None else f"{x:.{nd}f}"


# ---------------- hardware side ----------------

class Bench:
    def __init__(self, port: str, motor: int):
        from rover.pico_link import PicoLink
        from rover.supervisor import PicoCommand
        self.PicoCommand = PicoCommand
        self.link = PicoLink(port)
        self.motor = motor
        self.seq = 0
        t0 = time.monotonic()
        while not self.link.latest()[1]:
            if time.monotonic() - t0 > 5:
                sys.exit(f"No telemetry from the Pico on {port}. Is main.py running and no REPL attached?")
            time.sleep(0.05)

    def send(self, duty: float):
        self.seq += 1
        self.link.send(self.seq, self.PicoCommand(motor_tuple(self.motor, duty), 1500, 0))

    def sample(self, t0: float) -> Sample | None:
        """The newest telemetry line as a Sample, or None if there is no NEW line
        since the last call (re-reading one line would look like a stopped motor)."""
        tel, ok = self.link.latest()
        if not tel or not ok or tel is getattr(self, "_last_tel", None):
            return None
        self._last_tel = tel
        enc = {1: tel.enc_l, 2: tel.enc_r}.get(self.motor, 0)
        cur = {1: tel.i_l_ma, 2: tel.i_r_ma}.get(self.motor)
        return Sample(time.monotonic() - t0, enc, None if cur is None else cur / 1000, tel.fault)

    def run(self, duty: float, hold_s: float, label: str, cpr, live=True) -> list[Sample]:
        """Trapezoid run; returns the samples taken during the hold."""
        t0 = time.monotonic()
        hold = []
        total = hold_s + 2 * RAMP_S
        next_print = 0.0
        while True:
            t = time.monotonic() - t0
            if t > total:
                break
            self.send(ramp_duty(duty, t, hold_s))
            s = self.sample(t0)
            if s and RAMP_S + 0.2 <= t <= RAMP_S + hold_s:
                hold.append(s)
            if live and s and t >= next_print:
                next_print = t + 0.25
                print(f"  {label} t={t:4.1f}s enc={s.enc:8d} I={fmt(s.current_a)} A"
                      f"{'  FAULT' if s.fault else ''}")
            time.sleep(SEND_PERIOD)
        self.stop()
        return hold

    def stop(self):
        for _ in range(3):
            self.send(0.0)
            time.sleep(0.02)

    def close(self):
        self.stop()
        self.link.close()  # sends "S"


LOG_FIELDS = ["time", "mode", "motor", "duty", "rpm", "counts_per_s", "i_mean", "i_peak",
              "fault", "stop_s", "pass", "note"]


def log_row(row: dict, path="land-test-log.csv"):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS, extrasaction="ignore", restval="")
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["monitor", "spin", "sweep", "stall", "watchdog"])
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--motor", type=int, default=1, choices=[1, 2, 3, 4])
    ap.add_argument("--duty", type=float, default=0.3, help="-1..1")
    ap.add_argument("--time", type=float, default=5.0, help="hold time, s")
    ap.add_argument("--cpr", type=float, default=None, help="encoder counts per output revolution")
    ap.add_argument("--note", default="", help="free text stored in the log")
    a = ap.parse_args()

    if a.motor in (3, 4) and a.mode in ("watchdog",):
        sys.exit("watchdog test needs an encoder: use motor 1 or 2")

    b = Bench(a.port, a.motor)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        if a.mode == "monitor":
            print("Motors asleep. Turn the output shaft by hand; Ctrl-C to quit.")
            t0 = time.monotonic()
            while True:
                tel, ok = b.link.latest()
                if tel:
                    print(f"\r encL={tel.enc_l:8d} encR={tel.enc_r:8d} "
                          f"iL={tel.i_l_ma:5d}mA iR={tel.i_r_ma:5d}mA fault={int(tel.fault)} "
                          f"leak={int(tel.leak)} link={'ok' if ok else 'STALE'}   ", end="", flush=True)
                time.sleep(0.1)

        elif a.mode == "spin":
            hold = b.run(a.duty, a.time, f"M{a.motor} {a.duty:+.2f}", a.cpr)
            s = summarize(hold, a.cpr)
            print(f"\nM{a.motor} duty {a.duty:+.2f}: rpm {fmt(s['rpm'], 1)}  counts/s {fmt(s['counts_per_s'], 0)}"
                  f"  I mean {fmt(s['i_mean'])} A  peak {fmt(s['i_peak'])} A  fault {s['fault']}")
            log_row({"time": stamp, "mode": "spin", "motor": a.motor, "duty": a.duty, **s, "note": a.note})

        elif a.mode == "sweep":
            print(f"{'duty':>6} {'rpm':>7} {'cnt/s':>8} {'I mean':>7} {'I peak':>7} fault")
            for d in (0.25, 0.5, 0.75, 1.0, -0.25, -0.5, -0.75, -1.0):
                hold = b.run(d, 3.0, "", a.cpr, live=False)
                s = summarize(hold, a.cpr)
                print(f"{d:+6.2f} {fmt(s['rpm'], 1):>7} {fmt(s['counts_per_s'], 0):>8} "
                      f"{fmt(s['i_mean']):>7} {fmt(s['i_peak']):>7} {s['fault']}")
                log_row({"time": stamp, "mode": "sweep", "motor": a.motor, "duty": d, **s, "note": a.note})
                time.sleep(0.5)

        elif a.mode == "stall":
            hold_s = min(a.time, STALL_MAX_S)
            print(f"Hold the track/shaft (or pull on the luggage scale) - {hold_s:.1f} s at duty {a.duty:+.2f}")
            for i in (3, 2, 1):
                print(f"  {i}...")
                b.send(0.0)
                time.sleep(1)
            hold = b.run(a.duty, hold_s, f"M{a.motor} stall", a.cpr)
            s = summarize(hold, a.cpr)
            print(f"\nStall: I mean {fmt(s['i_mean'])} A  peak {fmt(s['i_peak'])} A  fault {s['fault']}"
                  f"  (still moved {fmt(s['counts_per_s'], 0)} counts/s)")
            log_row({"time": stamp, "mode": "stall", "motor": a.motor, "duty": a.duty, **s, "note": a.note})

        elif a.mode == "watchdog":
            print("Running at 30 % for 1.5 s, then going silent (no 'S', no zero command)...")
            t0 = time.monotonic()
            samples = []
            while time.monotonic() - t0 < 1.5:
                b.send(0.3)
                s = b.sample(t0)
                if s:
                    samples.append(s)
                time.sleep(SEND_PERIOD)
            t_stop = time.monotonic() - t0
            while time.monotonic() - t0 < t_stop + 1.5:   # keep reading, send nothing
                s = b.sample(t0)
                if s:
                    samples.append(s)
                time.sleep(0.02)
            st = stop_time(samples, t_stop)
            ok = st is not None and st <= WATCHDOG_PASS_S
            print(f"Motor stopped {fmt(st)} s after the last command -> {'PASS' if ok else 'FAIL'} "
                  f"(limit {WATCHDOG_PASS_S} s; Pico timeout 0.3 s + coast)")
            log_row({"time": stamp, "mode": "watchdog", "motor": a.motor, "duty": 0.3,
                     "stop_s": st, "pass": ok, "note": a.note})
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        try:
            b.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
