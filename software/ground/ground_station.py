"""Hull rover ground station (runs on the laptop).

  python3 -m ground.ground_station            (from software/)

Window: two camera views (forward, hull) + telemetry + arm/failsafe status.
Gamepad layout: see ground/mapping.py. Keyboard: SPACE = disarm, ESC = quit
(quitting always sends a disarmed stop first).
"""
from __future__ import annotations

import argparse
import math
import socket
import threading
import time

import pygame

from common.protocol import CONTROL_PORT, ROVER_IP, TELEMETRY_PORT, Command, Telemetry
from ground.mapping import ControlMapper

SEND_HZ = 20
# Linux xpad / SDL joystick indices for an Xbox-style pad (check with --show-input).
AXES = {"lx": 0, "ly": 1, "lt": 2, "rx": 3, "ry": 4, "rt": 5}
BUTTONS = {0: "a", 1: "b", 2: "x", 3: "y", 4: "lb", 5: "rb", 6: "back", 7: "start"}


class VideoStream:
    """Reads an RTSP stream in a thread with OpenCV; latest frame as a pygame surface."""

    def __init__(self, url: str):
        self.url, self.frame, self.ok = url, None, False
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            import cv2
        except ImportError:
            return
        while True:
            cap = cv2.VideoCapture(self.url)
            while cap.isOpened():
                ok, img = cap.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                self.frame = pygame.image.frombuffer(rgb.tobytes(), (rgb.shape[1], rgb.shape[0]), "RGB")
                self.ok = True
            self.ok = False
            cap.release()
            time.sleep(1.0)


def fmt(x, unit="", nd=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    return f"{x:.{nd}f}{unit}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rover", default=ROVER_IP)
    ap.add_argument("--show-input", action="store_true", help="print raw gamepad axes/buttons")
    args = ap.parse_args()

    pygame.init()
    screen = pygame.display.set_mode((1280, 760))
    pygame.display.set_caption("Hull rover ground station")
    font = pygame.font.SysFont("monospace", 18)
    big = pygame.font.SysFont("monospace", 28, bold=True)
    clock = pygame.time.Clock()

    tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    rx.bind(("0.0.0.0", TELEMETRY_PORT))
    rx.setblocking(False)

    cams = [VideoStream(f"rtsp://{args.rover}:8554/cam_fwd"),
            VideoStream(f"rtsp://{args.rover}:8554/cam_hull")]
    mapper = ControlMapper()
    pad = None
    tel, tel_time = Telemetry(), 0.0
    next_send = 0.0
    running = True

    def send(cmd: Command):
        try:
            tx.sendto(cmd.encode(), (args.rover, CONTROL_PORT))
        except OSError:
            pass

    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                running = False
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_SPACE:
                mapper.s.armed = False
            elif ev.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                pad = None

        if pad is None and pygame.joystick.get_count() > 0:
            pad = pygame.joystick.Joystick(0)
            pad.init()

        axes, buttons = {}, set()
        connected = pad is not None and pad.get_init()
        if connected:
            for name, idx in AXES.items():
                if idx < pad.get_numaxes():
                    axes[name] = pad.get_axis(idx)
            for idx, name in BUTTONS.items():
                if idx < pad.get_numbuttons() and pad.get_button(idx):
                    buttons.add(name)
            if pad.get_numhats() > 0:
                hx, hy = pad.get_hat(0)
                if hy > 0:
                    buttons.add("dpad_up")
                elif hy < 0:
                    buttons.add("dpad_down")
            if args.show_input:
                print({k: round(v, 2) for k, v in axes.items()}, sorted(buttons))

        now = time.monotonic()
        cmd = mapper.update(axes, buttons, connected)
        if now >= next_send:
            next_send = now + 1.0 / SEND_HZ
            send(cmd)

        while True:
            try:
                data, _ = rx.recvfrom(4096)
            except BlockingIOError:
                break
            t = Telemetry.decode(data)
            if t:
                tel, tel_time = t, now

        # ---------- draw ----------
        screen.fill((20, 22, 28))
        for i, cam in enumerate(cams):
            rect = pygame.Rect(10 + i * 635, 10, 625, 352)
            if cam.frame is not None:
                screen.blit(pygame.transform.smoothscale(cam.frame, rect.size), rect)
            else:
                pygame.draw.rect(screen, (40, 44, 52), rect)
                screen.blit(font.render(f"no video: {cam.url}", True, (150, 150, 150)), (rect.x + 10, rect.y + 10))
            screen.blit(font.render(("FORWARD", "HULL")[i], True, (255, 255, 255)), (rect.x + 8, rect.bottom - 26))

        link_ok = now - tel_time < 1.0
        if not link_ok:
            status, col = "NO LINK", (230, 80, 60)
        elif tel.failsafe:
            status, col = f"FAILSAFE: {tel.failsafe}", (230, 80, 60)
        elif tel.armed:
            status, col = "ARMED", (240, 170, 40)
        else:
            status, col = "SAFE (disarmed)", (90, 200, 120)
        screen.blit(big.render(status, True, col), (20, 380))

        lines = [
            f"Bus  {fmt(tel.bus_v, ' V')}  {fmt(tel.bus_a, ' A')}   thrust limit {fmt(tel.thrust_limit * 100, ' %', 0)}",
            f"Cmd  drive L {cmd.drive_l:+.2f}  R {cmd.drive_r:+.2f}   thrust {cmd.thrust:.2f}   "
            f"brush {cmd.brush_l:+.2f}   lights {cmd.led:.1f}",
            f"Motors  L {fmt(tel.motor_a_l, ' A', 2)}  R {fmt(tel.motor_a_r, ' A', 2)}   enc {tel.enc_l} / {tel.enc_r}",
            f"Box  {fmt(tel.box_temp_c, ' C')}  {fmt(tel.box_rh, ' %RH', 0)}   "
            f"leak {'YES' if tel.leak else 'no'}   driver fault {'YES' if tel.driver_fault else 'no'}   pico {'ok' if tel.pico_ok else 'DOWN'}",
            f"Attitude  roll {fmt(tel.roll, '°')}  pitch {fmt(tel.pitch, '°')}  yaw {fmt(tel.yaw, '°')}",
            f"Gamepad {'connected' if connected else 'NOT CONNECTED'}   "
            f"START arm · B disarm · RT thrust · X brushes · LB/RB brush speed · D-pad lights",
        ]
        for i, line in enumerate(lines):
            screen.blit(font.render(line, True, (220, 220, 220)), (20, 430 + i * 28))
        if tel.leak:
            screen.blit(big.render("LEAK DETECTED - recover the rover", True, (255, 60, 60)), (20, 610))

        pygame.display.flip()
        clock.tick(60)

    # always leave the rover disarmed
    stop = Command(seq=(mapper.s.seq + 1) & 0xFFFFFFFF, armed=False)
    for _ in range(5):
        send(stop)
        time.sleep(0.02)
    pygame.quit()


if __name__ == "__main__":
    main()
