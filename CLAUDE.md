# Hull rover: working rules

Overview: `README.md`. Decisions: `docs/decisions.md`. Parts: `docs/parts.md`.

## Keep the build instructions current

https://axenu.github.io/hull-rover/build.html is the step-by-step build guide. **Any change to a part, a screw, a length or the assembly order must update it in the same commit.**

| File | What it is |
|---|---|
| `site/build-steps.json` | The guide: order, text, tools, where each part comes from. **The only place the build order is written.** |
| `site/rover.json` | The 3D model (glTF, exported from `cad/RV-00_rover-layout.sc`) |
| `site/build-core.js` | Turns the two into steps. Shared by the page and the checker |
| `site/build.html` | The page |
| `tools/fix-model.mjs` | Corrects the exported model where the CAD assembly lags or leaves hardware out |
| `tools/check-build.mjs` | Checks the guide against the model |

After a design change:
1. Update `site/rover.json` if a part's shape or position changed: replace that part's mesh, or export RV-00 again. Then `cd tools && npm ci && npm run model`. Every part needs `extras` with `label`, `kind` (printed / bought / made) and `group`.
2. Update `site/build-steps.json`. The left module (B) is generated from the right one (A), so edit A only.
3. `npm run check` must end with `OK`. It checks that every part is in exactly one step, that nothing already fitted blocks a part's way in, and that a key reaches every screw.
   - Fix a PATH or REACH problem by changing the order or the design. Use `known` only for a clash that is written up in `docs/decisions.md`.
   - It can't judge cables, soldering, soft parts (`flex`) or whether the text is right. Read those steps yourself.
4. Look at the changed steps in a browser: `python3 -m http.server -d site`, then `build.html#A8`.
5. Update `docs/build-TM.md` (print and hardware tables), the shopping list in `site/index.html`, and `docs/procurement.md` if quantities changed.

A push to `main` deploys `site/`. Run the check first.
