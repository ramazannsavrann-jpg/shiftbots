# ShiftBots — production system for print-in-place transforming robots

Owner: Ramazan (Turkish, Android phone only, beginner). Talk to him in short Turkish; every value he must type goes on its own copy-paste line. Store: Savranne Studio. Marketplace: **Cults3D** (20 % commission). Listing text in English.

## Product rules
- Original designs only. Never use "Transformers", its character names, logos or recognisable looks (no red/blue truck-leader look-alike, no yellow/black car look-alike).
- Sell only what really works: every file must print and transform. Images must show the real model.
- Show the owner **only polished results** (no rough drafts). Produce printable files only after he approves the design images.
- Main colour of T-01: crimson red / gold. Other schemes (blue/orange, olive/tan, white/teal, black/lime) are "colour idea" images.
- When the usage limit runs out, schedule a continuation (send_later) and keep going after the reset.

## Pipeline (target: 30–60 min per new model once the system exists)
1. **Skeleton** (`system/skeleton.py`, to build): one proven transformation scheme reused for every model — head folds into chest, arms fold to the body sides, legs rotate back to form the vehicle rear, feet fold. Joints: print-in-place hinge, click-lock (ratchet), ball joint.
2. **Joint library** (`system/joints.py`): parametric, clearance 0.25 (tight) and 0.30 (loose) mm; ship both + free hinge test card (0.20–0.40 mm).
3. **Shell** (`models/<name>/shell.py`): vehicle/robot skin, auto-split onto skeleton parts.
4. **Validation** (must pass before anything is shown): sweep every joint through its range in small steps → pairwise intersection volume 0 (manifold3d `^`), min gap ≥ clearance (`min_gap`), `cad ... interference` / `cad ... dfm`, slice test with OrcaSlicer CLI (print time + grams for the listing), MuJoCo standing-stability check in robot mode.
5. **Output**: STL + 3MF (both clearances), Blender Cycles renders (robot hero, vehicle hero, transformation steps, colour-ideas sheet), Cults3D title/description/tags.

## Tools in this environment
- Python 3.13: `bpy` 5.3 (Blender headless, Cycles CPU ≈3 min @1100 px/128 spp on 2 cores), `build123d` + `cad` CLI (text-to-cad), `manifold3d`, `trimesh`, `scipy`, `mujoco`, PIL. `pip install --break-system-packages bpy build123d cad manifold3d trimesh mujoco fast-simplification` if missing.
- CadQuery is broken after the OCP upgrade from build123d → use build123d.
- OrcaSlicer: download the Linux AppImage from GitHub releases when needed (api.github.com may rate-limit; use the releases page).
- Skills in `.claude/skills/`: `cad`, `render`, `robot-simulation`, `print3d` (text-to-cad, MIT); `blender-hardsurface-modeling`, `blender-pbr-materials`, `blender-lighting-lookdev`, `blender-rendering` (el4cteo, MIT, Blender 5.3); `blender-modeling` (roble3, reference only — it expects a Blender MCP).
- Agents in `.claude/agents/`: `design-critic`, `mech-qa`, `listing-writer`.

## Lessons learned (keep)
- Hard-surface look: bevel every edge (Bevel + Weighted Normal, harden normals), panel lines as thin boolean cuts, functional details (pistons at knees/elbows, ball joints, bolts, vents, exhaust stacks, calipers) instead of random greebles. Studio: infinity-curve backdrop, key + fill + two rims + top softbox, AgX "Punchy", 60–72 mm lens, 3/4 view.
- Code pitfall: build boxes at the origin, transform the mesh, then set location (setting rotation_euler after a located primitive rotated parts around the world origin).
- Print-in-place clearance (FDM PLA): 0.2–0.3 mm friction joint, 0.4–0.5 free; robots ≈0.3. Loose joints make robots collapse → click-lock or friction joints. Tell buyers to wiggle joints free.
- Flexi (print-in-place) joint that works: vertical barrel knuckle (45° bulge) inside a C-clamp disc centred on the pin, discs spaced 2·Rc+0.5 → constant clearance at any angle. Neck through the clamp only in the mid band near the knuckle. Validate by sweeping every joint ±35° against the whole rest of the model (models/flexi/gecko2.py, dragon.py validate_full).
- Through-slab groove cutters can split walls into pieces that corner posts hide: use groove_ring (surface grooves) and check printexport split_parts.
- The first cube↔4-leg walker (legacy/cubebot) was rejected as too simple/unprofessional.

## Layout
- `tools/` current Blender scripts (lib.py palette/studio/wheel helpers, robot.py, car.py; env SCHEME, RES, SPP)
- `renders/` approved T-01 design images
- `legacy/cubebot/` first attempt (hinge test card is still useful as a free product)
