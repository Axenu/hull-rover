# JGB37-520 gearmotor: specs and what they mean for the rover (2026-11-22)

Source: the seller's sheet, `reference/JGB37-520_spec-table.png` and `reference/JGB37-520_drawing.png`.
D050 records the decisions.

## Dimensions (drawing)

| Item | Value |
|---|---|
| Gearbox | Ø37, length **L** = 19 – 29 mm depending on the ratio (table) |
| Motor can | Ø33 × 22.7 (+ 3.5 terminals), **without encoder**: the encoder version is longer, measure it |
| Output shaft | Ø6 D-shaft, 15.5 long, flat over 12 mm. Boss 6 mm long in front of the gearbox |
| **Shaft offset** | **7 mm** from the gearbox centre (confirms the ~7 mm in D014) |
| Mounting | **6× M3 on a Ø31 circle**, evenly spaced, on the gearbox face |
| Total length | 3.5 + 22.7 + L + 6 = 58.7 (L 26.5) without encoder, + 15.5 shaft |

## Performance (sheet, 12 V rows; there are no 24 V rows)

Drive pulley pitch radius 39.47 mm (31T × 8 mm), so **1 kg·cm = 2.48 N per track**.

| Ratio | No-load rpm | Rated load | rpm at load | Stall (gearbox-limited) | Track speed at load | Force at rated / stall | Encoder cpr (11 × ratio, x1) |
|---|---|---|---|---|---|---|---|
| 168 | 60 | 19 kg·cm, 1 A | 46 | 31 kg·cm, 2.3 A | 0.19 m/s | 47 / 77 N | 1848 |
| **270** | **37** | **30 kg·cm, 1 A** | **28** | **35 kg·cm, 2.3 A** | **0.116 m/s** | **75 / 87 N** | **2970** |

- **Drive: ratio 270 is the "30 rpm" motor.** It gives about 3× the 20–25 N per track we need (D011). The tracks will slip before the motor stalls, so the torque concern from D009/D011 is gone.
  - The limits are now traction, the belt teeth skipping, and the printed pulley and D-flat. Watch for those in land test 2.5/2.6.
- **Ratio 168** would be ~60 % faster (0.19 m/s) with ~2× the force needed. That's an option if 0.12 m/s feels slow.
- **Brushes (~200 rpm):**
  - Ratio 30: 250 rpm at 3.5 kg·cm (0.34 N·m).
  - Ratio 56: 140 rpm at 6.5 kg·cm (0.64 N·m), better if the brushes bog down on fouling.
- **Current:** 12 V stall is 2.3 A, at the DRV8874's 2.1 A continuous rating (6 A peak). That's fine because stalls are short and the drivers limit current. Never stall for long.

## Supply voltage: **24 V versions bought** (2026-11-22)

The table only lists 6 V and 12 V, while the system is 24 V (D025/D034).
- **24 V version:** the usual pattern is the same rpm and torque at about half the current (stall ~1.2 A). Nothing changes.
- **12 V version on 24 V:** it would run ~2× faster and draw ~2× the current (stall ~4.6 A), and it overheats. **Cap the PWM duty at 50 %** in the firmware (that's an average of 12 V). The DRV8874 still sees 24 V peaks, which it is rated for.

## Pod problem: the 7 mm offset doesn't fit the Ø46.4 tube centred on the shaft → **solved with option B (D051)**

- With the output shaft on the pod axis, the Ø37 gearbox reaches 7 + 18.5 = **25.5 mm** from the axis. The tube's inner radius is 23.2. **It doesn't fit.** The largest offset that fits is 4.7 mm.
- **Option A, bigger tube:** inner diameter ≥ 52 mm, e.g. Ø63 PVC (ID ~57) or Ø60×3 acrylic (ID 54).
  - Simple and concentric. The pod grows ~13 mm in diameter: more buoyancy, which we want (D038).
  - TM-14 changes: `pipe_id`, the flange, and the bolt circle to clear a bigger tube. TM-05 changes: the cap bolt holes.
- **Option B, eccentric pod:** keep the Ø46.4 tube but offset it 7 mm from the shaft.
  - The cap's tube spigot moves off-centre.
  - The 4 flange bolts clash with the tube OD unless the flange grows to r ≈ 40 with bolts at r ≈ 35, which also changes the TM-05 holes.
  - The pod also moves 7 mm sideways near the track. That needs a collision check.
- ~~Recommendation: A.~~ **Chosen: B (user).** It's done in TM-14 v2.0: the flange stays at r 37, the two bolts on the offset side moved to r 33 / ±60°, and the motor cage is merged into the cap. See D051.

## Still to measure on the real motor

- Encoder version: total length, encoder cap Ø, cable exit.
- Real gear ratio (label or `motor_test monitor` 10-turn count): expect cpr 2970 for ratio 270.
- Voltage on the label.
