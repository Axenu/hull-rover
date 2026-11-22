"""Gamepad -> Command mapping (pure logic, tested). Xbox-style layout:

  Left stick Y      forward / back            Right stick X   turn
  Left trigger      precision mode (40 % speed)
  Right trigger     thruster (push toward the hull)
  START             ARM (only while the right trigger is released)
  B or BACK         DISARM (always works)
  X                 brushes on/off            LB / RB   brush speed - / +
  D-pad up / down   lights + / -
  Y                 reverse brush direction

Drive is arcade-mixed into left/right track speeds. Brushes counter-rotate
(brush_r = -brush_l) so their reaction torques cancel.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from common.protocol import Command


def deadzone(x: float, dz: float = 0.08) -> float:
    if abs(x) < dz:
        return 0.0
    sign = 1.0 if x > 0 else -1.0
    return sign * (abs(x) - dz) / (1.0 - dz)


def expo(x: float, k: float = 0.3) -> float:
    """Blend of linear and cubic: finer control near centre, full scale kept."""
    return (1 - k) * x + k * x ** 3


def arcade_to_tank(throttle: float, turn: float) -> tuple[float, float]:
    left, right = throttle + turn, throttle - turn
    m = max(1.0, abs(left), abs(right))
    return left / m, right / m


def trigger01(raw: float) -> float:
    """SDL triggers rest at -1 and go to +1; map to 0..1."""
    return max(0.0, min(1.0, (raw + 1.0) / 2.0))


@dataclass
class MapperState:
    armed: bool = False
    brushes_on: bool = False
    brush_speed: float = 0.5
    brush_dir: int = 1
    led: float = 0.0
    seq: int = 0
    prev_buttons: set = field(default_factory=set)


class ControlMapper:
    BRUSH_STEP = 0.125
    LED_STEP = 0.1
    PRECISION = 0.4

    def __init__(self):
        self.s = MapperState()

    def update(self, axes: dict, buttons: set, connected: bool = True) -> Command:
        """axes: lx, ly, rx, lt, rt (raw SDL values); buttons: names pressed now."""
        s = self.s
        pressed = buttons - s.prev_buttons        # rising edges
        s.prev_buttons = set(buttons)
        rt = trigger01(axes.get("rt", -1.0))

        if not connected or "b" in buttons or "back" in buttons:
            s.armed = False
        elif "start" in pressed and rt < 0.05:
            s.armed = True

        if "x" in pressed:
            s.brushes_on = not s.brushes_on
        if "lb" in pressed:
            s.brush_speed = max(self.BRUSH_STEP, s.brush_speed - self.BRUSH_STEP)
        if "rb" in pressed:
            s.brush_speed = min(1.0, s.brush_speed + self.BRUSH_STEP)
        if "y" in pressed:
            s.brush_dir = -s.brush_dir
        if "dpad_up" in pressed:
            s.led = min(1.0, round(s.led + self.LED_STEP, 3))
        if "dpad_down" in pressed:
            s.led = max(0.0, round(s.led - self.LED_STEP, 3))

        throttle = expo(deadzone(-axes.get("ly", 0.0)))   # stick up is negative in SDL
        turn = expo(deadzone(axes.get("rx", 0.0)))
        if trigger01(axes.get("lt", -1.0)) > 0.5:
            throttle *= self.PRECISION
            turn *= self.PRECISION
        left, right = arcade_to_tank(throttle, turn)

        b = s.brush_speed * s.brush_dir if s.brushes_on else 0.0
        s.seq = (s.seq + 1) & 0xFFFFFFFF
        if not connected:
            return Command(seq=s.seq, led=s.led, armed=False).clamped()
        return Command(seq=s.seq, drive_l=left, drive_r=right, brush_l=b, brush_r=-b,
                       thrust=rt, led=s.led, armed=s.armed).clamped()
