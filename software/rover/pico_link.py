"""Serial link to the Pico (USB CDC). Formatting/parsing are pure functions
(tested); PicoLink does the I/O with pyserial in a background thread."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from rover.supervisor import PicoCommand


def format_command(seq: int, cmd: PicoCommand) -> str:
    m = cmd.motors
    return "C,%d,%d,%d,%d,%d,%d,%d\n" % (seq & 0x7FFFFFFF, m[0], m[1], m[2], m[3], cmd.esc_us, cmd.led)


@dataclass
class PicoTelemetry:
    seq: int
    enc_l: int
    enc_r: int
    i_l_ma: int
    i_r_ma: int
    fault: bool
    leak: bool
    age_ms: int


def parse_telemetry(line: str) -> PicoTelemetry | None:
    parts = line.strip().split(",")
    if len(parts) != 9 or parts[0] != "T":
        return None
    try:
        n = [int(p) for p in parts[1:]]
    except ValueError:
        return None
    return PicoTelemetry(n[0], n[1], n[2], n[3], n[4], n[5] == 1, n[6] == 1, n[7])


class PicoLink:
    """Owns the serial port. send() is non-blocking; latest() returns the
    newest telemetry and its age. Reconnects automatically."""

    def __init__(self, port: str = "/dev/ttyACM0", baud: int = 115200, stale_s: float = 0.5):
        self.port, self.baud, self.stale_s = port, baud, stale_s
        self._ser = None
        self._lock = threading.Lock()
        self._tel: PicoTelemetry | None = None
        self._tel_time = 0.0
        self._stop = False
        self._thread = threading.Thread(target=self._reader, daemon=True)
        self._thread.start()

    def _open(self):
        import serial  # pyserial
        return serial.Serial(self.port, self.baud, timeout=0.2)

    def _reader(self):
        while not self._stop:
            try:
                if self._ser is None:
                    self._ser = self._open()
                raw = self._ser.readline()
                if raw:
                    t = parse_telemetry(raw.decode("ascii", "replace"))
                    if t:
                        with self._lock:
                            self._tel, self._tel_time = t, time.monotonic()
            except Exception:
                self._ser = None
                time.sleep(0.5)

    def send(self, seq: int, cmd: PicoCommand) -> None:
        ser = self._ser
        if ser is None:
            return
        try:
            ser.write(format_command(seq, cmd).encode("ascii"))
        except Exception:
            self._ser = None

    def latest(self) -> tuple[PicoTelemetry | None, bool]:
        with self._lock:
            ok = self._tel is not None and time.monotonic() - self._tel_time < self.stale_s
            return self._tel, ok

    def close(self):
        self._stop = True
        if self._ser is not None:
            try:
                self._ser.write(b"S\n")
                self._ser.close()
            except Exception:
                pass
