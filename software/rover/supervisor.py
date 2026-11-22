"""Rover safety supervisor: turns the operator's Command into what the Pico
gets, applying every software safety rule in one place (pure logic, tested).

Rules, in priority order:
  1. Pico link down               -> outputs irrelevant, reported as failsafe "pico"
  2. No ground command for cmd_timeout_s -> safe stop, disarm ("link timeout")
  3. Leak or driver fault         -> safe stop, LATCHED until the operator
                                     sends armed=False (and the cause is gone)
  4. Not armed                    -> motors and thruster off (lights allowed)
  5. Armed                        -> pass through, thrust ramped up gently and
                                     scaled down if the bus current is too high
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from common.protocol import Command, seq_newer


@dataclass
class SupervisorConfig:
    cmd_timeout_s: float = 0.5
    thrust_rate_up: float = 1.0        # full thrust reached in >= 1 s
    bus_current_limit_a: float = 18.0
    limiter_gain: float = 2.0          # scale drop per second per unit relative overcurrent
    limiter_recover: float = 0.25      # scale recovery per second when under the limit
    limiter_min: float = 0.1
    esc_direction: int = +1            # +1/-1: which ESC direction pushes toward the hull
    esc_deadband_us: int = 25          # smallest useful pulse offset from neutral
    esc_span_us: int = 400             # 1500 +/- 400 = full scale


@dataclass
class PicoCommand:
    motors: tuple                      # 4 ints, -1000..1000: drive L, drive R, brush L, brush R
    esc_us: int
    led: int                           # 0..1000


@dataclass
class SensorState:
    bus_a: float = float("nan")
    leak: bool = False
    driver_fault: bool = False
    pico_ok: bool = True


SAFE_PICO = PicoCommand((0, 0, 0, 0), 1500, 0)


class Supervisor:
    def __init__(self, cfg: SupervisorConfig | None = None):
        self.cfg = cfg or SupervisorConfig()
        self.cmd = Command()
        self.last_rx: float | None = None
        self.latched: str = ""           # "leak" / "driver fault" until cleared
        self.thrust_out = 0.0            # ramped thrust actually applied (0..1)
        self.thrust_scale = 1.0          # current limiter (0..1)
        self.last_step: float | None = None
        self.armed = False
        self.failsafe = ""

    # ---- inputs ----
    def on_command(self, cmd: Command, now: float) -> bool:
        """Accept a decoded command if it is newer than the last one. After a
        link timeout any sequence number is accepted (the ground app may have
        restarted and begun counting from zero again)."""
        timed_out = self.last_rx is None or now - self.last_rx > self.cfg.cmd_timeout_s
        if not timed_out and not seq_newer(cmd.seq, self.cmd.seq):
            return False
        self.cmd = cmd
        self.last_rx = now
        if not cmd.armed and self.latched:
            self.latched = ""            # operator acknowledged by disarming
        return True

    # ---- one control step ----
    def step(self, now: float, s: SensorState) -> PicoCommand:
        dt = 0.0 if self.last_step is None else max(0.0, now - self.last_step)
        self.last_step = now
        self._update_limiter(s.bus_a, dt)

        reason = ""
        if not s.pico_ok:
            reason = "pico"
        if self.last_rx is None or now - self.last_rx > self.cfg.cmd_timeout_s:
            reason = reason or "link timeout"
        if s.leak:
            self.latched = "leak"
        elif s.driver_fault and not self.latched:
            self.latched = "driver fault"
        reason = reason or self.latched

        if reason:
            self.failsafe = reason
            self.armed = False
            self.thrust_out = 0.0
            led = 0 if reason == "link timeout" else int(self.cmd.led * 1000)
            return PicoCommand((0, 0, 0, 0), 1500, led)

        self.failsafe = ""
        self.armed = self.cmd.armed
        led = int(round(self.cmd.led * 1000))
        if not self.armed:
            self.thrust_out = 0.0
            return PicoCommand((0, 0, 0, 0), 1500, led)

        # thrust: ramp up gently, drop immediately
        target = self.cmd.thrust
        if target > self.thrust_out:
            self.thrust_out = min(target, self.thrust_out + self.cfg.thrust_rate_up * dt)
        else:
            self.thrust_out = target
        motors = tuple(int(round(v * 1000)) for v in
                       (self.cmd.drive_l, self.cmd.drive_r, self.cmd.brush_l, self.cmd.brush_r))
        return PicoCommand(motors, self.esc_pulse(self.thrust_out * self.thrust_scale), led)

    # ---- helpers ----
    def esc_pulse(self, thrust: float) -> int:
        if thrust <= 0.01:
            return 1500
        c = self.cfg
        offset = c.esc_deadband_us + thrust * (c.esc_span_us - c.esc_deadband_us)
        return int(round(1500 + c.esc_direction * offset))

    def _update_limiter(self, bus_a: float, dt: float) -> None:
        if dt <= 0 or bus_a is None or math.isnan(bus_a):
            return
        c = self.cfg
        if bus_a > c.bus_current_limit_a:
            over = (bus_a - c.bus_current_limit_a) / c.bus_current_limit_a
            self.thrust_scale -= c.limiter_gain * over * dt
        else:
            self.thrust_scale += c.limiter_recover * dt
        self.thrust_scale = max(c.limiter_min, min(1.0, self.thrust_scale))
