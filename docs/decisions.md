# Decision log

Format: one entry per decision. Status is Proposed, Accepted, or Superseded.

---

## D001 – Each track side is a self-contained module
- **Status:** Accepted (user requirement, 2026-11-21)
- **Decision:** a track side (frame, drive sprocket, idler, tensioner, support wheels, track) is one unit that attaches to the central chassis.
- **Why:** easy maintenance and swap-out. One spare module keeps the rover running.

## D002 – Where the drive motor lives
- **Status:** Accepted, option 1 (user, 2026-11-21). See D007 for where it sits
- **Options:**
  1. *Motor inside the module* (sealed motor pod). The module is fully independent and connects through one wet-mate connector. Easiest to remove. Each module costs more.
  2. *Motor in the central hull*, driving the module through a shaft or coupling. The modules are simpler, but the drive shaft must be separated at the interface.
  3. *Magnetic coupling* through the wall of a sealed hull. Nothing passes through the wall and nothing seals a rotating shaft, but it adds parts.
- **Leaning:** option 1, with a brushless motor that runs wet (flooded) or sits in a sealed gearmotor pod. Decide once the track and torque are known.

## D003 – Units and coordinates in CAD
- **Status:** Accepted
- **Decision:** millimetres. Z is up in the module's design frame. X runs along the direction of travel. Y is outward from the rover centreline.

## D004 – Drive pulley: HTD-style toothed pulley, pitch settled by a test print
- **Status:** Accepted (2026-11-21)
- **Decision:** the drive sprocket is a toothed pulley with rounded grooves that fits the track's inner teeth. All of it is parametric (`cad/TM-02_drive-pulley.sc`): pitch, tooth count, tooth width and height, FDM clearance, pitch-line offset, width, bore.
- **Why:** the track looks like a thick-backed HTD-8M-style belt with no markings. The measured pitch (8.2 mm) and the photo (~8.0 mm) disagree, and a 0.2 mm error adds up to 2 mm over 10 teeth in mesh. Printing both versions and trying them on the belt is the fastest reliable way to tell.
- **Test parameters:** 20 teeth, clearance 0.25 mm per side, 12 mm wide, 8 mm bore, `pld` 0.686 mm (assumed).
- **Groove profile (v1):** a U-shape with parallel sides, 5.7 wide × 4.05 deep with a full round bottom. A true HTD involute-like flank can come later if the fit needs it.
- **Tip rounding (v1.1, 2026-11-21):** the groove mouths are rounded with `tip_r` = 0.75 mm, matching the belt's root radius. v1 had sharp corners there that would cut into the belt. Delete any v1 prints.

## D005 – FDM printing is the main manufacturing method
- **Status:** Accepted (user, 2026-11-21)
- **Consequence:** start with 0.2–0.3 mm clearances. Avoid steep overhangs. Print pulleys flat (axis vertical) so the teeth come out accurate in X/Y. Filament choice for seawater is TBD (PETG or ASA are likely candidates).

## D006 – Every part carries its marking, and files are named to match
- **Status:** Accepted (user, 2026-11-21)
- **Marking on the part:** an engraved label with the part ID and revision (`TM-02 v1.1`), plus a second line with the key variant values when a part comes in variants (`P8.2 Z20`).
  - Built from text parameters `part_id` and `rev` and the design's own parameters, so every exported variant labels itself correctly.
  - Engraved, not embossed, 0.6 mm deep (`label_d`), bold sans (Noto Sans Bold), ≥ 3.5 mm cap height (`label_h`). It goes on a face with no fit or sealing role, ideally the face that prints facing up.
- **Part IDs** come from `parts.md` (e.g. `TM-02`). New parts get an ID there before they are modelled.
- **Revision:** `vMAJOR.MINOR`. Raise the minor number when fit or shape changes, and the major number when the part's concept changes. Adding the label alone did not raise the revision.
- **File names:**
  - Design: `cad/<ID>_<name>.sc`
  - Prints: `cad/<ID>_<name>_<variant>_<rev>.stl`, for example `TM-02_drive-pulley_p8.2-z20_v1.1.stl`.

## D007 – Module layout: flat, 2 × 20T pulleys, motor pod inboard on the drive axis
- **Status:** Accepted (user, 2026-11-21)
- **Layout:** drive pulley at the rear (origin), idler at the front, the same 20T pulley at both ends. Axle spacing `C = (109 − 20) × pitch / 2` = **364.9 mm** at 8.2 pitch (356.0 at 8.0). Envelope ≈ 446 × 81 × 27 mm. Master file: `cad/TM-00_module-layout.sc`.
- **Motor pod:** the gap between the upper and lower belt runs is only ~43 mm, too small for a sealed housing. The pod therefore sits **inboard, on the drive pulley's axis**, mounted to the module's inner frame plate. Placeholder: Ø57 × 130 mm.
- **Load path:** the pulley runs on its own 608 bearings in the frame. The motor drives it through a coupling, so the gearbox never carries the belt load.
- **Open:** a 365 mm span needs **road wheels** on the lower run to press the track onto the hull, plus a tensioner with roughly ±5 mm travel on the idler.

## D008 – Axle hardware: 8 mm 316 stainless + 608 bearings
- **Status:** Accepted (user, 2026-11-21)
- **Decision:** 608 bearings (22×8×7), stainless (S608-2RS) or all-plastic, on 8 mm 316 rod or M8 A4 screws. Every pulley and wheel uses this.

## D009 – Motor: cheap brushed gearmotor in a home-made dry pod (option A)
- **Status:** Accepted (user, 2026-11-21). Refines D002.
- **Decision:** a JGB37-520 class 12 V brushed gearmotor with Hall encoder (37 mm, 6 mm D-shaft, same size as the Pololu 37D) in a pod made from PVC or acrylic tube with printed O-ring end caps. Two 6×16×5 lip seals in series on the shaft, and a cable gland potted in epoxy. About €20–35 per module.
- **Why:** cost. The Pololu + Blue Robotics route costs about €150–200 per module.
- **Torque concern (user):** buy two gear ratios for testing (~60 rpm and ~30 rpm) and measure the pull per track. 1 N·m at the pulley ≈ 38 N per track.
- **Planned upgrades:**
  - **B (next):** a magnetic coupling through a closed end cap, which removes the shaft seal and adds slip protection. The pod's front end cap is designed as a separate part so B can replace it.
  - **C (later):** a brushless motor running in water with a printed reduction gearbox. The user is interested; revisit once the rover works.
- **Rejected for now:** D (oil-filled, messy to service, against R2) and E (waterproof servos rated IP67, not for continuous submersion).

## D010 – Pulleys have side flanges and print as two identical halves
- **Status:** Accepted (2026-11-21)
- **Why:** the track has no centre guide, so flanges keep it on the pulleys. A pulley with flanges on both sides can't be printed flat, because the top flange would hang over the grooves.
- **Decision:** each pulley is two identical halves. Each half prints with its flange on the bed and has a 608 pocket in its outer face. The halves are flipped and bolted together with 3× M3 at r = 16 mm (120° apart, so they line up after flipping).
- **Values:** flange 2.5 mm thick, 3.5 mm above the tooth land. 0.5 mm side clearance per side to the 27 mm belt (28 mm between flanges). Total pulley width 33 mm.
- **Hardware per pulley:** 2× 608, 3× M3×30 A4 + nuts, and an 8 mm ID spacer tube 19 mm long between the inner races, so that clamping the axle doesn't squeeze the bearings.
- **Applies to:** TM-03 idler now. The drive pulley (TM-02 final) uses the same halves, with a coupling to the motor on its inboard side.

## D011 – Pulleys grow to 31 teeth (~80 mm OD). Supersedes the 20T size in D007
- **Status:** Accepted (user, 2026-11-21)
- **Why:** the track is 18.8 mm thick including cleats. A ~51 mm pulley bends it too tightly, which shortens belt life.
- **New values (8.2 pitch):** tooth-land OD 79.5 mm, flange OD 86.5 mm. Axle spacing `C = (109 − 31) × 8.2 / 2` = **319.8 mm** (312.0 at 8.0). Module envelope ≈ 429 × 110 × 27 mm. Gap between the belt runs **72 mm** (was 43).
- **Consequences:**
  - 1 N·m at the pulley now gives **~25 N per track** (was 38). The ~30 rpm motor becomes the main candidate (≈ 0.13 m/s).
  - The 72 mm gap means a Ø50 pod would now fit **inside** the track loop (see open question in D012).
  - Idler halves gain 6× Ø12 lightening and flushing holes (R8): ~60 cm³ per half.
  - The TM-02 z20 test pulleys still answer the pitch question. Only the final pulleys change size.

## D012 – Motor along the track (inboard side), bevel gear head into the drive pulley
- **Status:** Accepted (user, 2026-11-21). Replaces the "pod on the drive axis" placement in D007.
- **Layout:** the pod tube lies along X on the inboard side of the track, with its axis at the pulley-axis height (Z = 0), Y = `pod_y` (−53.5 mm). A gear head at x = 0 turns the drive 90° into the drive pulley's axis. Module ≈ 95 mm wide (Y −81.5…+16.5), no inboard bulge. Pod bottom is ~27 mm above the cleat tips.
- **Why not a worm gearmotor (considered, rejected):** cheap worm motors (JGY370 30 rpm) are rated ~0.5 N·m (stall ~1 N·m), only ~13 N per track on the 31T pulley. Worm efficiency at high ratios is ~40–60%, worse when starting. Larger worm boxes (~58 mm) don't fit.
- **Correction:** an earlier note said the pod could sit "inside the loop", making the module ~45 mm wide. Wrong: the space inside the loop is only belt-wide (27 mm) across the track, too narrow for a 37 mm motor in a tube.
- **Gear head:** a metal bevel pair (module ~1, 1:1, or 2:1 for more torque) in a greased, dry, printed end cap. The output shaft (8 mm 316) runs in 608 bearings and leaves through an 8×22×7 lip seal into the drive pulley, which is clamped on the shaft. The gear head is the separate end cap planned in D009, so the magnetic coupling (B) can still replace the seal later.
- **Not self-locking:** hold position with the motor driver's brake mode (motor terminals shorted). The motor's high gearing and the jet's push help.

## D013 – Side frame: one inboard plate, cantilevered axles
- **Status:** Accepted (2026-11-21), v0.1
- **Decision:** a single 6 mm plate on the inboard side (Y −17.5…−23.5). Pulleys and road wheels sit on 8 mm axles cantilevered from it. Nothing on the outboard side.
- **Why:** the track can be slid off outward after loosening the tensioner, with nothing else taken apart (R3). Half the frame weight. Axles are short (~33 mm), so a one-sided mount is fine.
- **Values:** plate 409.8 × 80 mm, 15 mm corner radius. Bottom edge at Z −40, ~15 mm above the cleat tips. 4 road wheels Ø24, axles at Z −24, between the pulleys. Idler slot ±6 mm.
- **Open:** ~~the plate needs splitting~~ prints diagonally on the Prusa XL (D015). Tensioner screw block. Chassis mount (quick release). The left/right modules are mirror images.

## D014 – Motor straight out from the drive pulley (back to coaxial). Supersedes D012
- **Status:** Accepted (user, 2026-11-21)
- **Why:** simpler and better for a first prototype. No bevel stage, gear head or extra alignment. No gearing loss. One plain tube with one seal. €5–10 cheaper per module. The cost is ~130 mm of pod sticking inboard at the rear of each module, which the body has to make room for (rear corners, can be wrapped in flotation).
- **Drive train:**
  - Motor (6 mm D-shaft) → 6→8 mm coupling inside the dry pod → 8 mm 316 stub shaft in 2× 608 in the pod's **front cap** → 8×22×7 lip seal at the wet end → through the frame plate → drive pulley clamped on the stub (D-flat).
  - The gearbox never sees belt load. The front cap carries it and bolts to the frame plate.
- **Note:** the JGB37 output shaft is off-centre on the gearbox (~7 mm), so the motor sits off-centre in the tube. Measure it on arrival.
- **Still possible later:** magnetic coupling in place of the seal (B, D009), by replacing the front cap.

## D015 – Printer: Prusa XL (360 × 360 mm bed)
- **Status:** Fact (user, 2026-11-21)
- **Consequence:** the 410 × 80 mm side frame prints in one piece laid **diagonally** (needs ~347 mm at 45°). No split needed. Long parts up to ~480 mm can still print diagonally if they're narrow.

## D016 – Road wheels: plain rollers on bolt shanks, no flanges
- **Status:** Accepted (2026-11-21), TM-06 v1.0
- **Decision:** Ø24 × 28 mm rollers on the inner teeth of the lower belt run (axle Z = −24). The bore (8.4 mm printed) runs on the smooth shank of an M8×60 DIN 931 A4 bolt cantilevered from the frame. 1.5 mm hub bosses keep the rim off the plate and the washer.
- **Why:** no bearing to corrode, tolerates sand, cheap. ~100 rpm at 0.13 m/s is gentle for a plastic-on-stainless bushing. No flanges, because the pulley flanges and the frame plate guide the belt. Wheel flanges would have needed > 33 mm total width.
- **Watch:** if the belt walks outward between the pulleys under side load, add small conical flanges (v1.1).

## D017 – Tensioner: slider + anchor with a pull screw, clamped by the idler axle nut
- **Status:** Accepted (2026-11-21), TM-04 v1.0
- **Decision:** the idler axle (M8×70 DIN 931) clamps the idler, the frame slot and the slider block (TM-04A, 24×14×30) together. An M5 screw from the fixed anchor block (TM-04B, 12×14×32, 2× countersunk M4 through the frame) pulls the slider toward the idler end via a captive nut.
- **To adjust:** loosen the axle nut → turn the M5 screw → retighten. Track change: loosen the screw fully → idler moves 12 mm toward the drive → slide the track off outward (R3).
- **Why countersunk anchor screws:** the idler flange passes within 1 mm of the plate's track side.

## D018 – Drive pulley: idler halves with a D-bore, clamped by collar + nut
- **Status:** Accepted (2026-11-21), TM-02 v2.0
- **Decision:** the same flanged two-half design as TM-03 (D010), but with an 8.15 mm bore whose flat sits 3.55 mm from centre (0.5 mm flat on the shaft). Torque goes through the flat. A shaft collar on the inboard side and an M8 nyloc nut on the threaded stub end hold it axially. No bearings in the pulley; the front cap carries the load.

## D019 – Pod front cap carries the drive shaft and locates on the frame
- **Status:** Accepted (2026-11-21), TM-14 v1.0
- **Layout (module Y, from the frame outward):**
  - Ø29.8 locating step in the frame's Ø30.3 hole (wet face Y −18)
  - seal 8×22×7 + front 608 in one Ø22.1 pocket (14 deep)
  - Ø14 shoulder bore
  - rear 608 in a Ø22.15 pocket at the tube end (Y −55)
  - bearing centres 23 mm apart
- **Mounting:** Ø74 × 6 flange with 4× M4 at r = 30, countersunk on the frame's track side (the pulley flange passes within 1 mm).
- **Tube:** slides over the Ø45.6 body and seals on 2× O-ring 40×3 (groove bottom Ø41.2) for 46.4 mm ID pipe. The tube end butts the flange.
- **Printing:** stand it on the tube end, with supports under the flange. The bearing pockets stay round and coaxial.
- **Waits for:** the actual pipe ID (`pipe_id`), and the motor holder at the other end (rear cap, TM-10).

## D020 – Assembly check, 2026-11-21
- `cad/TM-ASM_track-module.sc` links every part file (update with `component.update_links` after a part changes).
- **Collision check:** no collisions between real parts. The only overlaps are the simplified track body (solid down to its tooth tips) against the pulley teeth, as expected.
- **Found and fixed:** `TM-03_idler-pulley.sc` on disk was still the 20-tooth version without lightening holes. The 31T edits had only ever existed in the app's memory. Fixed and checked on disk. All part files now read z = 31, pitch 8.2.
- **Plastic total per module** (solid-volume basis): ~531 cm³ (frame 169, front cap 58, drive pulley 126, idler 119, 4 road wheels 45, tensioner 13). Real mass depends on infill. Needed for the buoyancy budget later.

## D021 – Two frame plates, outer one removable. Supersedes the single plate in D013
- **Status:** Accepted (user, 2026-11-21)
- **Why (user):** bolts in printed holes would tilt as the plastic creeps. A check also showed the single 6 mm plate bending flatwise under belt tension (≈18 mm bow / 13° pulley tilt at 100 N per run, ≈4.5 mm / 3° at 50 N). With both ends supported, the steel axles carry the loads between the two plates.
- **Decision:** add an outer plate TM-07 (mirror of TM-05 at Y +17.5…+23.5: same road-wheel holes, idler slot and windows). It has a Ø30 × 2 mm boss with a 608 pocket for the outer end of the drive shaft (1 mm lip on the track side).
- **Spacing without extra standoffs:** each road wheel turns on a **10×1 mm 316 tube, 35 mm long**, clamped between the plates by its M8 bolt. The tube is the spacer, and the wheel bore (10.4) runs on it. The idler's bearings + 19 mm inner spacer + shims clamp the same way.
- **Track change:** undo 4 road-wheel nuts + the idler nut (+ the drive-shaft retainer) → lift off the outer plate → slide the track off. M8 A4 wing nuts make it tool-free. The axle bolts stay in the inner plate (heads inboard).
- **Consequences:** road wheel → v1.1 (bore 10.4). The ribs proposed for the single plate are not needed. The drive shaft lengthens to reach the outer bearing.

## D022 – Both track modules identical; the left one is turned 180°
- **Status:** Proposed (2026-11-21), used in RV-00
- **Decision:** both sides use the same TM module. The left one is rotated 180° about Z, so its drive and motor pod are at the front-left, the right one's at the rear-right.
- **Why:** no mirrored parts, one spare fits either side (R7), and the two inboard pods no longer face each other across the rear. The left drive just runs reversed in software.

## D023 – Brushes: 2× Drillbrush 5" Marine, counter-rotating, side by side in the middle
- **Status:** Proposed (user direction, 2026-11-21)
- **Decision:** Ø127 (5") nylon disc brushes, 1/4" hex shank, ~$11–14 each. Axes perpendicular to the hull, at X 160 / Y ±70. Each is driven by its own motor pod, the same design as the drive pods (JGB37 class, ~150–300 rpm).
- **Why counter-rotating:** the reaction torques and sideways drag cancel. Spinning brushes also add some suction toward the hull.

## D024 – Water jet: 2 thrusters in the diagonal free corners
- **Status:** Proposed (2026-11-21)
- **Decision:** two vertical thrusters at (45, −80) and (275, +80), pushing water away from the hull. Target ~4–5 kgf each (see `rover-concept.md` force budget). Type not chosen (cheap ApisQueen class vs T200).

## D025 – 24 V tethered power, electronics in a Ø75 tube on the centreline
- **Status:** Proposed (2026-11-21)
- **Why:** ~200 W peak. At 12 V the tether drop is too large; at 24 V it's ~8 A. **Order the 24 V versions of the JGB37 motors.**
- **Decision:** 75 mm PVC pipe + printed end caps, X 40–280 on the centreline: MCU, 4 motor drivers, 2 thruster ESCs (if not built in), 5 V buck.

## D026 – User choices for the rover systems (2026-11-21)
- **Thrusters: cheap → ApisQueen U5 pair (CW + CCW)**: 12–24 V, 800 W max, rated 7 kgf (plan for ~4–5 kgf real), ~97 × 97 × 96 mm, ~290 g. The CW/CCW pair cancels the thrusters' reaction torque. Run on the 24 V bus at partial throttle. **Risk:** a retailer lists the set as fresh water only → rinse with fresh water after every dive, coat exposed metal. Updates D024.
- **Tether: Ethernet + camera.** Power pair (24 V) + Ethernet in the tether. The camera goes on the Ethernet (IP camera / SBC camera). Camera direction and lights still open.
- **Flotation: closed-cell foam** (PVC/XPS, fine at 2 m), shaped blocks on top. Sized from the mass/volume budget.
- **Brushes: spring-loaded** so they keep contact on curved hulls. Needs a mount on the body frame (next).
- **Layout change:** U5 size forced `w_in` 300 → **320 mm** (rover ≈ 418 mm wide), thrusters at Y ±90. The module positions now follow `mod_y` in RV-00. Collision check: clean.

## D027 – Body frame: 2020 aluminium deck above everything, with drop brackets to the modules
- **Status:** Accepted (user chose aluminium extrusion, 2026-11-21), layout v0 in RV-00
- **Why up there:** below Z ≈ 83 everything is taken (modules, pods, thrusters, electronics tube). The deck at **Z 85–105** crosses over all of it.
- **Members (2020, anodised 6063):**
  - 2 cross beams at X = C/2 ± 100, 300 mm long
  - 2 side rails at Y ±115, 180 mm
  - 2 bridges at X = C/2 ± 50, 210 mm, for the spring-loaded brush units
  - Total ≈ 1.4 m of profile
- **Module mounts (TM-08):** 4 drop brackets from the beam ends down to the inner plates' upper band (Z 26–40, above the windows). They sit at X = C/2 ± 100, symmetric about the module's middle, so the same holes fit the normal and the 180°-turned module (D022). Quick-release detail still to design.
- **Corrosion:** aluminium + stainless in seawater → nylon washers / Tef-Gel between them, fresh-water rinse after every dive.
- **Collision check:** clean.

## D028 – Cameras and lights: two cameras on a Raspberry Pi 5, in a clear acrylic electronics tube
- **Status:** Proposed (user: "both" directions, white LEDs, 2026-11-21)
- **Decision:** the Pi 5 (2 camera connectors, Ethernet to the tether) sits in the electronics tube, which becomes **clear acrylic Ø75**. One camera looks forward through the front cap. The other looks down at the hull through the tube wall just ahead of the brushes (X ≈ 240–280 is clear between the front thruster and the left pod). 2 white LED modules beside them.
- **Surface side:** 24 V supply + control station, to be designed later (user).

## D029 – Box frame: front/rear end plates between the modules. Supersedes the cross beams and drop brackets in D027
- **Status:** Accepted (user, 2026-11-21), layout in RV-00
- **Why (user):** the deck-only frame was weak lower down. The modules could twist relative to each other, and the frame could shear into a parallelogram on the thin drop brackets. Two module inner plates + two end plates make a closed ring, and with the deck on top a box: much stiffer in torsion and racking.
- **End plates (printed, 6 mm):** 320 × 145 mm (Y ±160, Z −40…+105), flush with the module plate ends (rear X −45…−39, front X C+39…C+45). They clear the motor-pod flanges and tensioner blocks by 2–3 mm. Need lightening windows, a cutout in front for the forward camera, and the tether entry at the rear.
- **Deck:** 2 rails at Y ±115 now run the full length between the end plates (~398 mm) and bolt to them. The 2 brush bridges stay (X = C/2 ± 50, 210 mm). Cross beams and drop brackets removed.
- **Module attachment (TM-08):** 4 corner joints per module, between the inner plate and the end plates. They sit at X −35 / C+35 and Z ±32, symmetric about the module middle, so the turned module fits too. They clear the pod flange (needs Z > 22 at X −30) and the tensioner anchor (Z ≤ 16). The module plates' 15 mm corner radius may need to shrink there. To pull a module: undo its 4 corner joints → slide it out sideways (the pod slides along inside the box).
- **Collision check:** clean.

## D030 – Pitch confirmed: 8.0 mm
- **Status:** Accepted (user test print, 2026-11-21)
- **Result:** the 8.2 test pulley only fitted when forced; 8.0 fits (HTD 8M standard). Set in every part and assembly file; checked on disk.
- **New values:** pulley tooth-land OD 77.6 mm, flange OD 84.6 mm. Axle spacing **C = 312.0 mm**. Module/track length ≈ 420 mm. Hull plane Z −53.8. Frame plates 402 mm long. Deck rails 390 mm.
- **Placements now parametric:** in TM-ASM (idler, road wheels) and RV-00 (C, hull plane, left module), so a future belt-value change moves everything.
- **STLs ready:** TM-02 drive pulley v2.0, TM-03 idler v1.0 (both p8.0 z31, print ×2 halves each per module). Frame plates wait for the corner-joint holes (D029).

## D031 – Spring-loaded brush units: reuse the drive front cap on a sliding carriage
- **Status:** Accepted (2026-11-21), BR-02 v1.0 + layout in RV-00
- **Decision per brush:**
  - Motor tube (Ø50 pipe, ~100 mm) + **the same front cap TM-14** (2× 608, seal, 8 mm stub shaft), turned to point at the hull.
  - The cap bolts to a **carriage plate BR-02** (120 × 74 × 6, the same Ø30.3 locating hole and 4× countersunk M4 pattern as the frame plate).
  - The carriage slides on **2 vertical 8 mm 316 rods** (X = C/2 ± 50, under the deck bridges). The bore is 8.4 in 20 mm printed bosses (plain bushing).
  - Compression springs on the rods, between the carriage bosses and the bridges, push the brush toward the hull. A collar or nut on each rod end is the bottom stop.
  - The brush's 1/4" hex shank goes into a hex socket coupler on the stub shaft. 27 mm free between the cap's wet face and the brush top.
- **Layout changes:** brushes moved to **Y ±77** (at ±70 the cap flange would hit the electronics tube). Thrusters to **X 43 / C−43** to stay clear of the brushes. Nominal carriage height Z 15 (`carr_z`).
- **Commonality:** 4 identical motor pods per rover (2 drive + 2 brush), only the motor speed differs.
- **Collision check:** clean.
- **To do:** rod top clamps on the bridges (BR-03), spring choice (rate / travel ~15 mm), hex coupler source, brush motor speed.

## D032 – Closed box with an HDPE top plate (variant A). Supersedes the 2020 deck in D027/D029
- **Status:** Accepted (user, 2026-11-21), layout in RV-00
- **Structure:** a closed box made of the two module inner plates (Z ±40), two printed end plates (320 × 80 × 6) and a **top plate of 8 mm HDPE** (402 × 332) resting on the inner plates at Z 40–48. The belts stay uncovered: the top run rises to Z +54, above the plate. Joined with angle brackets along the edges (to design).
- **Why (user):** easy to print and build, very rigid: the top plate takes torsion as a skin, not a few rails. Removes all 2020 profile and the aluminium/stainless corrosion issue. HDPE: marine-proof, jigsaw-cut, density 0.95 (slightly buoyant).
- **Top plate holes:** 2× thruster Ø99 (thrusters mounted through it, blowing up through the plate), 2× brush shaft Ø20, 4× guide rod Ø8.2, hull camera Ø30 at X = C−60 (nothing below it).
- **Brush units flipped above the plate:**
  - The guide rods stand up from the plate (Z 40–105).
  - The carriage (BR-02, unchanged) rides above it at Z 62 nominal. **The top plate is the bottom stop**, giving 7 mm of drop.
  - The springs sit on the rods above the carriage bosses, under collars at the rod tops.
  - The stub shaft reaches ~74 mm from the cap's wet face down through the plate to the brush coupler.
  - The whole unit is serviceable from the top.
- **Electronics tube** sits on top of the plate (Z 48–123). The hull camera looks down through the Ø30 hole.
- **Height:** hull plane −54 → brush pod tops +174 (shorten the brush tubes if the motor allows). Foam fills around on top.
- **Collision check:** clean.

## D033 – Box joints: end plates with ears and a top lip, plus top clips. Module fastening
- **Status:** Accepted (2026-11-21). RV-01 v1.0, RV-06 v1.0, TM-05 v0.4
- **End plate RV-01** (one part, used front and rear, the front one turned 180°): 320 × 80 × 6 with
  - 4 **ears** (16 × 6 × 10) at Z 30–40 / −40…−30, lying flat on the module inner plates. They avoid the pod flange (needs Z > 29 at X −23) and the tensioner anchor.
  - A **top lip** (14 × 6 along the top edge) that the HDPE top plate bolts to: 4× M4 at X −32 / C+32, Y ±40, ±120.
  - 2 lightening windows (110 × 36).
- **Top clip RV-06** (×4): L-bracket 30 long. Its vertical leg is bolted to the inner plate at (C/2 ± 35, Z 27), in the gaps between the windows. Its horizontal leg sits under the top plate and is bolted through it at Y ±147.
- **Module inner plate TM-05 v0.4:** 6 countersunk M4 from the track side, heads flush (the belt passes within ~1 mm): ears at (−31 / C+31, Z ±35), clips at (C/2 ± 35, Z 27). All symmetric about the module middle → the turned module fits.
- **Module removal:** 6 nuts per module (4 ears + 2 clips), reached from underneath (the box is open toward the hull). Use M4 A4 wing nuts or knurled nuts for tool-free removal. Then slide the module out sideways (plus unplug its cable).
- **Collision check:** clean. All holes line up (checked positions in RV-00).

## D034 – One central thruster, 24 V, neutral buoyancy. Supersedes the thruster pair in D024/D026
- **Status:** Accepted (user, 2026-11-21), layout in RV-00 (the two-thruster version is kept as `cad/RV-00_rover-layout_2thrusters.sc.bak`)
- **Decision:**
  - **One ApisQueen U5** at the rover centre (C/2, 0), raised to Z +5…+101, so its inlet is ~59 mm off the hull and it clears the brushes even at their full 15 mm rise. It blows away from the hull through a Ø99 hole in the top plate.
  - Brushes moved to **Y ±87** (they clear the module plates by 9.5 mm).
  - The electronics tube moved **crosswise to the front** of the top plate (X = C+5), with the hull camera hole under it.
- **Power: stay at 24 V** (user). **Buoyancy: neutral** (user).
- **Correction to the earlier estimate (rover-concept force/power):** the old target of 80–100 N with ~120 W of thruster power was inconsistent. By U5 scaling (7 kgf at 800 W, thrust ∝ P^2/3), one U5 gives ~22 N at 150 W, ~36 N at 300 W, ~50 N at 500 W. Revised realistic need ≈ 50 N (2 brush springs ~15 N each + traction margin); the user expects the thrust to be fine. Verify in water.
- **Consequences:** at 24 V, thruster current can reach ~20 A. Size the tether power conductors generously (≥ 2.5 mm², preferably 4 mm², for ~20 m) and set the ESC/current limit to what the tether and supply can deliver. A single thruster's torque is unbalanced; the tracks' grip on the hull resists it.

## D035 – Printed ribbed top strip instead of the HDPE top plate. Supersedes the plate in D032
- **Status:** Accepted (user idea, 2026-11-21). RV-03 v1.0. The full-plate layout is kept as `cad/RV-00_rover-layout_fullplate.sc.bak`
- **Decision:** a printed strip across the middle, between the modules: 140 × 332 × 6 mm with **two 20 mm ribs** underneath, running inner plate to inner plate (X = C/2 ± 67). It rests on the inner plates' top edges (Z 40) and bolts down with the 4 existing top clips (RV-06). Fits the Prusa XL; print top face down.
- **Built in:** thruster hole Ø99 (centre), 2 brush-shaft holes Ø20 (Y ±87), **4 guide-rod sockets** (Ø18 × 12 below the strip, rod hole 8.0) — **replaces the separate rod foot BR-03**.
- **Structure:** a ladder frame (2 end plates of 80 mm + ribbed middle beam + module plates) instead of a closed box. Somewhat less torsionally stiff than a full skin; add a second strip if it flexes.
- **Electronics tube** moves onto the **front end plate's top lip** (X = C+32, Z 40–115), held by saddles on the lip's 4 bolt holes. It overhangs the front by ~25 mm, so the hull camera looks down just ahead of the rover. The rear end plate's lip holes are free (tether strain relief, foam).
- **Brush carriages:** nominal Z 60 (top_t 6), still 7 mm of drop onto the strip.
- **No HDPE sheet needed.** Collision check: clean.

## D036 – L-shaped end plates with a shelf; ready-made IP68 electronics box. Supersedes the acrylic tube (D028/D035)
- **Status:** Accepted (user idea, 2026-11-21). RV-01 v2.0
- **End plate RV-01 v2.0** (still one part, front and rear): adds a **shelf** 127 × 332 × 6 at Z 40–46, level with the top strip, resting on the module plates' top edges. 3 lightening windows. With the strip, the top is now almost closed again (4 mm gaps), so it's stiffer than the ladder frame of D035. Prints shelf-down on the XL with no overhangs. 329 cm³ solid each. The old lip bolt holes were removed (the shelf is integral).
- **Electronics:** a **ready-made IP68 polycarbonate box with a clear lid**, ~200 × 100 × 75 mm (candidates: RS PRO ZP200 200×100×75 IP68 transparent lid; Hammond 1554 series clear lid). It stands **on its side on the front shelf, lid facing forward**, X 280–355, Z 46–146.
  - Cameras behind the lid: one looking forward, one tilted ~45° down to see the hull just ahead of the rover (over the front end plate).
  - White LEDs behind the lid too, baffled to avoid glare.
- **Risk:** IP68 depth is manufacturer-specific and not stated for these. **Pressure-test the box at 2 m** (paper towel inside) before trusting it. Use IP68 cable glands, few penetrations, and a desiccant bag.
- **Rear shelf** (X −45…82) is free: tether strain relief, thruster ESC (if not inside the box), foam.
- **Collision check:** clean.

## D037 – Raised top strip; carriages hang below it; splice clips
- **Status:** Accepted (user, 2026-11-21). RV-03 v2.0, RV-06 v2.0, BR-02 v1.1
- **Strip RV-03 v2.0:** plate raised to Z 60–66. Legs at both ends (140 × 6 × 20) stand on the module plates' top edges. Ribs Z 40–60. Holes: brush tube Ø56 ×2, thruster Ø99. Rod bushings Ø18 × 12 on top (bore 8.4, sliding). 321 cm³.
- **Brush units:** the carriage is back down at Z 15 (cap wet face 15.5, 27 mm to the brush top). **Rods are fixed in the carriage** (BR-02 v1.1, bore 8.0, press/epoxy) and slide up through the strip bushings. Springs sit on the rods between the carriage bosses (Z 28) and the strip underside (Z 60): 32 mm nominal, 17 mm at full 15 mm rise. A collar on each rod top above the bushing is the bottom stop (7 mm drop). Rod ~84 mm.
- **Splice clip RV-06 v2.0:** 30 × 6 × 40 plate on the inner plate's inboard face, M4 at Z 27 (module plate, existing hole) and Z 50 (strip leg).
- **Collision check:** clean. Superseded STLs (RV-03 v1.0, RV-06 v1.0, BR-02 v1.0) moved to `cad/archive/`.

## D038 – Buoyancy budget v1: ~1.0–1.4 kg to float off, foam mainly on the rear shelf
- **Status:** Estimate (2026-11-21), details in `docs/buoyancy.md`
- **Result:** net ≈ +1.04 kg (50 % infill) to +1.36 kg (solid prints) in seawater. The electronics box gives ~0.64 kg of lift at the front; stainless is the biggest sinker (~0.8 kg).
- **Decision:** 1.1–1.4 L of closed-cell foam (XPS or PVC), mostly as a ~120 × 300 × 30 mm block on the **rear shelf** (balances the box at the front), plus strapped trim pieces. Weigh the parts and trim in a tub.

## D039 – Merge the brackets: fewer parts (user: keep the part count low)
- **Status:** Accepted (user, 2026-11-21)
- **Splice clips RV-06 (×4) removed → merged into the top strip RV-03 v3.0:** each end leg gets a lip (140 × 6 × 20, Z 20–40) down the inboard face of the module plate, bolted through the existing hole at (C/2 ± 35, Z 27). The upper leg holes are gone. 355 cm³.
- **Tensioner anchor TM-04B (×2) removed → merged into the inner plate TM-05 v0.5:** block 12 × 14 × 32 at X C+24…C+36 on the inboard face (prints standing up from the flat plate). Its 2 countersunk anchor holes are gone.
- **Bug fixed with it:** the pull screw's head used to sit on the anchor's outer face, only 3 mm from the end plate (added later), so it couldn't be fitted or turned. Now **reversed**: head on the slider's inner face (reachable from inside the box), through the slider (TM-04A v1.1, through-hole Ø5.5 at Z +10, nut slot removed), into a **captive M5 nut pocket** in the merged anchor (open at the top). Raised to Z +10 to clear the idler axle hole. End plates RV-01 v2.1 get **Ø7 holes at Y ±153, Z 10** so the screw tip can pass at high tension.
- **Result:** −6 printed parts and −12 screws per rover. Collision check clean. Superseded STLs are in `cad/archive/`.

## D040 – Mirrored track modules (left = mirror of right). Supersedes D022
- **Status:** Accepted (user, 2026-11-22)
- **Decision:** the left module is a true mirror, so **both drives and motor pods are at the rear**. The pods end 48 mm apart in the middle (Y ±24); no collision.
- **Left-hand parts:** `TM-05L_inner-frame-L.sc` and `TM-07L_outer-frame-L.sc` (mirrored bodies, labels re-engraved so they read correctly). Assembly `TM-ASM-L_track-module-L.sc`.
- **Still shared left/right:** pulleys, road wheels, slider, pod caps, end plates, top strip, all hardware. The cost is 2 extra printed part designs; a spare module is now side-specific.

## D041 – Belt tension adjusted from outside through the front end plate
- **Status:** Accepted (user: screws not reachable, 2026-11-22)
- **Decision:** the M5 tension screw now enters **from the front**:
  - The head sits in a counterbore (Ø9.5 × 6) in the anchor built into the inner plate (TM-05/05L v0.6).
  - The screw passes the gap into a **captive nut in the slider** (TM-04A v1.2, pocket 5.0 × 8.3 AF, deep enough for the corners).
  - The front end plate has **Ø10 Allen-key access holes at Y ±153, Z 10** (RV-01 v2.3), in line with both screws.
  - Turning the screw pulls the slider and idler forward and tensions the belt.
- **Screw:** M5×35 socket head A4.

## D042 – All hardware modelled in the assemblies
- **Status:** Done (user request, 2026-11-22). Standard parts from SolidCraft's library (ISO screws, nuts, 608 bearings), plus simple bodies for the tubes, seals, shafts, springs, collars and couplers. Generated by `cad/scripts/_hw_*.json`.
- **Per module (TM-ASM / TM-ASM-L):** 4 road-wheel M8×60 + nuts + 10×1 spacer tubes; idler M8×80 + nut + 2× 608 + spacer; drive shaft (with D-flat) + seal + 3× 608 (cap ×2, outer plate ×1); 6× M3×30 + nuts (pulley halves); 4× M4×16 countersunk + nuts (cap); M5×35 + nut (tension).
- **Rover (RV-00):** 12× M4×16 countersunk + nuts (end-plate ears 8, strip lips 4); per brush unit: 4× M4×16 + nuts, 2× 608, seal, shaft, hex coupler, 2 springs, 2 rod collars.
- **End plate v2.3:** the old top lip was removed. It clashed with the upper ear bolts and was redundant (the shelf replaced it).
- **Known small overlap:** library M4 countersunk heads are Ø8.96 vs Ø8.8 countersinks, so heads sit ~0.1 mm proud. Harmless.
- **Collision check:** clean apart from the intended fits (shaft in coupler, track model vs pulley teeth).

## D043 – Thruster mount: one printed clamp collar on the top strip
- **Status:** Done (2026-11-22). RV-08 v1.1, top strip RV-03 v3.2
- **Clamp RV-08:** a ring Ø97.5 bore (`thr_d` 97 + 0.5) × 20 tall, 6 mm wall, sitting on the strip (Z 66–86).
  - 4 diagonal pads bolt to the strip with **M4×16 + nuts** at r = 60 mm (45°). Diagonal, so they clear the brush-tube holes and rod bushings.
  - A **split with lugs and one M4×20 + nut** clamps the ring around the thruster housing.
- **Strip v3.2:** 4 × Ø4.5 holes at r = 60.
- **Fixes during fitting:** the bolt heads touched the ring at r = 58, so the bolts moved to r = 60. The clamp nut grazed the ring, so the screw moved +1.5 mm and the lugs lengthened to 14 mm.
- **To measure on arrival:** the U5 housing diameter and the clamping height. `thr_d` updates the bore.
- **Collision check (thruster area):** clean.

## D044 – Electronics architecture: Pi 5 + Pico, Ethernet tether, 24 V
- **Status:** Accepted (2026-11-22), details in `electronics.md`
- **Pi 5:** cameras (MediaMTX RTSP), network, I²C sensors, safety supervisor, telemetry.
- **Pico (RP2040):** motor PWM, encoders, ESC pulse, LED dimming, leak and fault inputs. Its own 300 ms command watchdog plus a hardware WDT, so the rover stops even if the Pi crashes.
- **Link:** UDP JSON over the Ethernet tether (control 5600 at 20 Hz, telemetry 5601 at 10 Hz). Pi↔Pico: USB serial line protocol.

## D045 – Motor drivers: 4× Pololu DRV8874 (PH/EN mode)
- 4.5–37 V, 2.1 A continuous / 6 A peak, current-sense output to the Pico ADC, small enough for the IP68 box. One per motor (2 drive, 2 brush). A shared nSLEEP line acts as the hardware kill for all four.

## D046 – Safety layers
- **Ground app:** disarms on gamepad loss / quit; arming only with the thrust trigger released.
- **Rover service:** 0.5 s link timeout → stop. Leak / driver fault → stop, latched until the operator disarms. Thrust ramp-up limit. Bus-current limiter (default 18 A) scales the thrust.
- **Pico:** 300 ms command watchdog → motors asleep + ESC neutral; hardware WDT 1 s.
- **Hardware:** fuses per branch, ground-station E-stop cuts tether power, RCD on mains.

## D047 – Ground station: IP65 hinged box + external IP65 PSU, laptop as the UI
- Rose Mini-Polyglas 300 × 250 × 170 (or similar): main switch, breaker, E-stop + relay, V/A meter, tether power + RJ45 bulkheads. Mean Well HEP-600-24 (fanless, IP65) outside the box. Laptop runs `ground_station.py` with a gamepad. A battery option is listed.

## D048 – Software
- Python 3 on the Pi and laptop, MicroPython on the Pico. Code in `software/`, 25 unit tests (protocol, firmware logic, supervisor, mapping) passing, plus a live loopback smoke test (the service stays in failsafe without a Pico).
- **Not yet verified on hardware:** pin-level behaviour, encoder direction, ESC direction, sensor drivers. See the bench checklist in `software/README.md`.

## D049 – Electronics box Hammond 1554U2GYCL + two-layer printed tray RV-09
- **Status:** Accepted (2026-11-22). RV-09A/B v1.0, RV-00 updated (`eb_d` 90.5, `eb_h` 120)
- **Box:** Hammond 1554U2GYCL, polycarbonate with clear PC lid, 200 × 120 × 90.5 (base 75.5 + lid 15), IP68 / NEMA 6P, M3 brass inserts for an inner panel, 4 internal Ø4 mounting holes outside the gasket. Bigger than the 200 × 100 × 75 placeholder, because one layer of boards did not fit (~19 000 mm² of parts for ~17 000 mm² of floor). It still fits the front shelf: X 264.5–355, Z 46–166. **Collision check clean.** Source: Hammond drawing 1554U (REV 28.02.2020).
- **Tray RV-09A (power layer):** replaces the steel panel and uses its 4 inserts. It holds the IO perfboard (Pico + 4× DRV8874 + BNO085), the power perfboard (buck, INA226, 2× LDD-700H, BME280), and the fuse block, ESC and shunt on an M3 hole rail. Two end walls carry the deck.
- **Deck RV-09B (vision layer):** 40 mm above the tray. It carries the Pi 5 (Ethernet end toward the cable slot) and the forward camera at the top. The hull camera sits on a 45° face looking down and forward; it sees the hull ~12 cm ahead of the nose. The 2 LEDs sit in tower shrouds that stop light leaking sideways into the cameras.
- **Clearances (as modelled):** Pi stack top 7 mm below the lid. Hull camera ~3.6 mm below the lid. Camera and LED faces 2–4 mm behind the lid.
- **Service:** lid off → 4 screws → the deck lifts out with the Pi and cameras attached → the power layer is open.
- **Placeholder sizes to check on arrival:** perfboard hole patterns (`io_hx/hy`, `pw_hx/hy`), the boss height under the panel (assumed 6 mm above the floor), ESC and fuse block size. All are parameters in `RV-09_electronics-tray.sc`.
- **LED heat:** a 3 W star in a printed pocket runs hot in air. Fit a small aluminium heatsink in the Ø22 pocket and keep lights ≤ 50 % out of the water.
- **Buoyancy:** the box displaces ~0.67 L more than the placeholder. The tray and deck add ~0.05 kg net in water. Net ≈ 0.5 kg less sinking than D038, so the foam drops to roughly 0.6–0.9 L (re-trim in the tub).

## D050 – Motor specs received (JGB37-520): torque is ample, pod tube too small for the shaft offset
- **Status:** Specs recorded (2026-11-22), details in `motor.md`. **Resolved:** **24 V motors** were bought (no duty cap needed); the pod fix is **B, the eccentric pod** (user), see D051.
- **Torque:** ratio 270 ("30 rpm") gives 28 rpm and 30 kg·cm at the rated load → 0.116 m/s and ~75 N per track. That's ~3× the need, so the torque concern in D009/D011 is closed. The pulley, D-flat and belt teeth are now the weak links.
- **Geometry:** 6× M3 on Ø31, shaft offset 7 mm (confirmed). Concentric in the Ø46.4 tube it needs a radius of 25.5 against 23.2 available → does not fit.
- **If 12 V motors were bought:** cap the PWM duty at 50 % on the 24 V bus.

## D051 – Eccentric motor pod; motor cage merged into the front cap. TM-14 v2.0
- **Status:** Accepted (user chose "off-centre", 2026-11-22). TM-14 v2.0, TM-05/TM-05L v0.7, BR-02 v1.2, RV-03 v3.3. TM-ASM, TM-ASM-L and RV-00 updated.
- **Pod:** the Ø50 × 1.8 tube (ID 46.4) and the O-ring body are offset **7 mm toward +X** (parameter `pod_off`), so the gearbox is centred in the tube. The shaft, spigot, bearings and seal stay on the drive axis.
- **Flange bolts:** two stay at r 30 / ±135°. The two on the offset side move to **r 33 / ±60°** (`bolt_r2`, `bolt_a2`), so the nuts clear the tube. The holes in TM-05/05L and BR-02 follow. The pattern is symmetric in Z, so the same cap fits both sides (the left cap is turned 180° about X).
- **Motor cage merged into the cap (−1 part per pod, no separate motor holder):**
  - A 32 mm cage plus a 4 mm disc behind the rear 608. The gearbox bolts to the disc with 3 of the 6 **M3** holes (Ø31 circle, at 30° + n·60° from the shaft side; `mh_ang`). The boss goes through a Ø14 hole.
  - Two side windows give access to the coupler screws and the motor screws.
  - **Coupler:** a beam or jaw coupler, **6 → 8 mm, Ø ≤ 18 × ≤ 23 mm**. The stub shaft sticks out 13 mm behind the cap, and each shaft engages ~10.75 mm.
- **Lengths:**
  - Drive shaft (TM-13) now 93.5 mm: 13 mm behind the cap up to the outer 608.
  - Drive pod tube 143.5 mm (`pod_l`) → the tube ends 10.5 mm from the rover centre line (21 mm between the left and right tubes). **The rear caps must stick out ≤ 8 mm, with the cable leaving radially.** *(Revised in D053: tube 135.5, cap rim 16 mm, 5 mm between the caps.)*
  - Brush pod tube 125 mm (`bpod_l`).
- **Top strip:** the brush tube holes move +7 mm in X (v3.3). The carriages use `pod_dir` = +1 (offset toward +X); set it to −1 to flip.
- **Collision check:** RV-00, TM-ASM and TM-ASM-L show only the known overlaps (the simplified track, countersunk heads 0.1 mm proud, the shaft inside the coupler).
- **Assumed, measure on arrival:** the encoder adds 15 mm to the motor (`enc_len`), the mounting-hole angle (`mh_ang`), and the coupler size.

## D052 – No plastic in the clamp paths; single-tool joints (captive heads/nuts, heat-set inserts)
- **Status:** Accepted (user request, 2026-11-22). TM-02 v2.1, TM-03 v1.1, TM-04A v1.3, TM-05/05L v0.8, BR-02 v1.3, RV-03 v3.4, RV-08 v1.2. TM-ASM, TM-ASM-L and RV-00 hardware updated (`cad/scripts/_hw_v2_*.json`).
- **Pulley halves (squish):** each M3 bolt now runs inside a **stainless sleeve Ø5 × 0.9 wall, 26.8 mm long** in a Ø5.2 hole. The halves clamp metal-to-metal; the plastic sees ≤ 0.2 mm squeeze. The sleeves also act as dowels between the halves. The **nuts sit in hex pockets** (5.7 AF × 3), so one 2.5 mm hex key does the job; the halves are still identical. The old Ø6.5 counterbores let the nuts spin and no wrench fitted inside them.
- **Drive pulley is no longer clamped axially.** It rides on the D-flat with ~1 mm side clearance between the plates. The shaft is located by its bearings instead:
  - **Inward:** an M8 washer + nyloc on the outer-plate 608 inner race. *(Superseded by D053: washer + shaft collar, no thread.)*
  - **Outward:** the coupler pushed against the rear cap 608 inner race.
  - So the M8 nut no longer crushes the pulley. TM-13: 104.1 mm.
- **Idler stack:** 2× 8×14×1 shim washers close the 1 mm gaps between the bearing races and the plates. A **10×1 stainless sleeve (11 mm)** goes through the slider. The M8 clamps plate–shim–race–spacer–race–shim–plate–sleeve–nut, metal all the way except the two plates. **The M8 nut is captive** in a hex pocket in the slider (13.2 AF × 2.8).
  - The left module uses the same slider turned 180° about Z. Its M5 tension nut then sits at the back, so the left tension screw is **M5×40** (right: M5×35).
- **Road wheels:** the M8 bolt heads sit in hex pockets in the inner plate (13.2 AF × 3, inboard face). One 13 mm wrench on the outer nut removes a wheel or the outer plate.
- **Heat-set inserts (M4, short: Ø5.6 × 4 mm) instead of countersunk screws + nuts**, at:
  - **Inner plate TM-05/05L:** pod cap (4), end-plate ears (4), strip lips (2).
  - **Brush carriage BR-02:** 4.
  - **Top strip RV-03:** 4 for the thruster clamp.
  - All screws are then **M4×10 socket head from the reachable side**. Pods and modules come off from inside the rover with one 3 mm hex key, with no nuts to lose and no access needed inside the track loop.
  - The old countersinks stay as harmless cones.
- **Thruster clamp screw:** M4 nut captive in a hex pocket in one lug.
- **Tools after this change:** 2.5 mm key (pulleys), 3 mm key (all M4), 4 mm key (M5 tension), 13 mm wrench (M8 axles, drive nut).
- **Inserts in seawater:** brass works but slowly dezincifies. Use stainless heat-set inserts if you can get them, or check the brass ones each season.
- **Collision check:** TM-ASM, TM-ASM-L and RV-00 are clean apart from the simplified track (and 0.006 mm³ of rounding).

## D053 – Complete track module for the first print: rear cap, shaft collar, bench outrigger, fit coupon
- **Status:** Accepted (user, 2026-11-22). TM-10 v1.0 (new), TM-14 v2.1, TM-13 103.6 mm, TS-01 v1.0, TS-02 v1.0, TS-ASM (new). TM-ASM, TM-ASM-L and RV-00 updated. Collision checks clean (only the 0.006 mm³ insert rounding and the known overlaps).
- **Why:** the user prints one right module first to run the motor. That module should be complete and buildable.
- **Rear cap TM-10 v1.0** (`cad/TM-10_pod-rear-cap.sc`, module coordinates, same part left/right):
  - Ring spigot (14 mm, one 40×3 O-ring, same groove as TM-14) with an open bore Ø37.2. The motor can (Ø33) and encoder can reach into it.
  - Outer rim Ø50 × 16 with a 3 mm end wall and the engraved label.
  - **Radial M12×1.5 gland boss** pointing +X (toward the rover front), modelled thread. The cable leaves sideways, so nothing points at the other pod.
  - 2 Ø2.5 pilot holes for M3 self-tappers through the tube, 3.5 mm from the tube end, on the wet side of the O-ring. TM-14 v2.1 gets the same 2 holes 3.5 mm from the flange.
  - Rated at 100 % infill.
- **Pod tube 143.5 → 135.5 mm** (`pod_l`). The rim sticks out 16 mm instead of ≤ 8 (D051). Each pod is 8 mm shorter, so the two rear caps still clear each other by **5 mm** at the rover centre line, and the glands by 3.6 mm.
  - 9.8 mm is left between the motor's back (assumed `enc_len` 15) and the tube end, plus 22.8 mm of cavity inside the cap for the encoder plug and wires.
- **Drive shaft retention:** the M8 thread + nyloc (D052) becomes a **stainless shaft collar Ø16 × 8** on a washer outside the outer-plate 608. No die needed. TM-13 is 103.6 mm, and the D-flat runs over the outer 56 mm so the collar screw bites on the flat.
  - A second collar behind the rear 608 (the user's first choice) does not fit: the motor shaft tip sits only 1.5 mm behind the stub. Adding it would move the motor back ~8 mm and close the gap between the pods.
  - Outward, the shaft is held by the coupler against the rear 608 inner race. Use a **clamp-hub coupler**: set screws slip on stainless. Revisit once the real motor and coupler are measured.
- **Bench outrigger TS-01 v1.0** (test fixture, not part of the rover):
  - A split clamp ring on the pod tube near the rear cap: M4×20 + captive nut.
  - A spare 608 as a **castor** on an M8×25, with its bottom level with the track cleats.
  - The module stands on track + castor and can drive along the floor for land-test 2.5–2.7.
  - Bench assembly: `cad/TS-ASM_bench-module.sc`.
- **Fit coupon TS-02 v1.0:** 120 × 44 × 8 plate with every critical fit at its exact modelled size: 608 pockets 22.15/22.10, D-bore, Ø8.4, Ø10.2, Ø10.4, Ø5.2 + M3 hex, M4 insert, M8 hex. Print it first; any misfit changes one parameter.
- **Not changed (user):** single shaft seal for now. A bucket/pressure test of one pod comes before the wet build.
- **Still open:**
  - The brush pods (`bpod_l` 125) also need a rear cap. Check their clearance under the top strip before reusing TM-10.
  - Measure the real `enc_len`, `mh_ang`, coupler, and tube ID.
- **Build sheet:** `docs/build-TM.md`.


## D054 – Printed spine ties the plates together; road-wheel pins instead of M8 bolts; square inner-plate top; two tension screws
- **Status:** Accepted (user, 2026-12-02). TM-07/07L v0.2, TM-05/05L v0.9, TM-04A v1.4, RV-01 v2.4. TM-ASM, TM-ASM-L, RV-00 and TS-ASM updated. Collision checks clean (only the known overlaps: simplified track on the pulley teeth, shaft in the reference coupler, 0.006 mm³ of insert rounding).
- **Why (user):** the plates are printed, so a raised feature can hold them together instead of relying only on the axles. Fewer bolts, if possible. Separately: the inboard plate should be square at the top to fit the rest of the rover, and the slider should have a screw above and one below the axle so it stays square.
- **Spine on the outer plate TM-07 (v0.2):**
  - It sits inside the track loop, in the free space between the pulleys, the wheel tops and the tooth tips of the top run.
  - **Top rail and bottom rail:** 3 mm thick, 35 mm tall (the plate gap), X 50…258. The top rail sits at Z +27…30 (5 mm under the tooth tips), the bottom rail at Z −7…−4 (4 mm above the wheels).
  - **3 screw posts:** Ø12 with a 3 mm web between the rails, at (53, +11), (156, −4) and (256, +11). They clear the drive flange by ≥ 5 mm and the idler flange by ≥ 2.9 mm at full slack.
  - Every spine solid is extruded from the outboard face, so it fills any plate window it crosses. **The plate prints outboard face down with no supports.**
  - The 2 mm boss for the 608 is gone so the outboard face is flat. The 608 sits in a 5 mm pocket (1 mm lip on the track side) and stands 2 mm proud. It sits in the same place as before, so the washer and collar don't change.
  - The plates now act as a box beam. That fixes the flatwise bending from D021 by shape, not only through the axles.
  - The outer plate is ~55 cm³ heavier (≈ 70 g PETG).
- **Fastening:**
  - **3× M4×10** go through Ø8 counterbores (37 mm deep, 4 mm floor) into **heat-set inserts in the inner plate's track face**. All are reached from outboard with a 3 mm key.
  - The 4 M8×60 bolts, 4 nuts and 4 spacer tubes are gone.
  - The idler M8×80 stays; it also locks the slider.
  - **Track change:** 3× M4 + idler bolt + shaft collar.
- **Road-wheel pins:**
  - Each wheel runs on a **10×1 316 tube, 42.5 mm long**, in Ø10.2 × 4 blind pockets in both plates (fit E1 on TS-02).
  - The pins are also the 4 dowels that locate the outer plate. Before, the plate could shift ±0.2 mm in the Ø8.4 bolt holes.
  - The hex head pockets in the inner plate are gone, and the outboard face no longer has road-wheel holes.
- **Net hardware per module:** −4 M8×60, −4 M8 nuts, −8 washers; +3 M4×10, +3 inserts, +1 M5 screw + nut. Underwater that is ≈ 100 g more net lift per module (steel out, PETG in).
- **Inner plate TM-05/05L (v0.9):**
  - **Top corners square** (bottom corners keep r15).
  - Pin pockets.
  - 3 spine inserts (Ø5.6 × 4, from the track face) with Ø4.5 holes through for the screw tip.
  - A **second pull-screw hole + head counterbore at Z −10** in the anchor.
- **Slider TM-04A (v1.4):** second M5 through-hole and captive-nut slot at Z −10, open at the bottom. Two M5 screws (above and below the axle) pull it evenly, so it can't twist in the slot.
  - Right: 2× M5×35. Left: 2× M5×40 (slider turned 180°, nuts at the back).
- **End plate RV-01 (v2.4):** second Ø10 key-access hole at Y ±153, Z −10.
- **Fit to check on the first print:**
  - The spine height is printed (35.0), and so is the idler stack's metal (shim + 608 + 19 mm spacer + 608 + shim = 35.0). A few tenths of mismatch only flexes the outer plate near the idler.
  - If the plates rock or the idler clamp feels spongy, set `sp_h` ±0.2.

## D055 – Module located in the end plates by a printed key; shelf seats on the square top edge
- **Status:** Accepted (user, 2026-12-02). RV-01 v2.4 and TM-05/05L v0.9 (same versions as D054, nothing printed yet). RV-00, TM-ASM, TM-ASM-L and TS-ASM refreshed. Clearance check: no overlaps around the end plates.
- **Why:** the module was positioned only by the 4 ear screws and 2 lip screws in Ø4.5 clearance holes, so it could slide ±0.25 mm along the rover in each end plate. Printed geometry can take that job, as the spine does inside the module (D054).
- **How the module now sits in each end plate:**
  - **Z:** the end-plate shelf rests on the inner plate's top edge (Z 40). The top corners are square since D054, so the shelf bears over its full length, X −45…82 (rear) and 230…357 (front). The r15 corners used to leave the first 15 mm unsupported.
  - **Y:** the end plate's side edge and ears bear on the inboard face.
  - **X (new):** a **key 6 × 5.2 × 4 mm** under the shelf at each side drops into a **6.3 × 4.2 mm notch in the inner plate's top edge**, through the plate's thickness.
- **Clearances:** the key has 0.15 mm side play in the notch. Its bottom stops 0.2 mm short of the notch floor, so the shelf, not the key, carries the plate.
- **Positions:**
  - End plate: `key_x` = 0, so each module gets notches at X 0 (rear plate) and X 312 = C (front plate, the same part turned 180°).
  - Both notch positions are clear of inserts, holes and labels; the plate volumes match the hand calculation exactly.
- **Printing:** both features print without supports. The keys grow up from the shelf (the end plate prints shelf down). The notches are a profile cut in the flat-printed plate.
- **Assembly:** lower each end plate onto the modules so the keys drop into the notches, then fit the ear and lip screws. The screws now only clamp; they don't position.
- **If the fit is off:** change `notch_w` in TM-05/05L (6.3 now). Make it tighter if the module rattles, or wider if the key needs force.

## D056 – Module comes off as one unit: 2 screws from above; the top strip screws to the shelves
- **Status:** Accepted (user, 2026-12-02). TM-05/05L v1.0, RV-01 v2.5, RV-03 v3.5 (nothing printed yet). TM-ASM, TM-ASM-L, TS-ASM and RV-00 refreshed. Supersedes the ear and lip screws in D039/D052/D055. Closes TM-08.
- **Why:** removing a module needed 6 M4 screws, all driven from inside the rover. The rear ear screws sat in a 21 mm gap beside the motor pods, and the brush pod left only ~50 mm of driver room to the lip screws. The top strip also hung on the modules' lip screws, so taking a module off loosened the strip.
- **Module → end plates (2 screws per module):**
  - **Lock boss** on the inner plate's inboard face at each end, where the top ear was: 15.7 × 6 × 10 mm, X −38.7…−23 and 335…350.7 (0.3 mm short of the end plate), Z 30…40. A vertical M4 insert sits in its top face at X −31 / 343, centred on the plate's inboard face, with 3.2 mm walls.
  - **M4×12 from above** through a Ø4.5 hole in the end-plate shelf. Driver access is straight down and nothing above the shelf is in the way (checked with rays in RV-00).
  - The keys (D055) still locate X, and the shelf locates Z. The top ears and their screws are gone.
  - **Bottom ears keep their M4×10 screw** (horizontal, into an insert in the inner plate's inboard face at Z −35; user, 2026-12-02). With only the top screws, an outward push at the bottom of the track (skid-steer turning) tipped the module about the plate's top outer edge, and the lock screws sat 6 mm from that edge (≈ 15× leverage, ~400 N per insert at 50 N side load). The bottom screw sits 75 mm below the lock screw, so the pair resists that tipping with a long lever again.
  - Bottom-screw access: from underneath the rover. The space below each screw is open up to the shelf, so a 3 mm L-key or ball-end key goes in from below. The line along the screw axis is clear for 300 mm towards the rover centre.
- **Top strip → shelves (4 screws, independent of the modules):**
  - 4 tabs (26 × 16 × 6) run out from the strip's end ribs onto the shelves at X 74 / 238, Y ±120. Each takes an M4×10 into an insert in the shelf.
  - The lips stay as screwless guides on the plate's inboard face. Their 4 screw holes are gone, and so are the 2 lip inserts per inner plate.
  - The legs now stop 0.3 mm above the module's top edge (`leg_gap`), so the strip is held by the tabs alone, and the module slides out under it without rubbing.
- **Checks (RV-00):**
  - Interference: no overlaps apart from the known 0.01 mm³ insert rounding.
  - The right module moved +200 mm outward: clear of everything.
  - The right module was found sitting 3 mm inboard in RV-00, left over from the slide test. It is now back at Y 183.5.
- **Hardware per rover:**
  - −8 M4×10 and −8 inserts (top ears and lips).
  - +4 M4×12 and +4 inserts (lock).
  - +8 M4×10 and +4 inserts (strip tabs).
- **Remove a module:** unplug the motor cable, take out 2 screws from above and 2 from below (bottom ears), slide it out sideways.
- **Open:**
  - The motor cable still runs through a gland into the box. A panel connector on TM-10 is needed to make removal tool-free on the electrical side (TM-12, R2).
  - The rear-shelf foam block (`buoyancy.md`) must notch around the 2 strip tabs (X 66…82, Y ±112…128) and the lock screw heads.

## D057 – Print-support gussets, slide-in lead-ins and insert-mouth chamfers
- **Status:** Accepted (user, 2026-12-02). RV-01 v2.5, RV-03 v3.5, TM-05/05L v1.0 (same versions as D056, still unprinted); BR-02 v1.4 and RV-09A v1.1 (insert mouths only). TM-ASM, TM-ASM-L, TS-ASM and RV-00 refreshed. Interference check: no overlaps beyond the known 0.01 mm³ insert rounding.
- **End-plate bottom ears (RV-01): 45° gusset, 12 × 12 mm** from the wall to the ear's top face (`gus`).
  - The end plate prints shelf-down, which puts the bottom ears at the top of the print as 16 mm overhangs with nothing under them. D036's "no overhangs" missed this.
  - With the gusset the ear is self-supporting; only its last 4 mm overhangs. The gusset also stiffens the ear root, which now carries the module's anti-tip load (D056).
  - Clearances: about 3 mm to the motor-pod flange (r37) at the rear, and about 2 mm to the tensioner anchor at the front. The tension-screw key path and slide-out are not affected.
- **Strip tabs (RV-03): two 45° cheeks per tab, 2 mm thick, 14 mm high** (`chk_t`, `chk_h`), at the tab's side edges.
  - The strip prints top face down (now written in `parts.md`), so each tab was a 20 mm overhang.
  - The cheeks rise from the strip plate. The tab prints as a 12 mm bridge between them; only the last 6 mm overhangs.
  - The screw head and the straight-down key access stay clear (3 mm each side).
- **Slide-in lead-ins:**
  - 1 mm chamfer on the vertical edges of the key notches in TM-05/05L, on the inboard face (the side that meets the key first).
  - 0.5 mm on the leading vertical edges of the keys in RV-01.
  - 0.8 mm on the shelf's outer bottom edge, so the plate's top edge and the lock boss start under the shelf without catching.
- **Insert mouths: 0.5 mm × 45° on every heat-set insert hole.**
  - Parts: TM-05/05L (11 each), RV-01 (2), RV-03 (4), BR-02 (4), RV-09A (4 × M3).
  - The chamfer helps the insert start straight and gives the displaced plastic somewhere to go, so the face stays flat.

## D058 – Motor plate: the gearmotor bolts to a separate plate, not to the cage. TM-14 v3.0, TM-16 v1.0
- **Status:** Accepted (user, 2026-12-28). TM-14 v3.0, TM-16 v1.0 (new). TM-ASM, TM-ASM-L, RV-00 and the site's 3D model still show the v2.1 cap with its disc; refresh them on the next assembly pass.
- **Why:** in v2.1 the 3 M3 screws go into the gearbox from inside the cage. The rear 608 body sits 32 mm in front of them, so no straight screwdriver reaches them, and the side windows only give an angled view. The motor could not be fitted.
- **Change:**
  - **TM-14:** the 4 mm disc is gone. The cage is 36 mm long (`cage_len`) and open at the back (Y −91, the old disc face). Inside it: a 1.5 × 1.5 mm stop lip at the plate's front face (`lip_w`, `lip_t`), and 3 countersunk M3 holes through the wall at Y −87, at 0°/120°/240° about the gearbox centre. The coupler windows are 25 mm long (Y −81…−56) so they stop before the lip.
  - **TM-16 motor plate:** Ø39.2 × 8 (`mp_d`, `mp_t`; 0.2 mm radial clearance in the Ø39.6 bore), back face at Y −91, so the motor sits exactly where it did. It has a Ø14 boss hole on the drive axis and 6× Ø3.4 holes on Ø31 around the gearbox centre, counterbored Ø6.5 × 4, so M3×8 gets 4 mm of thread. 3 radial Ø4 × 6 insert holes in the rim, 0.5 mm mouth chamfers (D057).
- **Assembly:** the motor bolts to the plate on the bench with full access. Motor + plate + coupler slide into the cage from the back, and 3 flush countersunk screws hold them. The motor can come out without unbolting the cap from the frame plate.
- **Printing:** TM-14 stands on the open cage end (use a brim) with supports under the flange only. TM-16 prints flat with no supports.
- **Hardware per pod:** −3 M3×6. Added: 3 M3×8 socket, 3 M3×8 countersunk and 3 M3 inserts.
- **Checked:** the counterbores at ±150° nick the boss hole by 0.2 mm (harmless). The insert holes clear the counterbores by ≥ 2.5 mm. The countersunk heads sit ≈ 0.1 mm under the cage surface, inside the 0.4 mm tube clearance.

## D059 – TM-14 without the spigot, so it prints flange-down with no supports. TM-14 v3.1
- **Status:** Accepted (user, 2026-12-28). TM-14 v3.1. Same assembly caveat as D058 (TM-ASM, TM-ASM-L, RV-00 and the 3D model still show the old cap).
- **Why:** with the Ø29.8 × 5.5 spigot on the flange face, every orientation needs supports: under the flange ring, or under the flange's 21 mm overhang in the cage-down orientation.
- **Change:**
  - The spigot is gone. The flange face is flat, and it is the bed face: the body and cage grow straight up. The only overhangs are the 1.5 mm plate lip, the 4 mm bearing shoulder, the O-ring groove walls and the window tops, all short bridges.
  - The seal + front 608 pocket (Ø22.10 × 14) now starts at the flange face (`wet_y` = `plate_in_y`), 5.5 mm deeper than before: Y −23.5…−37.5. The shoulder between the bearings is 10.5 mm instead of 16. The rear 608, the stub shaft, the coupler and the motor do not move, so TM-13 and the pod lengths stay as they are.
  - Bearing span in the cap: 17.5 mm between bearing centres (was 23). The outer-plate 608 carries the pulley-side load, so this is fine.
- **Centring:** the spigot centred the cap in TM-05's Ø30.3 hole. Now the drive shaft does it. The 4 M4s stay finger-tight until the shaft runs through the outer-plate 608 and both cap bearings and spins freely, then they are tightened (build-TM.md steps 4 and 10). The Ø4.5 flange holes allow ±0.25 mm. TM-05/05L are unchanged; the Ø30.3 hole is now just a clearance in front of the seal.
- **Volume:** 66.5 cm³ (v3.0: 69.5).

## D060 – Build guide checked against the model; clashes it found
- **Status:** Guide published (2026-12-29). Design points below **accepted (user, 2026-12-29)** and in the CAD: RV-00 (`bpod_l` 135.5, stub shafts 65.5) and RV-01 v2.6.
- **Guide:** `site/build.html` + `site/build-steps.json`. `tools/check-build.mjs` moves every part along its insertion path and checks key access to every screw. Run it before each push (see `CLAUDE.md`).
- **Found:**
  - **Brush pod tube 135.5 mm instead of 125 (`bpod_l`).** TM-10 has two ribs inside for the tube screws, only 26 mm apart. With a 125 mm tube the Ø33 motor can runs into them and the cap can't close. At 135.5 there is ~4 mm left, as in the drive pods, and all 4 tubes are the same. Answers the open brush-cap point in D053. The brush motor length is taken from the drive motor; measure it.
  - **Brush stub shaft 65.5 mm instead of 70.** Behind the cap it now sticks out 13 mm like TM-13. At 70 mm it would hit the motor shaft tip.
  - **RV-01 shelf keys are too deep at the rear.** The TM-14 flange (r 37) passes between the key (36.1 mm from the drive axis) and the bottom ear (37.8 mm) when the module slides in, so it hits the key by ~1 mm. D056's slide check only looked at the module 200 mm out. Fixed in RV-01 v2.6: keys 2.5 mm deep instead of 4 (`key_h`). The flange now passes with 0.6 mm to spare, and the check has no known clashes left.
  - **Brush motor before carriage.** With the cap on BR-02, a guide rod stands 16 mm in front of one of the 3 countersunk motor-plate screws. The motor goes into the cage first.
- **Model corrected** (`tools/fix-model.mjs`): seal and front 608 at the v3.1 depth (D059), brush pod internals, O-rings, tube screws, motor shafts, wrong labels on brush bearings and carriage screws.
- **Still missing in the design:** the electronics box mount (RV-07), and the small screws and glands of the box in the model.

## D061 – No countersunk screws. The motor plate is held by M3×5 socket heads. TM-14 v3.2
- **Status:** Accepted (user, 2026-12-29: can't get countersunk screws, use socket head only). TM-14 v3.2. TM-16 is unchanged.
- **Rule:** no countersunk screws anywhere in the rover. The 3 per pod in TM-14 were the last ones.
- **Change:** the 3 countersunk holes in the cage wall are now plain Ø5.7 (`ps_d`). An M3 socket head (Ø5.5 × 3) goes right through the 3 mm wall and seats on the rim of TM-16, on its insert. The screw doesn't clamp the cage. Its head sits in the hole like a pin, and 3 pins hold the plate against turning and sliding out.
- **Fit:** plate rim r 19.6 + head 3.0 = r 22.6. The cage is r 22.8 and the tube r 23.2, so the heads end 0.2 mm below the cage and 0.6 mm clear of the tube. Head to hole: 0.1 mm per side, about 0.3° of play at the motor.
- **Load (estimate):** 3.5 N·m stall torque gives about 55 N per head, under 4 MPa on the plastic.
- **Length:** M3×5. The insert hole is 6 mm deep, so an M3×6 can bottom out before its head seats.
- **Already printed v3.1:** drill the 3 countersunk holes through to Ø5.5. No reprint needed.
- **Key:** 2.5 mm, the same as the gearbox screws.

## D062 – Idler spacer cut from the 10×1 tube instead of 8×12×19
- **Status:** Accepted (user, 2026-12-29: 8×12 tube is hard to find).
- **Change:** the spacer between the two idler bearings is 10×1 tube (OD 10, ID 8), still **19.0 mm** long. It is the same stock as the road-wheel pins and the slider sleeve, so one tube size covers all three: 200 mm per module.
- **Why it works:** it bears on the inner races only. The slider sleeve in the same M8 stack is already 10×1. The pulley bore around it is Ø14, so nothing printed changes.
- **Watch:** the wall is thinner (28 mm² instead of 63), so don't overtighten the M8.
- **Kept:** the Ø5 clamp sleeves in the pulleys (D052). The user found tube.
- **CAD:** TM-ASM, TM-ASM-L, and RV-00 through its links. `TM-ASM_exploded` and the exploded drawing still show Ø12.
