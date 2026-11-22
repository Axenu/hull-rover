"""Hull rover Pico firmware (MicroPython, RP2040).

Copy main.py and fw_logic.py to the Pico (e.g. `mpremote cp main.py fw_logic.py :`).
Pin map: docs/electronics.md. Protocol + safety logic: fw_logic.py.

Safety:
  * no valid command for 300 ms -> all DRV8874 asleep, ESC at 1500 us (neutral)
  * hardware watchdog: if this loop stalls for 1 s the Pico resets (outputs
    then come up in the safe state, because pins default to low/neutral)
"""
import sys
import select
import time
from machine import Pin, PWM, ADC, WDT

import fw_logic as fw

# ---------- pins ----------
MOTOR_PINS = ((2, 3), (4, 5), (6, 7), (8, 9))   # (EN/PWM, PH/dir) per motor
MOTOR_PWM_HZ = 20_000
PIN_NSLEEP = 10
PIN_NFAULT = 11
PIN_LED_DIM = 12
LED_PWM_HZ = 1_000
PIN_ESC = 16
ESC_HZ = 50
ENC_PINS = ((18, 19), (20, 21))                  # (A, B) left, right
PIN_LEAK = 22
ADC_IPROPI = (26, 27)
TELEMETRY_PERIOD_MS = 50
REVERSE = (False, True, False, True)             # flip a motor's direction in software
ENC_REVERSE = (False, True)                      # flip encoder sign (L, R): forward must count up

# ---------- hardware setup ----------
nsleep = Pin(PIN_NSLEEP, Pin.OUT, value=0)
nfault = Pin(PIN_NFAULT, Pin.IN, Pin.PULL_UP)
leak_pin = Pin(PIN_LEAK, Pin.IN, Pin.PULL_UP)
heartbeat = Pin(25, Pin.OUT)

motors = []
for en, ph in MOTOR_PINS:
    pwm = PWM(Pin(en))
    pwm.freq(MOTOR_PWM_HZ)
    pwm.duty_u16(0)
    motors.append((pwm, Pin(ph, Pin.OUT, value=0)))

esc = PWM(Pin(PIN_ESC))
esc.freq(ESC_HZ)
esc.duty_ns(fw.ESC_NEUTRAL_US * 1000)

led = PWM(Pin(PIN_LED_DIM))
led.freq(LED_PWM_HZ)
led.duty_u16(0)

adcs = [ADC(Pin(p)) for p in ADC_IPROPI]

# ---------- encoders: x1 decoding on A rising edge (hard IRQ) ----------
# 11 PPR x gearbox at <= 60 rpm output is a few kHz at most, fine for hard IRQs.
enc_counts = [0, 0]


def _make_enc_irq(idx, pin_b):
    step = -1 if ENC_REVERSE[idx] else 1

    def handler(pin_a):
        if pin_b.value():
            enc_counts[idx] -= step
        else:
            enc_counts[idx] += step
    return handler


for i, (a, b) in enumerate(ENC_PINS):
    pa = Pin(a, Pin.IN, Pin.PULL_UP)
    pb = Pin(b, Pin.IN, Pin.PULL_UP)
    pa.irq(trigger=Pin.IRQ_RISING, handler=_make_enc_irq(i, pb), hard=True)


def apply(out):
    nsleep.value(1 if out.enable else 0)
    for i, (pwm, ph) in enumerate(motors):
        m = out.motors[i]
        if REVERSE[i]:
            m = -m
        ph.value(1 if m < 0 else 0)
        pwm.duty_u16(abs(m) * 65535 // fw.MOTOR_FULL)
    esc.duty_ns(out.esc_us * 1000)
    led.duty_u16(out.led * 65535 // fw.LED_FULL)


# ---------- main loop ----------
apply(fw.SAFE)
time.sleep_ms(2000)            # ESC arming: hold neutral for 2 s at power-up
wdt = WDT(timeout=1000)

ctl = fw.Controller()
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
buf = ""
last_out = None
prev_ticks = time.ticks_ms()
mono = 0                       # monotonic ms (ticks_ms wraps after ~12 days)
last_tx = 0

while True:
    wdt.feed()
    t = time.ticks_ms()
    mono += time.ticks_diff(t, prev_ticks)
    prev_ticks = t
    now = mono

    # read whatever is waiting on USB serial, line by line
    while poll.poll(0):
        ch = sys.stdin.read(1)
        if ch in ("\n", "\r"):
            if buf:
                ctl.feed_line(buf, now)
            buf = ""
        elif len(buf) < 120:
            buf += ch
        else:
            buf = ""           # overlong garbage: drop it

    out = ctl.outputs(now)
    if out != last_out:
        apply(out)
        last_out = out

    if now - last_tx >= TELEMETRY_PERIOD_MS:
        last_tx = now
        i_l = fw.ipropi_to_ma(adcs[0].read_u16())
        i_r = fw.ipropi_to_ma(adcs[1].read_u16())
        sys.stdout.write(fw.format_telemetry(
            ctl.last_seq, enc_counts[0], enc_counts[1], i_l, i_r,
            nfault.value() == 0, leak_pin.value() == 0, ctl.age_ms(now)) + "\n")
        heartbeat.toggle()

    time.sleep_ms(2)
