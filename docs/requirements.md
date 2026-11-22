# Requirements

Status: draft. Values marked **TBD** are still open.

## Operating environment
- Seawater and freshwater, under boat hulls. **Max depth 2 m** (user, 2026-11-21).
- **Tethered** (power + data from the surface).
- The surface is a curved, possibly fouled hull (gelcoat, antifouling paint, aluminium, steel).
- The rover drives inverted or on a slope. Gravity is mostly cancelled by buoyancy, and the jet supplies the normal force.

## Drive system
- R1: two rubber tracks (one existing track design, used left and right).
- R2: each track side is a removable module. Target: off in < 2 min with no special tools and no opening of sealed electronics.
- R3: the track can be tensioned and replaced without taking the module apart.
- R4: every material resists corrosion in seawater (no plain steel; use 316 stainless, brass, or plastics).
- R5: the module is close to neutrally buoyant, or its weight in water is known so the flotation can be sized.

## Adhesion
- R6: one central thruster pushes the rover against the hull. **Revised target ≈ 50 N** (D034). Verify in water.
- R10: 24 V system and tether. Neutral buoyancy (D034).

## Cleaning
- R9: two counter-rotating disc brushes, axes perpendicular to the hull, in the middle between the tracks. Off-the-shelf brushes (D023).

## Maintenance
- R7: wear parts (track, idler bearings, sprocket) can be replaced on their own.
- R8: the module rinses clean with fresh water and has no pockets that trap sand or growth.

## Open questions
- ~~Overall rover size~~: ~430 × 400 × 180 mm (RV-00). Mass/buoyancy budget still open.
- ~~Manufacturing method~~: FDM (D005).
- Motor type and sealing approach (see decisions log).
