# Electronics, power and control (v1, 2026-11-22)

Decisions: D044–D048. Code: `software/`. Parts: `procurement.md` §Electronics.

## System overview

```mermaid
flowchart LR
  subgraph Ground["Ground station (dock / boat)"]
    MAINS[Mains 230 V<br/>via 30 mA RCD] --> PSU[Mean Well HEP-600-24<br/>24 V 25 A, IP65]
    PSU --> SW[Main switch + 30 A fuse]
    SW --> ES[E-stop → 24 V relay/contactor]
    ES --> MET[V/A meter + shunt]
    MET --> TP[Tether power out]
    LAP[Laptop + gamepad<br/>ground_station.py] --- RJ[RJ45 bulkhead]
  end
  TP == "24 V, 2×4 mm²" ==> RIN
  RJ == "Cat5e, ~20 m" ==> ETH
  subgraph Rover["Rover IP68 box"]
    RIN[Tether in] --> F[Fuse block]
    F -->|20 A| ESC[U5 ESC] --> THR((Thruster))
    F -->|7.5 A| DRV[4× DRV8874] --> MOT((2 drive + 2 brush motors))
    F -->|5 A| BUCK[24→5 V 5.5 A] --> PI[Raspberry Pi 5]
    F -->|2 A| LDD[2× LDD-700H] --> LED((2× 3 W white LED))
    ETH[Ethernet] --- PI
    PI -- USB --- PICO[Pico RP2040<br/>real-time I/O + watchdog]
    PICO --> DRV & ESC & LDD
    MOT -. encoders .-> PICO
    LEAK[Leak probes] --> PICO
    PI -- I²C --- SENS[INA226 · BNO085 · BME280]
    PI -- CSI --- CAMS[2× Camera Module 3 Wide]
  end
```

## Responsibilities
| Unit | Does | Fails safe how |
|---|---|---|
| **Ground app** (laptop) | Gamepad → commands at 20 Hz, video, telemetry, arming | Sends `arm:false` on window close / gamepad loss |
| **Rover service** (Pi 5) | UDP ↔ Pico bridge, sensors, current limiting, telemetry, cameras (MediaMTX) | No ground packet for 0.5 s → zero all + disarm; leak → disarm |
| **Firmware** (Pico) | Motor PWM, encoders (PIO), ESC pulse, LED dimming, leak input, fault input | No command for 0.3 s → motors asleep, ESC neutral 1500 µs; hardware WDT resets the Pico if its loop hangs |
| **Hardware** | Fuses, E-stop cuts tether power, DRV8874 current limit/thermal | E-stop is independent of all software |

## Power budget (rover, 24 V)
| Load | Typical | Peak | Fuse |
|---|---|---|---|
| Thruster U5 (current-limited in software) | 150–300 W | 500 W (~21 A) | 20 A |
| Drive motors ×2 | 2×12 W | 2× 2.1 A (driver limit) | 7.5 A shared with brushes |
| Brush motors ×2 | 2×25 W | 2× 2.1 A | ↑ |
| Pi 5 + cameras + Pico + sensors | 10 W | 15 W | 5 A (24 V side: ~1 A) |
| LEDs 2×3 W (LDD-700H) | 6 W | 7 W | 2 A |
| **Total** | **~250–400 W** | **~600 W** | main 25 A at the ground station |

Tether: 2×4 mm² over 20 m → R ≈ 0.18 Ω loop → 21 A ≈ 3.8 V drop (rover sees ~20 V at full thrust; all loads accept 9–36 V). The rover service caps thruster power by measured bus current (INA226), default limit 18 A total.

## Pico pin map (RP2040, MicroPython)
| GPIO | Function | Notes |
|---|---|---|
| GP2 / GP3 | M1 drive-left EN (PWM 20 kHz) / PH (dir) | DRV8874 in PH/EN mode (PMODE low) |
| GP4 / GP5 | M2 drive-right EN / PH | |
| GP6 / GP7 | M3 brush-left EN / PH | |
| GP8 / GP9 | M4 brush-right EN / PH | |
| GP10 | nSLEEP (all 4 drivers) | Low = all motors off (failsafe) |
| GP11 | nFAULT (wire-OR, pull-up) | Low = a driver reports a fault |
| GP12 | LED dim (PWM 1 kHz) → both LDD-700H DIM | slice 6, own frequency |
| GP16 | ESC signal (50 Hz servo PWM, 1100–1900 µs) | slice 0, own frequency |
| GP18 / GP19 | Encoder left A / B | PIO quadrature counter |
| GP20 / GP21 | Encoder right A / B | PIO quadrature counter |
| GP22 | Leak probe (pull-up, water → GND) | |
| GP26 / GP27 (ADC0/1) | IPROPI drive-left / right | ≈ 1.1 V/A on the Pololu carrier |
| GP25 | On-board LED (heartbeat) | |
| USB | Power + serial to Pi 5 | 115200 line protocol |

Encoders run at 3.3 V (powered from the Pico 3V3 pin) so their outputs are safe for the GPIO.

## Pi 5 connections
| Port | Device |
|---|---|
| CAM/DISP0 | Camera Module 3 Wide, forward (`cam_fwd`) |
| CAM/DISP1 | Camera Module 3 Wide, tilted 45° down (`cam_hull`) |
| I²C1 (GPIO2/3) | INA226 0x40 (bus V/I), BME280 0x76 (box humidity/temp/pressure), BNO085 0x4A (attitude) |
| USB | Pico |
| Ethernet | Tether → ground laptop, static 192.168.50.2/24 |

## Network
- Rover 192.168.50.2, ground laptop 192.168.50.1 (direct cable via the ground-station RJ45 bulkhead).
- Control: UDP ground→rover port **5600**, telemetry rover→ground port **5601**, JSON (see `software/common/protocol.py`).
- Video: MediaMTX on the Pi, RTSP `rtsp://192.168.50.2:8554/cam_fwd` and `/cam_hull` (H.264).

## Ground station box (D047)
- **Enclosure:** Rose Mini-Polyglas ABS, IP65, **hinged** lid, 300 × 250 × 170 mm (RS 1198417), or any IP65 hinged box ≥ 300 × 250 × 150.
- **Inside:** DC main switch, 30 A breaker/fuse, E-stop (red mushroom, lid-mounted) driving a 24 V 40 A relay/contactor in the tether line, V/A panel meter with 50 A shunt, Wago terminals.
- **On the box wall:** IP67 RJ45 bulkhead (laptop side and tether side), tether power socket (Anderson Powerpole 45 A in a gland or IP67 2-pin connector), tether strain relief, mains/PSU cable gland.
- **PSU:** Mean Well **HEP-600-24** (IP65, fanless, 24 V 25 A), mounted on the outside of the box (it needs open air for cooling). Budget alternative: LRS-600-24 (fan, not waterproof), only in a dry, ventilated spot.
- **Mains safety:** always plug into a **30 mA RCD**-protected outlet (or a portable RCD). The 24 V side is SELV and isolated from mains by the PSU.
- **Battery option:** a 24 V LiFePO4 pack (≥ 20 Ah) can replace mains+PSU: plug it into the same main switch input.

## Rover box layout (RV-09, D049)
Box: Hammond 1554U2GYCL on its side, lid forward. In the tray's frame, x runs along the rover's Y and y along the rover's Z (up, away from the hull).
| Layer | Item | Position (x, y), mm |
|---|---|---|
| Tray (power) | IO perfboard 90×70: Pico, 4× DRV8874, BNO085, connectors | centre (−39, 17) |
| | Power perfboard 50×70: buck, INA226, 2× LDD-700H, BME280 | centre (40, 17) |
| | Fuse block, ESC, 50 A shunt | M3 rail, y −28 / −44 |
| Deck (vision) | Pi 5, Ethernet end toward the cable slot | centre (−43.5, 24) |
| | Forward camera (flat) | (45, 22) |
| | Hull camera (45° down) | (45, −24) |
| | LEDs in shroud towers | (−55, −28), (75, −10) |
Glands: motor cables (L on the −Y wall, R on the +Y wall), tether + thruster through the top wall (+Z). No penetrations in the lid.

## Wiring rules
- Separate thick 24 V wiring (thruster, 2.5 mm²) from signal wiring; star-ground at the fuse block.
- Twisted pairs for encoder lines; keep the camera ribbons away from the ESC.
- 100 µF low-ESR cap at each DRV8874 VM pin (the carriers have small caps only) and 470 µF at the fuse block.
- Desiccant bag in the box; humidity rise (BME280) is an early leak warning.
