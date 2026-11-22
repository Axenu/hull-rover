# Parts list

## Track module (per side, ×2)
| ID | Part | Type | Material | Status | Notes |
|---|---|---|---|---|---|
| TM-ASM | Track module assembly, right (+ TM-ASM-L left) | Assembly | – | v2, all hardware modelled (D040, D042) | `cad/TM-ASM_track-module.sc`: all parts as linked components + reference track and pod tube. Collision check clean (only the simplified track overlaps the pulley teeth, as expected). Images in `reference/TM-ASM_iso_*.png` |
| TM-00 | Module layout (master) | Layout | – | v1 | `cad/TM-00_module-layout.sc`: belt path, pulley spacing, pod placeholder |
| TM-01 | Rubber track | Bought (existing) | Rubber | Measured | 27 mm wide, 109 teeth, ~8–8.2 pitch. See `track.md` |
| TM-02 | Drive pulley (half, print ×2) | Designed | FDM | v2.1, **STL ready** (`TM-02_drive-pulley_p8.0-z31_v2.1.stl`): Ø5.2 sleeve holes + hex nut pockets (D052) | `cad/TM-02_drive-pulley.sc`. Same halves as TM-03 with an 8 mm D-bore (flat 0.5 mm) clamped on the stub shaft (D018). The v1.1 z20 test pulleys are archived in `cad/archive/` |
| TM-03 | Idler pulley (half, print ×2) | Designed | FDM | v1.1, **STL ready** (`TM-03_idler-pulley_p8.0-z31_v1.1.stl`): Ø5.2 sleeve holes + hex nut pockets (D052) | `cad/TM-03_idler-pulley.sc`. Two identical flanged halves with lightening holes, 608 in each outer face, joined by 3× M3×30 A4 + nuts. Needs an 8×12×19 mm spacer tube between the bearing inner races. Print ×2 per module |
| TM-04A | Tensioner slider | Designed | FDM | v1.3, **STL ready**: 10×1 sleeve bore + captive M8 nut pocket (D052) | `cad/TM-04_tensioner.sc`. Captive M5 nut pocket; screw enters from the front (D041). Same part both sides. Print ×1 per module |
| TM-04B | ~~Tensioner anchor~~ | – | – | Merged | Part of the inner plate TM-05 v0.5 (D039) |
| TM-05 | Inner frame plate, right | Designed | FDM | v0.8, **STL ready** (`TM-05_inner-frame-R_p8.0-z31_v0.8.stl`; M4 inserts + road-wheel head pockets, D052). Anchor built in, head counterbore (D039, D041); cap holes moved for the eccentric pod (D051) |
| TM-05L | Inner frame plate, left (mirror) | Designed | FDM | v0.8, **STL ready** (`TM-05L_inner-frame-L_p8.0-z31_v0.8.stl`, D051, D052) (D040) | `cad/TM-05_side-frame.sc`. 409.8 × 80 × 6 mm: drive bearing, idler slot (±6 mm), 4 road-wheel axles, 3 windows, 2× countersunk M4 for TM-04B, Ø30.3 locating hole + 4× countersunk M4 for TM-14. Prints in one piece, diagonally, on the Prusa XL (D015) |
| TM-06 | Road wheel | Designed | FDM | v1.1, **STL ready** | `cad/TM-06_road-wheel.sc`. Ø24 × 28 (+1.5 bosses), bore 10.4, runs on a 10×1 316 tube clamped between the plates (D021). v1.0 (bore 8.4) archived; drill v1.0 prints out to 10 mm. Print ×4 per module |
| TM-07 | Outer frame plate, right (removable) | Designed | FDM | v0.1, **STL ready** (`TM-07_outer-frame-R_p8.0-z31_v0.1.stl`) |
| TM-07L | Outer frame plate, left (mirror) | Designed | FDM | v0.1, **STL ready** (`TM-07L_outer-frame-L_p8.0-z31_v0.1.stl`) (D040) | `cad/TM-07_outer-frame.sc`. Mirror of TM-05 + 608 boss for the drive shaft end (D021). Prints diagonally |
| TM-15 | Bearings 608 | Bought | Stainless (S608-2RS) | Chosen (D008) | 22×8×7. See `procurement.md` |
| TM-08 | Module-to-chassis mount | Designed | TBD | Not started | Quick release |
| TM-09 | Drive gearmotor | Bought | – | Chosen (D009) | JGB37-520 12 V with Hall encoder. Test ~60 and ~30 rpm versions |
| TM-10 | Motor pod: tube + **rear cap** | Bought + designed | PVC tube Ø50×1.8 + FDM cap | **v1.0, STL ready** (D053) | `cad/TM-10_pod-rear-cap.sc`. Tube **135.5 mm**. Cap: 14 mm O-ring spigot (40×3), Ø50 × 16 rim, radial **M12×1.5 gland** thread pointing +X, 2 tube pilot holes. Print end-face down, 100 % infill. Same part left/right |
| TM-14 | Pod front cap + motor cage | Designed | FDM | **v2.1, STL ready** (D051, D053: 2 tube pilot holes) | `cad/TM-14_pod-front-cap.sc`. Eccentric pod (tube 7 mm off the shaft). 2× 608 + 8×22×7 seal, Ø29.8 spigot, Ø74 flange with 4× M4 (2 at r30/±135°, 2 at r33/±60°). Merged motor cage: 32 mm with coupler windows, disc with Ø14 boss hole + 6× M3 on Ø31. Prints standing on the disc, with supports under the flange. Same part for both drives and both brushes |
| TM-11 | Shaft seal | Bought | NBR | Proposed | 8×22×7 double lip on the stub shaft in the front cap (D014) |
| TM-12 | Cable gland + connector | Bought | Nylon / – | Chosen: gland (D053) | M12×1.5 IP68 gland (3–6.5 mm cable) into TM-10's printed thread. IP68 M12 8-pin connector later for module removal (R2) |
| TM-13 | Drive shaft | Made | 8 mm 316 rod | Not started | **103.6 mm** (D053): from 13 mm behind the pod cap (in a clamp-hub coupler) through the outer-plate 608 + washer + **shaft collar Ø16×8**. No thread. 0.5 mm flat over the outer ~56 mm (pulley + collar). The pulley floats on the flat between the plates |
| TS-01 | Bench outrigger (test fixture) | Designed | FDM | **v1.0, STL ready** (D053) | `cad/TS-01_bench-outrigger.sc`. Clamps on the pod tube; spare 608 castor on M8×25. Bench assembly `cad/TS-ASM_bench-module.sc` |
| TS-02 | Fit coupon | Designed | FDM | **v1.0, STL ready** (D053) | `cad/TS-02_fit-coupon.sc`. All critical fits (A–H), see `build-TM.md` §2. Print first |

## Brush units (×2 per rover)
| ID | Part | Type | Material | Status | Notes |
|---|---|---|---|---|---|
| BR-01 | Disc brush | Bought | Nylon | Chosen | Drillbrush 5" Marine (Ø127), 1/4" hex shank (D023) |
| BR-02 | Brush carriage plate | Designed | FDM | v1.3, **STL ready** (eccentric pod holes, `pod_dir`, M4 inserts; D051, D052) | `cad/BR-02_brush-carriage.sc`. Carries a TM-14 cap. Slides on 2 rods (D031) |
| BR-03 | ~~Guide-rod foot~~ | – | – | Not needed | Built into the top strip RV-03 (D035) |
| BR-04 | Guide rods | Bought | 8 mm 316 rod | – | ~70 mm ×2 per unit (Z 40–105 + foot) |
| BR-05 | Springs | Bought | Stainless | Not chosen | ID ≥ 8.5, ~15 mm travel |
| BR-06 | Hex socket coupler 1/4" → 8 mm shaft | Bought | Steel/stainless | Not chosen | Brush shank to stub shaft |
| BR-07 | Brush motor pod | – | – | – | Same as TM-10 + TM-14 (D031) |

## Body / rover (RV)
| ID | Part | Type | Material | Status | Notes |
|---|---|---|---|---|---|
| RV-00 | Rover layout | Layout | – | v0 | `cad/RV-00_rover-layout.sc` |
| RV-01 | End plate with shelf (front + rear, same part) | Designed | FDM | v2.3, **STL ready** (key-access holes, lip removed, D041/D042) | `cad/RV-01_end-plate.sc`. L-shape: plate + ears + lip + 127 mm shelf (D036). Print ×2, shelf-down. v1.0 archived |
| RV-03 | Top strip (ribbed, raised) | Designed | FDM | v3.4, **STL ready**, thruster-clamp inserts (D052), side lips + thruster clamp holes, brush tube holes +7 mm X (D037, D039, D043, D051) | `cad/RV-03_top-strip.sc`. 140 × 332, ribs, rod sockets, thruster + shaft holes (D035) |
| RV-07 | Electronics box cradle/straps | Designed | FDM | Next | Box chosen (D049): bolt through the 1554U's 4 internal Ø4 mounting holes (base, rear-facing) into a back wall on the front end plate's shelf, ideally merged into RV-01 |
| RV-06 | ~~Splice clip~~ | – | – | Merged | Part of the top strip RV-03 v3.0 (D039) |
| RV-04 | Electronics box | Bought | **Hammond 1554U2GYCL** (PC, clear lid, IP68 / NEMA 6P) | Chosen (D049) | 200 × 120 × 90.5 (base 75.5 + lid 15), on its side on the front shelf, lid forward, X 264.5–355, Z 46–166 |
| RV-05 | Thruster | Bought | – | Chosen | 1× ApisQueen U5, centre (D034) |
| RV-08 | Thruster clamp collar | Designed | FDM | v1.2, **STL ready** (captive clamp nut, pads screw into strip inserts, D052) | `cad/RV-08_thruster-clamp.sc`. Measure the U5 housing first (`thr_d`) (D043) |

## Electronics (see `electronics.md`, `procurement.md` §Electronics)
| ID | Part | Type | Status | Notes |
|---|---|---|---|---|
| EL-01 | Rover electronics set (Pi 5, Pico, 4× DRV8874, buck, sensors, LEDs) | Bought | Listed | D044–D046 |
| EL-02 | Ground station box + PSU + E-stop | Bought | Listed | D047 |
| RV-09A | Electronics tray (power layer) | Designed | FDM PETG | v1.0 (D049) | `cad/RV-09_electronics-tray.sc` + STL. Replaces the 1554UPL steel panel: 189.5 × 105.6 × 3, 4× M3 into the box's brass inserts (171.4 × 67.23). Standoffs for the IO perfboard (90×70) and power perfboard (50×70), 2 rows of M3 rail holes (fuse block, ESC, shunt), 2 end walls (40 tall, M3 heat inserts) carry the deck. 89.5 cm³ |
| RV-09B | Electronics deck (computer/vision layer) | Designed | FDM PETG | v1.0 (D049) | Same file + STL. Screws onto the tray walls (4× M3). Pi 5 standoffs (M2.5), forward-camera tower, hull-camera tower with a 45° face, 2 LED towers that double as glare shrouds, cable slot. 99.3 cm³. Prints plate-down, no supports |
| SW-01 | Software (`software/`) | Written | v0.1, tests pass | Hardware bring-up pending (D048) |
