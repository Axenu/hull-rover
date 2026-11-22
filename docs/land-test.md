# Land test checklist (v1, 2026-11-22)

Goal: prove the drivetrain and the control chain on land before anything gets wet.
No thruster, brushes, cameras, IP68 box, tether or Pi 5 needed: the laptop talks to the Pico over USB.

Tool: `software/tools/motor_test.py` (run from `software/`; it logs to `land-test-log.csv` in the
current folder). Try it first without hardware: `python3 -m tools.fake_pico` prints a port to use
with `--port`.
Fill in the **Result** columns and commit this file, so the numbers end up in the history.

## 0. Parts and setup

| ✓ | Item |
|---|---|
| ☐ | 24 V bench supply with current limit. **Start at 1 A**, raise to 3 A for stall tests |
| ☐ | Inline 7.5 A fuse + a switch you can reach (your E-stop for now) |
| ☐ | Raspberry Pi Pico with MicroPython + `main.py` + `fw_logic.py` (see `software/README.md`) |
| ☐ | 2× DRV8874 carrier, 100 µF 50 V cap at each VM pin |
| ☐ | 2× JGB37-520 30 rpm encoder motors, couplers, 8 mm shafts, 608s, printed module parts. One module first: print list, hardware and assembly order in `build-TM.md` |
| ☐ | Bench outrigger TS-01 on the pod tube (castor level with the track), so the single module stands and can drive (D053) |
| ☐ | Luggage scale (≥ 5 kg), tape measure, phone stopwatch, finger/IR thermometer |
| ☐ | `pip install pyserial pygame` on the laptop |

**Wiring (one motor, Stage 1).** Repeat it for the right motor on GP4/GP5, GP27 and GP20/21.

| From | To | Note |
|---|---|---|
| PSU + → fuse → switch | DRV8874 VM | 100 µF across VM–GND at the board |
| PSU − | DRV8874 GND **and** Pico GND | One common ground |
| Pico GP2 | DRV8874 EN | PWM 20 kHz |
| Pico GP3 | DRV8874 PH | Direction |
| Pico GP10 | DRV8874 nSLEEP (all boards) | Low = off |
| Pico GP11 | DRV8874 nFAULT (all boards, wire-OR) | Pull-up in firmware |
| Pico GP26 | DRV8874 IPROPI (left) | Current sense, GP27 for right |
| Pico 3V3 / GND | Encoder VCC / GND | 3.3 V keeps the outputs safe for the Pico |
| Encoder A / B | GP18 / GP19 (left), GP20 / GP21 (right) | Twist A/B/GND |
| DRV8874 OUT1/OUT2 | Motor + / − | Swap if the direction is wrong (or use `REVERSE`) |

- **PMODE** must be low (PH/EN mode). Check the Pololu page for your carrier, and tie it to GND if it isn't pulled low on the board.
- Leave the carrier's current-limit setting at its default for now.
- Motor wire colours vary between sellers. Check the label or listing for which wire is which: motor ±, encoder VCC/GND/A/B.

## Stage 1 — bare motor on the bench (no belt)

| # | Test | How | Pass | Result |
|---|---|---|---|---|
| 1.1 | Pico alive | `python3 -m tools.motor_test monitor` | Updating line, `link=ok`, `fault=0` | |
| 1.2 | Encoder counts per output turn (**cpr**) | `monitor`, mark the shaft, turn it **10 turns** by hand, divide the count by 10 | ≈ 11 × gear ratio (firmware counts A rising edges = 11/motor turn): **2970 for ratio 270**, 1848 for 168 (`motor.md`) | cpr = |
| 1.3 | Encoder sign | Same, turning in the "forward" direction | Count goes **up** (else flip `ENC_REVERSE` in `firmware/main.py`) | |
| 1.4 | Slow spin | `spin --motor 1 --duty 0.3 --time 5 --cpr <cpr>` | Turns smoothly, rpm ≈ 0.3 × rated | rpm = |
| 1.5 | Direction | Positive duty | Turns the way that drives the rover **forward** (else `REVERSE`) | |
| 1.6 | Sweep | `sweep --motor 1 --cpr <cpr>` | rpm rises with duty, both ways roughly symmetric; no fault | table in log |
| 1.7 | No-load current | Bench PSU display during 1.6 at 100 % | < 0.3 A (record it) | I₀ = |
| 1.8 | Current sense check | Compare `I mean` from 1.6 with the PSU at 100 % | Within ±20 %, else adjust `volts_per_amp` in `fw_logic.ipropi_to_ma` | |
| 1.9 | Stall current | PSU limit 3 A. Hold the shaft with a lever, `stall --motor 1 --duty 1.0 --time 2` | No `fault`. Record peak; above ~2.1 A continuous → set a current limit before driving | I_stall = |
| 1.10 | **Watchdog** | `watchdog --motor 1` | **PASS (≤ 0.6 s)** | t = |
| 1.11 | USB pull | Run `spin --time 10`, unplug the Pico's USB | Motor stops (the drivers lose nSLEEP) | |
| 1.12 | Measure for CAD | Calipers | Output-shaft offset from the gearbox centre, mounting-hole circle, shaft flat | offset = |

## Stage 2 — one track module on the bench (track off the ground)

| # | Test | How | Pass | Result |
|---|---|---|---|---|
| 2.1 | Assembly | Build per `TM-ASM`, tension the M5 screw until the top run deflects ~5 mm with a finger | Pulleys turn freely by hand, no rubbing on the plates | |
| 2.2 | Friction | `sweep --motor 1` with the track fitted | No-load current ≤ 2 × I₀ from 1.7 (more = binding: check alignment, bearings, the slider) | I = |
| 2.3 | Tracking | `spin --duty 1.0 --time 120` each way | Track stays centred; no climbing the flanges; no clicking | |
| 2.4 | Pulley on its shaft | Mark the pulley and shaft with a pen line, then run 2.3 and 2.5 | Marks stay aligned (the D-flat holds) | |
| 2.5 | **Drive force** | Module on the floor on its track + the TS-01 castor, loaded with ~3 kg over the track (strap the weight to the plates). Luggage scale from the frame to a fixed point, `stall --duty 1.0 --time 3` | **≥ 20 N** (target 20–25 N, D011). < 15 N → rethink the motor | F = |
| 2.6 | No tooth skip | During 2.5 | No jump or click of the belt over the pulley teeth. If it jumps, add tension | |
| 2.7 | Ground speed | Unloaded track, 100 %: 30 rpm × 248 mm = **0.124 m/s** expected | Within 80–105 % of rated rpm | v = |
| 2.8 | Heat | 10 min at 50 %, then touch | Motor < 60 °C, driver < 70 °C, printed parts not soft near the motor | |

Repeat for the second module (mirror side: check `REVERSE`/`ENC_REVERSE` for motor 2).

## Stage 3 — rover on the floor (both modules + RV-01 ×2 + RV-03)

Software: Pico on the laptop's USB, then in two terminals (from `software/`):
```
python3 -m rover.rover_service --serial /dev/ttyACM0 --ground 127.0.0.1
python3 -m ground.ground_station --rover 127.0.0.1
```
The sensors show "--" and the bus current limit is off (no INA226). The thruster trigger does nothing (no ESC).

| # | Test | How | Pass | Result |
|---|---|---|---|---|
| 3.1 | Arming | START with RT released; B disarms | Status shows ARMED / SAFE; tracks only move when ARMED | |
| 3.2 | Drive mapping | Stick forward / back / turn | Both tracks forward on stick up; right stick turns the right way | |
| 3.3 | Straight line | 100 % forward for 3 m | Drift < 0.3 m (more → check tension and rpm match between sides) | drift = |
| 3.4 | Turn on the spot | Full right stick | Turns on hard floor without stalling; record time for 360° | t360 = |
| 3.5 | Precision mode | Hold LT | Speed drops to ~40 % | |
| 3.6 | **Link loss** | Close the ground app while driving (or kill it) | Rover stops ≤ 0.5 s, log says `failsafe: link timeout`, re-arm needed | |
| 3.7 | **Service crash** | Kill `rover_service` while driving | Pico stops the tracks ≤ 0.3 s | |
| 3.8 | Gamepad loss | Unplug the gamepad while driving | Disarms, stops | |
| 3.9 | Frame | Drive 15 min on mixed floor, push sideways on the frame | No visible twist; re-check all bolts and nuts afterwards (loose?) | |
| 3.10 | Obstacle | Drive over a 15 mm edge (door sill) | Climbs without the belt jumping | |
| 3.11 | Tension access | Re-tension one track with the rover assembled | Screw reachable through the end-plate holes (D041) | |

## Afterwards: feed back into the design

- **CAD:**
  - motor shaft offset and mounting holes → pod and front cap TM-14
  - measured `cpr` → firmware and README
- **Current limits:**
  - stall current → fuse sizes
  - DRV8874 current limit
  - software limits
- **Drive force:** compare with D011.
  - Low force → brush springs and thruster sizing change too.
  - High force → fine.
- **Anything that broke or loosened** → note it in `decisions.md` with the fix.
