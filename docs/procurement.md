# Procurement: drive system (per rover = 2 track modules)

Status: **proposal, nothing ordered yet**. Prices are rough (Nov 2026). Check sellers' datasheets: JGB37-520 specs differ between listings.

## Sizing basis
- Drive pulley pitch radius 40.5 mm (31T, 8.2 pitch, D011). **1 N·m at the pulley ≈ 25 N of pull per track.**
- Pulley speed 30 rpm ≈ 0.13 m/s; 60 rpm ≈ 0.25 m/s. **~30 rpm is now the main choice**; 60 rpm is the faster/weaker alternative.
- **24 V system proposed (D025)**: order the **24 V** versions of the JGB37 motors.

## Shopping list (option A, D009)
| # | Part | Qty | Notes |
|---|---|---|---|
| 1 | **JGB37-520 gearmotor with Hall encoder, ~30 rpm** | 2 | Main choice after D011. 37 mm gearbox, 6 mm D-shaft. Ask for or check the torque curve. **The output shaft is off-centre on the gearbox**; measure it when the motors arrive |
| 2 | **JGB37-520 gearmotor with Hall encoder, ~60 rpm** | 1 | For comparison (faster, weaker). Same size, so it swaps straight in |
| 2b | **JGB37-520 gearmotor with Hall encoder, ~200 rpm** | 2 (+1) | Brush motors (D023), same pod design |
| 2c | **Drillbrush 5" Marine spin brush** (1/4" hex) | 2 (+2 spare) | D023 |
| 2c2 | 1/4" hex socket coupler for an 8 mm shaft (set screw) | 2 (+1) | Brush shank → stub shaft (D031) |
| 2c3 | Compression springs, stainless, ID ≥ 8.5 mm, ~30–40 mm free length, ~1–2 N/mm | 4 (+assortment) | Brush units (D031). Pick the rate after a test |
| 2c4 | Extra for 2 brush pods: S608 ×4, 8×22×7 seals ×2, 40×3 O-rings ×6, 8 mm rod for 2 stub shafts (65.5 mm, D060) + 4 guide rods (84 mm) | – | Same pod design as the drive (D031). Carriage screws are in H5 |
| 2d | **ApisQueen U5 thruster (single), 12–24 V, with bi-directional ESC** | 1 | D034. Rinse with fresh water after use |
| 2e | Outdoor Cat5e cable (PE jacket) + **power pair ≥ 2.5 mm² (4 mm² preferred)**, or a combined ROV tether | ~20 m | D026/D034: 24 V with up to ~20 A for the thruster. Add small floats along it |
| 2f | Closed-cell foam (XPS or PVC sheet, 30 mm) | ~1.5 L (e.g. 300 × 200 × 30 ×1 + offcuts) | Flotation, see `buoyancy.md` (D038). Straps to hold it |
| 2g | Raspberry Pi 5 + 2 camera modules (with long flex cables) | 1 + 2 | D028. Forward + hull-facing |
| 2h | White LED modules (12–24 V or with driver) | 2 | D028 |
| 2i | **Hammond 1554U2GYCL** polycarbonate box, clear lid, 200 × 120 × 90.5, IP68 / NEMA 6P (D049) | 1 | Electronics. The inner steel panel 1554UPL is NOT needed (the printed RV-09A replaces it). Spare gasket 1554UGASKET. Pressure-test at 2 m first |
| 2i2 | IP68 cable glands (M12/M16, nylon) + desiccant bags | ~8 + pack | Motor ×4, thruster, LEDs, tether |
| 2k | ~~Box joints (D033)~~ | – | Replaced by inserts + M4×10 (D052), then by 2 lock screws from above + 2 bottom-ear screws per module (D056): items H4, H5, H5b |
| 2k2 | 8 mm shaft collars, stainless | 4 (+2) | Spring stops at the brush guide-rod tops (D032) |
| 3 | Radial shaft seal **8×22×7 NBR**, double lip | 6 | On the 8 mm stub shaft in the pod's front cap (D014), 1–2 per module + spares. Same outer size as a 608, so it shares the pocket size |
| 3b | **Shaft coupling 6 mm → 8 mm** (aluminium, rigid or jaw type) | 3 | Inside the dry pod: motor shaft → stub shaft |
| 4 | Pod tube: **50 mm PVC/PP drain pipe (ID ≈ 46.4 mm)** | 1 m | TM-14 is set for ID 46.4 (`pipe_id`). Measure the actual pipe and update the parameter before printing. Acrylic 50/44 also works with `pipe_id` = 44 |
| 5 | Nylon cable gland, size to suit the cable (e.g. PG7 / M12) | 4 | Pot it in epoxy after fitting |
| 6 | IP68 M12 8-pin A-coded connector pair (panel + cable) | 2 | Module unplugs from the chassis (R2). Connect on deck |
| 7 | 6-core cable, ~5 mm OD, oil/water resistant (PUR) | 3 m | Motor ±, encoder 5V/GND/A/B |
| 8 | S608-2RS stainless bearings | 14 | 22×8×7 (D008). 2 per idler, 2 per pod front cap, 1 in the outer plate, + spares |
| 9 | 8 mm 316 stainless rod, 1 m | 1 | Axles |
| 10 | A4 (316) stainless screw/nut assortment M3/M4/M5 | 1 | Never plain steel |
| 10a | ~~M8×60 DIN 933 A4 + wing nut + washers~~ | 0 | Dropped (D054): the road wheels run on pins, the plates are held by the printed spine + 3× M4 |
| 10a2 | **316 stainless tube 10×1 mm** (ID 8) | 1 m | Cut **42.5 mm road-wheel pins**, 4 per module (D054), + 11 mm slider sleeves + 19 mm idler spacers (D062). 400 mm in total |
| 10b | **M8×80 DIN 931 A4** + M8 A4 wing nut + washers | 1 per module | Idler axle through slider, inner plate, idler and outer plate (D021). Bearings on the shank |
| 10b2 | Shim washers DIN 988 8×14×1.0 A4 | 4 per module | Between the idler bearing inner races and the plates (1 mm gaps) |
| 10c | M5×35 A4 socket head + M5 nut | 2 (right module) | Tension screws from the front, above and below the axle, nuts captive in the slider (D041, D054) |
| 10e | ~~M4×16 countersunk + nuts~~ | 0 | Dropped: the pod cap uses M4×10 socket head into inserts (H4, H5) |
| 10f | M3×30 A4 socket head + M3 nuts | 6 per module | Pulley half bolts (drive 3 + idler 3) |
| 10g | M4×16 + M4×20 A4 socket head + 5 M4 nuts | 4 + 1 | Thruster clamp (D043) |
| 10h | M8 thread-cutting die (+ holder) | 1 | To thread the stub shafts (tool) |
| 10i | O-ring 40×3 NBR | 2 per pod (+ spares) | Front cap grooves (Ø41.2 bottom) into the 46.4 mm ID pipe: ~13% squeeze. Re-check if a different tube is chosen |
| 11 | O-ring assortment (NBR, metric) + silicone grease | 1 | End caps |
| 12 | Marine/2-part epoxy | 1 | Potting glands, sealing printed caps |
| 13 | Motor driver, dual, 12 V, ≥ 5 A peak | 1 | Central hull; choose with the electronics |

## Later: option B (magnetic coupling)
- ~20 N52 disc magnets (e.g. 10×5 mm or 10×3 mm) + a printed rotor pair. Not ordered until the seals have been tried.

## Earlier proposal (kept for reference)
Pololu 37D 100:1 #4755 + Blue Robotics 2" enclosure + WetLink penetrator: ~€150–200 per module. Replaced by D009 for cost.

## Electronics & power (D044–D048, `electronics.md`)
Prices are rough (Nov 2026, EUR, incl. VAT where known). Check stock before ordering.

### Rover (inside the IP68 box)
| # | Part | Qty | ~Price | Notes |
|---|---|---|---|---|
| E1 | Raspberry Pi 5, 4 GB + active cooler | 1 | 70 | Cameras, network, sensors, service |
| E2 | Raspberry Pi Camera Module 3 **Wide** | 2 | 2× 40 | Forward + hull view (D028) |
| E3 | Pi 5 camera cable (22-pin → 15-pin), 200–300 mm | 2 | 2× 3 | |
| E4 | Raspberry Pi Pico (RP2040) + headers | 1 (+1) | 6 | Real-time I/O + watchdog (D045) |
| E5 | **Pololu DRV8874 single motor driver carrier** (#4035) | 4 (+1) | 4× 12 | 4.5–37 V, 2.1 A cont / 6 A peak, current sense |
| E6 | Buck 24 V → 5 V 5.5 A (Pololu D36V50F5 or equal) | 1 | 25 | Powers Pi 5 + Pico + sensors |
| E7 | INA226 module + **50 A / 75 mV shunt** | 1 + 1 | 5 + 8 | Bus voltage/current (current limiter) |
| E8 | BNO085 IMU breakout (I²C) | 1 | 25 | Attitude on the hull |
| E9 | BME280 breakout (I²C) | 1 | 6 | Box temp/humidity (early leak warning) |
| E10 | 3 W white LED on star + small heatsink | 2 | 2× 4 | Behind the clear lid |
| E11 | Mean Well LDD-700H constant-current LED driver | 2 | 2× 6 | 9–36 V in, PWM dim from the Pico |
| E12 | Blade fuse block (4-way) + fuses 20 A, 7.5 A, 5 A, 2 A | 1 set | 12 | |
| E13 | Capacitors: 4× 100 µF 50 V low-ESR, 1× 470 µF 50 V | 1 set | 5 | At driver VM pins / fuse block |
| E14 | Leak probes: 2× stainless screws + wire (DIY), or Blue Robotics SOS probe | 1 | 2 | Pico GP22 |
| E15 | Wago 221 connectors, JST-XH, 0.5 / 1.5 / 2.5 mm² silicone wire, heat shrink | 1 set | 25 | |
| E16 | Printed tray + deck RV-09A/B, plus M3 heat inserts ×4, M3×8 ×8, M2.5×6 ×4 (Pi), M2×5 self-tapping ×8 (cameras), M3×6 self-tapping ×8 (perfboards) | 1 set | 8 | Mounts everything in the box (D049) |
| E17 | Perfboards 90×70 and 50×70 (2.54 mm), pin headers/sockets for the Pico and the DRV8874s | 1 + 1 | 6 | IO board and power board |
| E18 | IP68 cable glands for the 1554U: M16 ×4 (motor cables), M20 ×2 (tether power, Ethernet), M16 ×1 (thruster) + lock nuts; leak probe screws | 1 set | 20 | Glands on the end walls and top wall, not the lid |
| (2d) | ApisQueen U5 + its bi-directional ESC | 1 | – | Already listed |
| (2i) | IP68 polycarbonate box, clear lid | 1 | – | Already listed |

### Tether (~20 m)
| # | Part | Qty | ~Price | Notes |
|---|---|---|---|---|
| T1 | Power pair 2× 4 mm² (e.g. H07RN-F 2×4, or marine twin) | 20 m | 60 | 24 V, up to ~21 A |
| T2 | Outdoor Cat5e (PE jacket, solid) | 20 m | 20 | Ethernet |
| T3 | Cable floats (or pool-noodle sections) + spiral wrap | 1 set | 15 | Keeps the tether near neutral |
| T4 | IP68 cable glands M16/M20 for the tether at the rover box + strain relief | 2 | 6 | |

### Ground station (D047)
| # | Part | Qty | ~Price | Notes |
|---|---|---|---|---|
| G1 | **Rose Mini-Polyglas IP65 ABS box, hinged lid, 300 × 250 × 170** (RS 1198417) or similar | 1 | 60 | |
| G2 | **Mean Well HEP-600-24** (24 V 25 A, IP65, fanless) | 1 | 180 | Mounted on the outside of the box. Budget alt: LRS-600-24 (~35–60, needs a dry ventilated spot) |
| G3 | Portable 30 mA RCD (mains side) | 1 | 25 | Always, near water |
| G4 | DC main switch 32 A + 30 A breaker (or ANL fuse) | 1 + 1 | 25 | |
| G5 | E-stop mushroom (NC, panel) + 24 V 40 A relay/contactor | 1 + 1 | 30 | E-stop cuts the coil → tether power off |
| G6 | DC V/A panel meter (0–100 V, 50 A shunt) | 1 | 15 | |
| G7 | Anderson Powerpole 45 A (tether power out) + IP67 RJ45 panel couplers ×2 | 1 + 2 | 25 | |
| G8 | Gamepad (Xbox-style, USB/wireless) | 1 | 30 | |
| G9 | USB-Ethernet adapter for the laptop (if it has no port) | 1 | 15 | |
| G10 | Option instead of G2+G3: 24 V LiFePO4 battery ≥ 20 Ah + charger | 1 | 200+ | Fully portable |

## Motor pods (D051)
| # | Part | Qty | Notes |
|---|---|---|---|
| P1 | Shaft coupler **6 mm → 8 mm, clamp hubs (not set screws), OD ≤ 18 mm, length ≤ 23 mm** | 4 (+1) | Inside the TM-14 cage (2 drive + 2 brush). Holds the drive shaft outward (D053) |
| P2 | M3 × 8 socket screws (A2/A4) for the gearbox face | 12 (+4) | 3 per motor, through the TM-16 motor plate (D058) |
| P2b | **M3 × 5 socket head A2/A4** (no countersunk, D061) + **M3 heat-set inserts** (Ø4 × 5.7) | 12 + 12 (+4 each) | TM-16 plate to the TM-14 cage, 3 per pod, radial (D058) |
| P3 | PVC/acrylic tube **Ø50 × 1.8 (ID 46.4)** | 4 × 135.5 mm (~0.55 m) | Pod tubes, offset 7 mm from the shaft. Same length for drive and brush (D060) |
| P4 | O-ring 40×3 NBR for the Ø46.4 bore | 3 per pod (12) + spares | 2 on TM-14, 1 on TM-10 (D053). Re-check on the measured tube |
| P5 | **M12×1.5 IP68 cable gland**, nylon, 3–6.5 mm cable | 4 (+1) | Screws into TM-10's printed thread (D053) |
| P6 | M3 × 8 self-tapping screws, A2/A4 | 16 | Tube retention, 4 per pod (D053) |
| P7 | M12×1.5 tap (optional) | 1 | Chases the printed gland thread |

## Clamp sleeves, shims and inserts (D052)
| # | Part | Qty (rover) | Notes |
|---|---|---|---|
| H1 | Stainless tube **Ø5 × 0.9 (ID 3.2)** or M3 round spacer OD 5, cut to **26.8 mm** | 12 | Pulley-half compression sleeves (3 per pulley, 4 pulleys) |
| H2 | Shim washer **DIN 988 8×14×1**, A2/A4 | 4 | Idler races ↔ plates |
| H3 | 10×1 316 tube cut to **11 mm** | 2 | Slider sleeve (same stock as the road-wheel tubes) |
| H6 | 10×1 316 tube cut to **19.0 mm**, ends square | 2 | Idler spacer between the bearing inner races (D062, was 8×12×19) |
| H4 | **M4 heat-set inserts, short (L 4, Ø5.6 hole)**, stainless preferred | 38 | Inner plates 22 (per module: 4 pod cap, 2 module lock, 2 bottom ear, 3 spine; D054, D056), end-plate shelves 4 (strip tabs, D056), carriages 8, strip 4 |
| H5 | M4×10 socket head A4 | 38 | Pod caps 8, bottom ears 4, spine 6 (D054), strip tabs 8 (D056), carriages 8, thruster clamp 4 |
| H5b | **M4×12 socket head A4** | 4 | Module lock screws, from above through the end-plate shelf (2 per module, D056) |
| H6 | M8 washer 8.4×16×1.6 A4 + **shaft collar Ø8, stainless (DIN 705 A, Ø16×8)** | 2 + 2 | Drive shaft outer ends (D053: replaces thread + nyloc, so the drive shafts need no M8 die) |
| H7 | M5×40 socket head A4 + M5 nut | 2 | Left tension screws (right: 2× M5×35, item 10c) |

## Bench test fixture (D053, one module)
| # | Part | Qty | Notes |
|---|---|---|---|
| B1 | S608-2RS (spare from item 8) | 1 | Castor on TS-01 |
| B2 | M8×25 hex bolt + M8 washer + M8 nut (A2 is fine, dry use) | 1 each | Castor axle |
| B3 | M4×20 SHCS + M4 nut | 1 each | TS-01 clamp |

