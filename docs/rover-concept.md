# Rover concept (RV-00)

Status: **layout v0**, 2026-11-21. Master file: `cad/RV-00_rover-layout.sc` (both track modules linked from `TM-ASM`, plus placeholders). Images: `reference/RV-00_*.png`.

## Mission summary
- Tethered. Works on boat hulls to **2 m depth**.
- Two counter-rotating disc brushes, axes perpendicular to the hull, in the middle between the tracks. Off-the-shelf brushes.
- A water jet holds it against the hull. Close to neutral buoyancy (flotation).

## Coordinates
X = travel (rear = 0), Y = left/right (+Y = right), Z away from the hull. **The hull plane is Z = −54.8** (track cleat tips).

## Layout (v0 numbers)
| Item | Placement | Size | Notes |
|---|---|---|---|
| Track module R | as designed, Y +`mod_y` (183.5) | 429 × 49 × 110 | Drive + motor pod at **rear-right** |
| Track module L | **the same module turned 180° about Z**, Y −`mod_y` | same | Drive + pod at **front-left**. No mirrored parts (D022) |
| Brushes ×2 | X C/2, Y ±87 | Ø127 × 45 | Drillbrush 5" Marine, 1/4" hex shank. Tips 3 mm into the hull plane. Counter-rotating (D023) |
| Brush motor pods ×2 | above each brush, vertical | Ø56 × 110 (placeholder) | Same pod design as the drive (JGB37 + front cap) |
| Thruster ×1 | centre (C/2, 0), Z +5…+101 | Ø97 × 96 (ApisQueen U5) | Push water away from the hull through the top plate (D034) |
| Electronics box | front shelf, on its side, lid forward, X 280–355 | ~200 × 100 × 75 | Ready-made IP68 box, clear lid (D036) |
| Tether | rear, top | – | Power + data |

**Overall: ~430 × 418 mm footprint, ~180 mm tall (hull plane to top of the brush pods).** Inner-plate spacing `w_in` = 320 mm (D026). Thrusters: ApisQueen U5 pair, Ø97 × 96, at (45, −90) and (275, +90).

## Force budget (first estimate, to check in water)
- Counter-rotating brushes cancel each other's reaction torque. Their sideways drag mostly cancels too.
- Brush contact: ~10–20 N each to bite into fouling → ~30–40 N pushing the rover off the hull.
- Track traction: drive force ≤ ~25 N per track (D011). Climbing curved hulls needs normal force ≈ drive force / μ (μ ≈ 0.4–0.6 rubber on a fouled hull) ≈ 40–60 N.
- ~~Jet force target 80–100 N~~ → **revised ≈ 50 N** (D034): the counter-rotating brushes cancel their drag and the rover is slow, so the thruster mainly has to beat the brush springs plus a traction margin.
- One U5 (scaling from 7 kgf at 800 W): ~22 N at 150 W, ~36 N at 300 W, ~50 N at 500 W.

## Power (estimate)
| Load | Each | Count | Total |
|---|---|---|---|
| Drive motor | ~12 W | 2 | 24 W |
| Brush motor | ~25 W | 2 | 50 W |
| Thruster | ~150–500 W | 1 | 150–500 W |
| Electronics, camera, lights | ~10 W | 1 | 10 W |
| | | | **~250–600 W peak** |

**24 V system (D025, D034).** At 24 V that's up to ~25 A peak, so use thick tether power conductors (≥ 2.5 mm², preferably 4 mm²) and current-limit the thruster to what the supply can deliver.

## Decided (D026)
Cheap thrusters (U5 pair) · Ethernet + camera · foam flotation · spring-loaded brushes.

## Decided since (D027, D028)
- Body: module inner plates + **L-shaped printed end plates with shelves** + **printed ribbed top strip** (D035, D036). Thruster through the strip; brush units on the strip; IP68 electronics box on the front shelf.
- Two cameras (forward + hull) on a Pi 5 in a clear acrylic tube, white LEDs.
- Surface: 24 V supply + control station (designed later).

## Next
- Springs, longer brush stub shaft (rod sockets are in the strip).
- ~~Box joints~~ done (D033). Electronics tube saddles + end caps, thruster mount.
- Thruster mounts, electronics tube clamps, foam blocks → buoyancy budget.
- Surface supply/control (later).

## Sources
- Drillbrush 5" Marine spin brush: tractorsupply.com, zoro.com
- Hull cleaning review (adhesion methods, counter-rotating brushes): PMC7550414
- ApisQueen thrusters: ebay.com/str/apisqueenunderwaterthruster
- Blue Robotics T200: bluerobotics.com/store/thrusters/t200-thruster/
