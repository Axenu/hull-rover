# Build sheet: one track module (right) for the bench test (v2, 2026-12-02: spine + pins + 2 tension screws, D054)

Goal: one complete right-hand module (TM-ASM) on the bench, with the drive motor running,
for land-test Stages 1–2 (`land-test.md`). The bench outrigger TS-01 holds it upright.
Assembly views: `cad/TS-ASM_bench-module.sc`, image `reference/TS-ASM_bench-module_iso.png`.

## 1. Print order

Print the two small test parts first. They catch a wrong fit before you spend filament on the big plates.

| # | Part | File | Qty | Orientation | Check before going on |
|---|---|---|---|---|---|
| 1 | **TS-02 fit coupon** | `TS-02_fit-coupon_v1.0.stl` | 1 | Flat, labels up | Table in §2 |
| 2 | **TM-10 pod rear cap** | `TM-10_pod-rear-cap_v1.0.stl` | 1 | End face (label) on the bed, axis vertical | O-ring + tube fit, §2 |
| 3 | TM-14 pod front cap + motor cage | `TM-14_pod-front-cap_v3.1.stl` | 1 | **Flange face on the bed, no supports** (D059) | 608 + seal press in by hand/vise |
| 3b | TM-16 motor plate | `TM-16_motor-plate_v1.0.stl` | 1 | Flat, motor face down (counterbores up), no supports | Slides into the cage bore with no rock; gearbox boss goes through |
| 4 | TM-02 drive pulley half | `TM-02_drive-pulley_p8.0-z31_v2.1.stl` | 2 | Flange on the bed (axis vertical) | Shaft slides in with no rock |
| 5 | TM-03 idler pulley half | `TM-03_idler-pulley_p8.0-z31_v1.1.stl` | 2 | Flange on the bed | 608 press fit |
| 6 | TM-06 road wheel | `TM-06_road-wheel_v1.1.stl` | 4 | Axis vertical | Turns freely on the 10×1 tube |
| 7 | TM-04A tensioner slider | `TM-04A_tensioner-slider_v1.4.stl` | 1 | Largest flat face down | M8 nut and both M5 nuts drop into their pockets |
| 8 | TM-05 inner frame plate, right | `TM-05_inner-frame-R_p8.0-z31_v1.0.stl` | 1 | Flat, **diagonal** on the XL, track face down | Pin tube pushes into the 4 pockets snug |
| 9 | TM-07 outer frame plate, right (with spine) | `TM-07_outer-frame-R_p8.0-z31_v0.2.stl` | 1 | Flat, diagonal, **outboard face (label) down**: the spine grows up, no supports | 608 presses into the flat pocket and stands 2 mm proud |
| 10 | TS-01 bench outrigger | `TS-01_bench-outrigger_v1.0.stl` | 1 | Flat face with the label on the bed | Slides onto the Ø50 tube, clamps with the M4 |

**Settings (PETG, 0.4 nozzle):**
- **Structural parts** (plates, pulleys, wheels, slider, outrigger):
  - 0.2 mm layers
  - **4 perimeters**, 5 top/bottom layers
  - 40 % gyroid infill
- **Pod caps TM-14 and TM-10, motor plate TM-16:**
  - **100 % infill**, 5 perimeters, slow outer wall.
  - They are pressure parts: porous FDM walls leak at 2 m.
  - The O-ring grooves sit around the vertical print axis, so the sealing surface comes out smooth and round.
- **Supports:** none. TM-14 prints flange-down (D059); the 1.5 mm lip in the cage and the 4 mm bearing shoulder print as short bridges.
- **Elephant's foot:** compensate it in the slicer (≈ 0.2 mm). Otherwise the 608 pockets on the bed face come out tight.

## 2. Fit checks (TS-02 coupon and the rear cap)

Every size here comes from one parameter in the part files. If one is off, tell me the measured fit and I'll change that parameter everywhere and re-export.

| Mark | Hole | Size | Used in | Good fit |
|---|---|---|---|---|
| A | 608 pocket | Ø22.15 × 7 | Pulley halves, outer plate, TM-14 rear | 608 presses in by thumb/vise, doesn't fall out |
| B | Seal + bearing pocket | Ø22.10 | TM-14 front (8×22×7 seal + 608) | Slightly tighter than A |
| C | D-bore | Ø8.15, flat at 3.55 | Drive pulley | Filed shaft slides in, no rocking |
| D | Axle clearance | Ø8.4 | Idler slot width (M8 bolt) | M8 bolt slides through freely |
| E1 | Slider sleeve bore / pin pocket | Ø10.2 | TM-04A, road-wheel pin pockets in both plates (D054) | 10×1 tube pushes in snug |
| E2 | Road-wheel bore | Ø10.4 | TM-06 | Wheel spins freely on the 10×1 tube |
| F | Sleeve hole + M3 nut pocket | Ø5.2 / hex 5.7 AF × 3 (from the bottom) | Pulley halves | Ø5 sleeve slides; M3 nut drops in and can't turn |
| G | M4 heat-set insert | Ø5.6 × 4 | Plates, carriages, strip | Insert melts in straight, flush |
| H | M8 nut pocket | Hex 13.2 AF × 3 | Slider (idler nut) | Nut sits in without turning |

**Rear cap TM-10:**
- Fit the 40×3 O-ring and grease it.
- Push the cap into the Ø50 tube.
  - **Good:** firm push by hand, no wobble.
  - **Too loose or too tight:** tell me the tube's measured ID (`pipe_id` = 46.4).
- Screw the M12 gland into the printed thread.
  - If it binds, chase the thread with an M12×1.5 tap.

## 3. Hardware for one right module + bench

| Item | Qty | Notes |
|---|---|---|
| S608-2RS (stainless) | 5 + 1 | 2 idler, 2 pod cap, 1 outer plate; +1 as the outrigger castor |
| Shaft seal 8×22×7 NBR | 1 | Lip facing the wet side (toward the pulley) |
| O-ring 40×3 NBR | 3 | 2 on TM-14, 1 on TM-10; + silicone grease |
| PVC tube Ø50 × 1.8 | 135.5 mm | Cut square; deburr inside |
| 8 mm 316 rod → **drive shaft TM-13** | 103.6 mm | File the 0.5 mm flat over the **outer 56 mm** (pulley + collar). The pod end stays round |
| Shaft coupler 6→8 mm, **clamp type** | 1 | Ø ≤ 18, L ≤ 23 (D051). Clamp hubs, not set screws: it holds the shaft outward (D053) |
| **Shaft collar Ø8, stainless** (DIN 705 A, Ø16 × 8) + washer 8.4×16×1.6 A4 | 1 + 1 | Outer end. Replaces thread + nyloc (D053) |
| M3×30 SHCS A4 + M3 nut + sleeve Ø5×0.9 × 26.8 | 6 + 6 + 6 | Pulley halves (3 drive, 3 idler) |
| M8×80 hex bolt A4 + M8 nut + DIN 988 8×14×1 ×2 + spacer tube 8×12×19 + slider sleeve 10×1 × 11 | 1 set | Idler stack |
| **10×1 316 tube × 42.5** | 4 | Road-wheel pins: push into the inner-plate pockets; the outer plate's pockets close them (D054) |
| M5×35 SHCS A4 + M5 nut | **2** | Tension screws (right), above and below the idler axle |
| **M4 heat-set inserts** (short, Ø5.6 × 4) | 11 | Inner plate: 4 cap + 2 bottom ear (inboard face), **2 lock (top of the bosses, from above)**, 3 spine (track face). Fit all now |
| M4×10 SHCS A4 | 4 + 3 | Pod cap → plate; outer plate spine → inner plate |
| M3×8 SHCS A4 | 3 | Motor gearbox → TM-16 plate (`mh_ang` 30° assumed: the 3 holes next to the shaft side) |
| M3×8 DIN 7991 A4 (countersunk) + **M3 heat-set inserts** (Ø4 × 5.7) | 3 + 3 | TM-16 plate → TM-14 cage, radial (D058). Inserts go into the plate rim |
| M3 × 8 self-tapping (A2/A4) | 4 | Tube retention: 2 at the front cap, 2 at the rear cap (D053) |
| **M12×1.5 IP68 cable gland** (3–6.5 mm cable) | 1 | Screws into TM-10's printed thread |
| 6-core cable ~5 mm OD (PUR) | 2–3 m | Motor ± + encoder 4 wires |
| **Bench (TS-01):** M8×25 hex bolt, M8 washer, M8 nut, M4×20 SHCS, M4 nut | 1 each | Castor axle + clamp |

**Tools:**
- 2.5 / 3 / 4 mm hex keys (the 3 mm one ≥ 45 mm long to reach the spine screws), 13 mm wrench (idler only)
- soldering iron with an M4 insert tip
- file (D-flat), pipe/hack saw
- 3.2 mm drill (tube holes)
- M12×1.5 tap (optional)

## 4. Assembly order

1. **Inserts:** heat-set 6 M4 inserts into the inner plate TM-05 from its inboard face (4 pod cap, 2 bottom ear at Z −35), 2 into the **top of the lock bosses** at the plate ends, and the 3 spine inserts from its **track face**. Then push the 4 road-wheel pins (10×1 × 42.5) into their pockets.
2. **Pulleys:**
   - Idler: press a 608 into each idler half.
   - Both pulleys: put an M3 nut into each hex pocket and push the 3 sleeves through one half.
   - Join the halves and tighten the M3×30 with a 2.5 mm key until the sleeves clamp. The plastic must not squeeze.
3. **Pod front cap TM-14:**
   - Press the seal (lip toward the pulley side), then the front 608, into the front pocket. Press the rear 608 into the rear pocket.
   - Heat-set the 3 M3 inserts into the rim of the motor plate TM-16.
   - On the bench: bolt the gearmotor to TM-16 with 3× M3×8 (straight down into the counterbores, plain 2.5 mm key).
   - Fit the clamp coupler on the motor shaft; don't tighten it.
   - Slide motor + plate into the back of the cage until the plate stops on the lip. Turn it until the 3 inserts show in the cage holes; only one way lets the shaft line up.
   - 3× M3×8 countersunk through the cage wall into the inserts. The heads sit flush, so the tube still slides over.
   - **Motor out later:** tube off, 3 screws, pull the motor + plate out backwards. The cap stays on the plate.
4. **Cap to plate:** flange flat against the plate (the seal faces the Ø30.3 hole), 4× M4×10 into the inserts from the pod side, **finger-tight only**. The cap has no spigot any more (D059): the shaft centres it in step 10.
5. **Drive shaft:**
   - Slide it in from the track side: through the seal and both bearings, into the coupler. The filed flat points to the pulley end.
   - Don't tighten the coupler yet.
6. **Drive pulley:** slide it onto the D-flat between the plates.
7. **Road wheels:**
   - Slide the 4 wheels onto the pins.
8. **Idler and slider:**
   - Idler stack: plate, shim, idler, shim. The M8×80 goes from the outer plate side.
   - The slider with its sleeve and captive M8 nut goes on the inner side.
   - Both M5 tension screws come from the front (above and below the axle). Turn them evenly so the slider stays square.
9. **Track and outer plate:**
   - Fit the track, then the outer plate TM-07: the 4 pins locate it, the spine lands on the inner plate.
   - 3× M4×10 through the spine counterbores into the inserts (3 mm key). Then the idler M8 with the 13 mm wrench.
   - Tension with both M5 screws until the top run deflects ~5 mm.
   - **Track change later:** 3× M4 + idler bolt + shaft collar, lift off the outer plate.
10. **Shaft end:**
    - Through the cage windows, slide the coupler along the motor shaft until it touches the rear 608 inner race. Tighten its motor-side clamp.
    - Fit the washer and collar on the outer end and set the collar against the washer with ~0.1 mm end play.
    - Tighten the coupler's shaft-side clamp.
    - Turn the shaft by hand: it must spin freely through all three 608s. Then tighten the 4 cap bolts in a cross pattern and check it still spins freely.
    - The shaft is now held outward by the coupler and inward by the collar.
11. **Pod tube:**
    - Grease the O-rings and push the tube over TM-14 until it touches the flange.
    - Feed the cable through the gland in TM-10 and connect the motor. Push TM-10 in until its rim touches the tube.
    - Drill the tube Ø3.2 at the 4 pilot holes (3.5 mm from each tube end, top and bottom) and fit the M3 self-tappers.
    - The holes sit on the wet side of the O-rings, so they don't leak.
12. **Bench outrigger:**
    - Clamp TS-01 on the tube near the rear cap, castor down. It sits ~20 mm from the cap.
    - Set the castor level with the track: both touch the floor.

## 5. Measure while it's apart (for the CAD)

`enc_len` (encoder length), the 3 gearbox holes next to the shaft (`mh_ang`), coupler OD × length, tube ID.
Send me the numbers. The cage, rear cap and pod lengths follow them.

## 6. Fitting to the rover and taking it off (D056)

The module goes on and off as one unit: nothing inside it is undone.

- **Fit:**
  1. Slide the module in sideways under both end-plate shelves until the inner plate meets the bottom ears. The keys under the shelves drop into the notches in the plate's top edge.
  2. Fit 2× M4×12 from above through the shelf holes into the lock bosses (3 mm key, straight down).
  3. Fit 2× M4×10 through the bottom ears into the plate (from underneath, 3 mm L-key or ball-end key).
  4. Connect the motor cable (today: through the box gland; see TM-12).
- **Remove:** cable, 2 screws from above, 2 bottom-ear screws from below, slide out sideways. The top strip stays on the rover: it is screwed to the shelves, not to the modules.
