# Updating the belt pitch

**Done 2026-11-21: pitch = 8.0 mm everywhere.** (It was unconfirmed: 8.2 measured flat vs ~8.0 from the photo.) Kept as the checklist for any future change of a belt value. Every pitch-dependent part reads it from a `pitch` parameter. Once the test pulleys settle it, set `pitch` in **each** file below, check the rebuild, save, and re-export.

| File | What follows the pitch |
|---|---|
| `cad/TM-00_module-layout.sc` | Pulley size, axle spacing `C`, track envelope |
| `cad/TM-02_drive-pulley.sc` | Tooth spacing, OD, flange, label `P8.x` |
| `cad/TM-03_idler-pulley.sc` | Same as the drive pulley |
| `cad/TM-07_outer-frame.sc` | Same as TM-05 |
| `cad/TM-05_side-frame.sc` | Plate length, idler slot and road-wheel positions (via `C`, `Ro`) |
| `cad/TM-ASM_track-module.sc` | Reference track, idler and road-wheel placements (now follow the pitch) |
| `cad/RV-00_rover-layout.sc` | `C`, hull plane, left-module position, end plates, rails (now follow the pitch) |
| `cad/TM-04_tensioner.sc` | Block positions only (`C`). **The printed blocks don't change**, so no re-export needed |

Not pitch-dependent: TM-06 road wheel, TM-14 pod front cap.

Other belt values that may need the same treatment after the fit test: `clr` (groove clearance), `pld` (pitch-line offset), `tooth_w`, `tooth_h`.

**Gotcha:** the SolidCraft app can hold a stale in-memory copy of a file it opened earlier. Opening the same path may return that copy instead of the disk version. Work on a copy under a temporary name, `file.save_as` over the original, then check the file on disk.
