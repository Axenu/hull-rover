"""Hull rover wire protocol (ground <-> rover), shared by both ends.

Transport: UDP, one JSON object per datagram.
  ground -> rover : Command   on port CONTROL_PORT, ~20 Hz
  rover  -> ground: Telemetry on port TELEMETRY_PORT, ~10 Hz

Everything received is validated and clamped: a malformed or out-of-range
packet can never command more than full scale, and an unparseable packet is
dropped (the rover then times out to a safe stop).
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field

PROTOCOL_VERSION = 1
CONTROL_PORT = 5600
TELEMETRY_PORT = 5601
ROVER_IP = "192.168.50.2"
GROUND_IP = "192.168.50.1"
MAX_DATAGRAM = 2048


def clamp(x: float, lo: float, hi: float) -> float:
    """Clamp x to [lo, hi]; NaN and infinities become 0 (the safe value)."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(x) or math.isinf(x):
        return 0.0
    return max(lo, min(hi, x))


@dataclass
class Command:
    """Operator command. Ranges: drive/brush -1..1 (fraction of full speed,
    sign = direction), thrust 0..1 (only pushes toward the hull), led 0..1."""

    seq: int = 0
    drive_l: float = 0.0
    drive_r: float = 0.0
    brush_l: float = 0.0
    brush_r: float = 0.0
    thrust: float = 0.0
    led: float = 0.0
    armed: bool = False
    v: int = PROTOCOL_VERSION

    def clamped(self) -> "Command":
        return Command(
            seq=int(self.seq) & 0xFFFFFFFF,
            drive_l=clamp(self.drive_l, -1, 1),
            drive_r=clamp(self.drive_r, -1, 1),
            brush_l=clamp(self.brush_l, -1, 1),
            brush_r=clamp(self.brush_r, -1, 1),
            thrust=clamp(self.thrust, 0, 1),
            led=clamp(self.led, 0, 1),
            armed=bool(self.armed),
            v=PROTOCOL_VERSION,
        )

    def encode(self) -> bytes:
        return json.dumps(asdict(self.clamped()), separators=(",", ":")).encode()

    @staticmethod
    def decode(data: bytes) -> "Command | None":
        """Parse a datagram; None if it is not a valid command."""
        if len(data) > MAX_DATAGRAM:
            return None
        try:
            obj = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(obj, dict) or obj.get("v") != PROTOCOL_VERSION:
            return None
        try:
            seq = int(obj.get("seq", 0))
        except (TypeError, ValueError):
            return None
        return Command(
            seq=seq,
            drive_l=obj.get("drive_l", 0.0),
            drive_r=obj.get("drive_r", 0.0),
            brush_l=obj.get("brush_l", 0.0),
            brush_r=obj.get("brush_r", 0.0),
            thrust=obj.get("thrust", 0.0),
            led=obj.get("led", 0.0),
            armed=obj.get("armed", False) is True,
        ).clamped()


def seq_newer(new: int, last: int) -> bool:
    """True if sequence number `new` is after `last`, with 32-bit wrap-around."""
    return 0 < ((new - last) & 0xFFFFFFFF) < 0x80000000


@dataclass
class Telemetry:
    seq: int = 0
    t: float = 0.0
    armed: bool = False
    failsafe: str = ""            # "" when OK, else the reason (timeout, leak, fault, ...)
    bus_v: float = float("nan")   # INA226, volts
    bus_a: float = float("nan")   # INA226, amps
    thrust_limit: float = 1.0     # current limiter scale applied to thrust (0..1)
    enc_l: int = 0                # drive encoder counts
    enc_r: int = 0
    motor_a_l: float = float("nan")
    motor_a_r: float = float("nan")
    driver_fault: bool = False
    leak: bool = False
    box_temp_c: float = float("nan")
    box_rh: float = float("nan")
    roll: float = float("nan")
    pitch: float = float("nan")
    yaw: float = float("nan")
    pico_ok: bool = False
    v: int = PROTOCOL_VERSION
    extra: dict = field(default_factory=dict)

    def encode(self) -> bytes:
        d = asdict(self)
        # JSON has no NaN; send null instead.
        for k, val in d.items():
            if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
                d[k] = None
        return json.dumps(d, separators=(",", ":")).encode()

    @staticmethod
    def decode(data: bytes) -> "Telemetry | None":
        try:
            obj = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(obj, dict) or obj.get("v") != PROTOCOL_VERSION:
            return None
        t = Telemetry()
        for k in asdict(t):
            if k in obj:
                val = obj[k]
                default = getattr(t, k)
                if val is None and isinstance(default, float):
                    val = float("nan")
                setattr(t, k, val)
        return t
