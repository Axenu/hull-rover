# Hull rover software

```
common/protocol.py        wire protocol (ground <-> rover), shared
firmware/                 Pico (RP2040) MicroPython: motors, encoders, ESC, LEDs, leak, watchdog
  fw_logic.py             parsing + watchdog (pure, tested)      main.py   pin I/O
rover/                    Pi 5 service: supervisor (safety), Pico link, I2C sensors, telemetry
  deploy/                 systemd unit, MediaMTX camera config, static-IP profile
ground/                   laptop app: gamepad, two video views, telemetry, arming
tools/motor_test.py       bench/land-test tool: drives the Pico directly (monitor, spin, sweep, stall, watchdog)
tools/fake_pico.py        simulated Pico on a virtual serial port, to try the tools without hardware
tests/test_all.py         29 tests for everything that runs without hardware
```
Architecture, pin map and wiring: `../docs/electronics.md`.

## Run the tests (any computer)
```
cd software && python3 -m unittest discover -s tests -v
```

## Pico firmware
1. Flash MicroPython for the Raspberry Pi Pico (hold BOOTSEL, plug in, copy the `.uf2`).
2. `pip install mpremote` then `mpremote cp firmware/fw_logic.py firmware/main.py :` and reset.
3. Check with `mpremote` (REPL): it prints `T,...` telemetry lines at 20 Hz. Typing
   `C,1,300,0,0,0,1500,0` (Enter) spins motor 1 slowly for 0.3 s and then stops (watchdog).

## Land test without a Pi
See `../docs/land-test.md`. The laptop drives the Pico over USB:
```
python3 -m tools.motor_test sweep --motor 1 --cpr <counts per output turn>
python3 -m rover.rover_service --serial /dev/ttyACM0 --ground 127.0.0.1   # + ground app with --rover 127.0.0.1
```
Encoder sign per side: `ENC_REVERSE` in `firmware/main.py` (forward must count up).

## Rover Pi 5 (Raspberry Pi OS Bookworm Lite, 64-bit)
```
sudo apt install python3-pip python3-serial python3-smbus2 i2c-tools
sudo raspi-config nonint do_i2c 0
sudo useradd -m -G dialout,i2c,video rover
sudo mkdir -p /opt/hull-rover && sudo cp -r software /opt/hull-rover/
pip install --break-system-packages -r /opt/hull-rover/software/rover/requirements.txt
sudo cp software/rover/deploy/hull-rover.service /etc/systemd/system/
sudo systemctl enable --now hull-rover
# Tether network (static 192.168.50.2):
sudo cp software/rover/deploy/eth0-static.nmconnection /etc/NetworkManager/system-connections/
sudo chmod 600 /etc/NetworkManager/system-connections/eth0-static.nmconnection && sudo nmcli connection reload
# Cameras: install the MediaMTX arm64 release, use deploy/mediamtx.yml, run it as a service.
```
`i2cdetect -y 1` should show 0x40 (INA226), 0x4a (BNO085) and 0x76 (BME280).

## Ground laptop
```
pip install -r software/ground/requirements.txt
# Laptop Ethernet: static 192.168.50.1/24
cd software && python3 -m ground.ground_station
```
`--show-input` prints the raw gamepad axes/buttons if a pad's numbering differs (edit `AXES`/`BUTTONS`).

## First power-up / bench checklist (props and brushes OFF the rover)
1. Ground station E-stop pressed. Check the polarity of the tether power at the rover box.
2. Release the E-stop: the Pi boots, and the ground app shows **SAFE (disarmed)** with bus voltage.
3. Unplug the Ethernet for a moment: the app shows **NO LINK**, the rover log shows `failsafe: link timeout`.
4. Arm (START), drive slowly: if a track or brush turns the wrong way, flip its entry in
   `REVERSE` in `firmware/main.py`.
5. Thruster in a bucket of water: small RT. If it pulls instead of pushes away from the hull side,
   start the service with `--esc-direction -1`.
6. Wet a finger across the leak probes: **FAILSAFE: leak**, outputs stop; it clears only after you
   disarm (B).
7. Kill the rover service (`sudo systemctl stop hull-rover`): the Pico stops everything within 0.3 s.
8. Press the E-stop while driving: all power is cut.
