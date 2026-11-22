"""I2C sensors on the Pi 5 (bus 1). Each sensor is optional: if it is missing
or fails, its values are NaN and the rover keeps running.

  INA226 0x40  bus voltage + total current (external 1.5 mOhm / 50 A-75 mV shunt)
  BME280 0x76  box temperature / humidity / pressure (humidity rise = leak warning)
  BNO085 0x4A  attitude (game rotation vector -> roll/pitch/yaw)
"""
from __future__ import annotations

import math
import threading
import time
from dataclasses import dataclass

NAN = float("nan")


@dataclass
class SensorReadings:
    bus_v: float = NAN
    bus_a: float = NAN
    box_temp_c: float = NAN
    box_rh: float = NAN
    box_hpa: float = NAN
    roll: float = NAN
    pitch: float = NAN
    yaw: float = NAN


class INA226:
    REG_CONFIG, REG_BUS, REG_CURRENT, REG_CAL = 0x00, 0x02, 0x04, 0x05

    def __init__(self, bus, addr=0x40, shunt_ohm=0.0015, current_lsb=0.001):
        self.bus, self.addr, self.lsb = bus, addr, current_lsb
        cal = int(0.00512 / (current_lsb * shunt_ohm))
        self._write(self.REG_CONFIG, 0x4527)   # avg 16, 1.1 ms conversions, continuous
        self._write(self.REG_CAL, cal)

    def _write(self, reg, val):
        self.bus.write_word_data(self.addr, reg, ((val & 0xFF) << 8) | (val >> 8))

    def _read(self, reg, signed=False):
        raw = self.bus.read_word_data(self.addr, reg)
        val = ((raw & 0xFF) << 8) | (raw >> 8)           # INA226 is big-endian
        if signed and val & 0x8000:
            val -= 0x10000
        return val

    def read(self):
        return self._read(self.REG_BUS) * 0.00125, self._read(self.REG_CURRENT, True) * self.lsb


def quat_to_euler(i, j, k, real):
    """Quaternion -> (roll, pitch, yaw) in degrees."""
    roll = math.degrees(math.atan2(2 * (real * i + j * k), 1 - 2 * (i * i + j * j)))
    s = max(-1.0, min(1.0, 2 * (real * j - k * i)))
    pitch = math.degrees(math.asin(s))
    yaw = math.degrees(math.atan2(2 * (real * k + i * j), 1 - 2 * (j * j + k * k)))
    return roll, pitch, yaw


class Sensors:
    """Polls all sensors in a background thread at `rate_hz`."""

    def __init__(self, i2c_bus: int = 1, rate_hz: float = 10.0):
        self.readings = SensorReadings()
        self._lock = threading.Lock()
        self._period = 1.0 / rate_hz
        self._bus_no = i2c_bus
        threading.Thread(target=self._run, daemon=True).start()

    def get(self) -> SensorReadings:
        with self._lock:
            return SensorReadings(**vars(self.readings))

    def _run(self):
        ina = bme = bme_cal = bno = bus = None
        while True:
            r = SensorReadings()
            try:
                if bus is None:
                    from smbus2 import SMBus
                    bus = SMBus(self._bus_no)
                if ina is None:
                    ina = INA226(bus)
                r.bus_v, r.bus_a = ina.read()
            except Exception:
                ina = None
            try:
                import bme280  # pip: RPi.bme280
                if bme_cal is None:
                    bme_cal = bme280.load_calibration_params(bus, 0x76)
                d = bme280.sample(bus, 0x76, bme_cal)
                r.box_temp_c, r.box_rh, r.box_hpa = d.temperature, d.humidity, d.pressure
            except Exception:
                bme_cal = None
            try:
                if bno is None:
                    import board, busio
                    from adafruit_bno08x import BNO_REPORT_GAME_ROTATION_VECTOR
                    from adafruit_bno08x.i2c import BNO08X_I2C
                    bno = BNO08X_I2C(busio.I2C(board.SCL, board.SDA), address=0x4A)
                    bno.enable_feature(BNO_REPORT_GAME_ROTATION_VECTOR)
                r.roll, r.pitch, r.yaw = quat_to_euler(*bno.game_quaternion)
            except Exception:
                bno = None
            with self._lock:
                self.readings = r
            time.sleep(self._period)
