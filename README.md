# Hull Rover

An underwater rover that drives along the underside of boat hulls to inspect and clean them.

## Concept
- **Drive:** two rubber tracks, one per side, driving directly on the hull.
- **Adhesion:** a water jet (thruster) pushes the rover against the hull so the tracks get traction.
- **Buoyancy:** close to neutral in water. Flotation material makes up the difference.
- **Maintenance:** each track side is a self-contained module that comes off the chassis quickly.

## Build it
Step-by-step instructions: https://axenu.github.io/hull-rover/build.html

## Folder layout
| Path | Contents |
|---|---|
| `docs/requirements.md` | What the rover must do, and the numbers it must meet |
| `docs/decisions.md` | Design decision log (what we chose, why, and what we rejected) |
| `docs/parts.md` | Parts list: designed parts, bought parts, status |
| `docs/track.md` | Measurements of the existing rubber track, the basis for the fit |
| `docs/rover-concept.md` | Whole-rover layout, force and power budget, open questions |
| `docs/motor.md` | JGB37-520 specs, torque/speed per ratio, pod fit problem |
| `docs/land-test.md` | Land-test checklist with pass/fail values (drivetrain + control chain) |
| `docs/electronics.md` | Electronics, power, tether, ground station, pin map |
| `software/` | Firmware (Pico), rover service (Pi 5), ground app, tests |
| `docs/buoyancy.md` | Weight vs. volume budget and foam plan |
| `docs/procurement.md` | Shopping list for bought parts, with the reasoning |
| `site/` | The published site: build guide, 3D model, shopping list |
| `tools/` | Checks the build guide against the 3D model (see `CLAUDE.md`) |
| `cad/` | SolidCraft designs (`<ID>_<name>.sc`) and exports (`<ID>_<name>_<variant>_<rev>.stl`), see D006 |
| `reference/` | Photos, datasheets, sketches of bought parts |

## Current phase
**Phase 1: track module** — designed (`cad/TM-ASM_track-module.sc`), waiting on the pitch test and parts.
**Phase 2: rover concept** — layout v0 (`cad/RV-00_rover-layout.sc`, `docs/rover-concept.md`).
