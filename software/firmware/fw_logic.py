"""Pico firmware logic with no hardware access, so it runs (and is tested)
under CPython as well as MicroPython. main.py does the pin I/O.

Serial line protocol (USB CDC, 115200, newline-terminated ASCII):

  Pi -> Pico  C,<seq>,<m1>,<m2>,<m3>,<m4>,<esc_us>,<led>
                m1..m4  motor command, -1000..1000 (permille, sign = direction)
                        m1 drive-left, m2 drive-right, m3 brush-left, m4 brush-right
                esc_us  thruster pulse width, 1100..1900 (1500 = stop)
                led     LED brightness, 0..1000
              S          stop now (same as a timeout)

  Pico -> Pi  T,<seq>,<encL>,<encR>,<iL_mA>,<iR_mA>,<fault>,<leak>,<age_ms>
                seq     last command seq applied (or -1)
                age_ms  time since that command (watchdog view)
"""

CMD_TIMEOUT_MS = 300      # no valid command for this long -> safe state
ESC_NEUTRAL_US = 1500
ESC_MIN_US = 1100
ESC_MAX_US = 1900
MOTOR_FULL = 1000
LED_FULL = 1000


def _clamp_int(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


class Outputs:
    """What main.py writes to the hardware."""

    def __init__(self, motors=(0, 0, 0, 0), esc_us=ESC_NEUTRAL_US, led=0, enable=False):
        self.motors = tuple(motors)
        self.esc_us = esc_us
        self.led = led
        self.enable = enable      # DRV8874 nSLEEP: False puts all drivers to sleep

    def __eq__(self, other):
        return (self.motors, self.esc_us, self.led, self.enable) == \
            (other.motors, other.esc_us, other.led, other.enable)

    def __repr__(self):
        return "Outputs(%r, esc=%d, led=%d, en=%r)" % (self.motors, self.esc_us, self.led, self.enable)


SAFE = Outputs()


def parse_command(line):
    """Parse one line. Returns ('C', seq, Outputs), ('S',) or None if invalid.
    Values are clamped to their legal ranges."""
    line = line.strip()
    if line == "S":
        return ("S",)
    parts = line.split(",")
    if len(parts) != 8 or parts[0] != "C":
        return None
    try:
        nums = [int(p) for p in parts[1:]]
    except ValueError:
        return None
    seq = nums[0]
    motors = tuple(_clamp_int(m, -MOTOR_FULL, MOTOR_FULL) for m in nums[1:5])
    esc = _clamp_int(nums[5], ESC_MIN_US, ESC_MAX_US)
    led = _clamp_int(nums[6], 0, LED_FULL)
    any_motor = any(m != 0 for m in motors)
    return ("C", seq, Outputs(motors, esc, led, enable=any_motor))


class Controller:
    """Holds the last command and applies the command watchdog."""

    def __init__(self):
        self.last = SAFE
        self.last_seq = -1
        self.last_ms = None

    def feed_line(self, line, now_ms):
        parsed = parse_command(line)
        if parsed is None:
            return False
        if parsed[0] == "S":
            self.last = SAFE
            self.last_ms = None
            return True
        _, seq, out = parsed
        self.last = out
        self.last_seq = seq
        self.last_ms = now_ms
        return True

    def age_ms(self, now_ms):
        if self.last_ms is None:
            return -1
        return now_ms - self.last_ms

    def outputs(self, now_ms):
        """Outputs to apply now: the last command, or SAFE after a timeout."""
        if self.last_ms is None or now_ms - self.last_ms > CMD_TIMEOUT_MS:
            return SAFE
        return self.last


def format_telemetry(seq, enc_l, enc_r, i_l_ma, i_r_ma, fault, leak, age_ms):
    return "T,%d,%d,%d,%d,%d,%d,%d,%d" % (
        seq, enc_l, enc_r, i_l_ma, i_r_ma, 1 if fault else 0, 1 if leak else 0, age_ms)


def ipropi_to_ma(adc_u16, vref=3.3, volts_per_amp=1.12):
    """Pololu DRV8874 carrier: IPROPI ~ 1.12 V/A (450 uA/A into 2.49 k)."""
    v = adc_u16 * vref / 65535
    return int(v / volts_per_amp * 1000)
