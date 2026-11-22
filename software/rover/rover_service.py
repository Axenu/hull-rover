"""Hull rover onboard service (Raspberry Pi 5).

  ground --UDP 5600 (Command)--> this service --USB serial--> Pico
  ground <--UDP 5601 (Telemetry)-- this service <-- Pico, I2C sensors

Control loop at 50 Hz: latest command -> Supervisor (safety rules) -> Pico.
Run:  python3 -m rover.rover_service   (from software/), or the systemd unit.
"""
from __future__ import annotations

import argparse
import logging
import signal
import socket
import time

from common.protocol import CONTROL_PORT, GROUND_IP, TELEMETRY_PORT, Command, Telemetry
from rover.pico_link import PicoLink
from rover.sensors import Sensors
from rover.supervisor import SensorState, Supervisor, SupervisorConfig

LOOP_HZ = 50
TELEMETRY_HZ = 10
log = logging.getLogger("rover")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--serial", default="/dev/ttyACM0")
    ap.add_argument("--ground", default=GROUND_IP, help="telemetry destination (default: last command sender)")
    ap.add_argument("--current-limit", type=float, default=18.0)
    ap.add_argument("--esc-direction", type=int, choices=(-1, 1), default=1)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    sup = Supervisor(SupervisorConfig(bus_current_limit_a=args.current_limit,
                                      esc_direction=args.esc_direction))
    pico = PicoLink(args.serial)
    sensors = Sensors()

    rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    rx.bind(("0.0.0.0", CONTROL_PORT))
    rx.setblocking(False)
    tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    ground = args.ground

    running = True

    def stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    pico_seq = 0
    tel_seq = 0
    next_tel = 0.0
    last_reason = None
    period = 1.0 / LOOP_HZ
    log.info("rover service up: control :%d, telemetry -> %s:%d", CONTROL_PORT, ground, TELEMETRY_PORT)

    while running:
        t0 = time.monotonic()

        # drain all waiting command datagrams, keep the newest valid one
        while True:
            try:
                data, addr = rx.recvfrom(4096)
            except BlockingIOError:
                break
            cmd = Command.decode(data)
            if cmd and sup.on_command(cmd, t0):
                ground = addr[0]

        pt, pico_ok = pico.latest()
        sr = sensors.get()
        state = SensorState(bus_a=sr.bus_a,
                            leak=bool(pt and pt.leak),
                            driver_fault=bool(pt and pt.fault),
                            pico_ok=pico_ok)
        out = sup.step(t0, state)
        pico_seq += 1
        pico.send(pico_seq, out)

        if sup.failsafe != last_reason:
            log.warning("failsafe: %s", sup.failsafe or "cleared")
            last_reason = sup.failsafe

        if t0 >= next_tel:
            next_tel = t0 + 1.0 / TELEMETRY_HZ
            tel_seq += 1
            tel = Telemetry(seq=tel_seq, t=time.time(), armed=sup.armed, failsafe=sup.failsafe,
                            bus_v=sr.bus_v, bus_a=sr.bus_a, thrust_limit=round(sup.thrust_scale, 3),
                            enc_l=pt.enc_l if pt else 0, enc_r=pt.enc_r if pt else 0,
                            motor_a_l=pt.i_l_ma / 1000 if pt else float("nan"),
                            motor_a_r=pt.i_r_ma / 1000 if pt else float("nan"),
                            driver_fault=state.driver_fault, leak=state.leak,
                            box_temp_c=sr.box_temp_c, box_rh=sr.box_rh,
                            roll=sr.roll, pitch=sr.pitch, yaw=sr.yaw, pico_ok=pico_ok,
                            extra={"esc_us": out.esc_us})
            try:
                tx.sendto(tel.encode(), (ground, TELEMETRY_PORT))
            except OSError:
                pass

        time.sleep(max(0.0, period - (time.monotonic() - t0)))

    pico.close()
    log.info("rover service stopped")


if __name__ == "__main__":
    main()
