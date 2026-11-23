# HANDOFF — read this first (for any Claude session/account continuing this work)

Owner: Ramazan (Turkish, beginner, mostly phone; PC with Chrome + Claude in Chrome for uploads).
Store: **Savranne Studio** on **Cults3D** (account rmznsvrn). Listings in English, talk to owner in short Turkish.
Rules: original designs only; show only polished results; never type passwords; publish only with owner OK
(owner said 2026-11-23: "upload everything except the flexi animals", then "produce and upload, produce and upload").

## Current goal (2026-11-23)
1. Upload ready products (models/MORNING.md table) to Cults3D.
2. Make ARTIST-QUALITY products: detailed sculpted dragons, very realistic human figures
   (e.g. beer-belly man drinking beer). Owner explicitly does NOT want simple AI-looking things;
   high price is fine if it is artist-level. Use design-critic agent before showing anything.

## What exists (all in this repo)
- models/QUEUE.md — every product, price, status. models/MORNING.md — upload table (files, renders, listings).
- upload/ — zipped STL packs + JPG images per product, ready for the Cults3D form.
- Terrain: models/terrain (sci-fi Vol.1 pieces.py, Vol.2 pieces2.py), models/fantasy (medieval pieces_f.py,
  graveyard.py, dungeon.py, camp.py), export_*.py -> stl folders, lineup_*.py -> renders.
- Dice towers: models/dicetower/build.py (sci-fi), build_fantasy.py, build_crypt.py (same proven ramps).
- Bases: models/bases/gen.py (manifold3d). Markers: models/markers/gen.py (build123d + DejaVu fonts).
- Flexi (print-in-place): models/flexi/gecko2.py (joint system + builder), dragon.py, axolotl.py, shark.py.
  design-critic said v1 looked mechanical; v2 domed. Owner: redo dragons much more detailed before upload.
- Robot ShiftBots (T-01/T-02): paused.

## Pipeline that works
- Geometry: Blender bpy 5.3 headless via system/kit.py helpers (box/cyl/prism/cut/groove_ring, studio()),
  or manifold3d / build123d for exact solids.
- Export + checks: system/printexport.py export_root() -> single watertight body, split_parts must be [],
  components_dropped must be [] (non-empty = floating part: overlap it 0.3-0.5 mm into its support),
  overhang_area_mm2 small (bed-edge bevels are fine; big numbers = real overhang, find faces with trimesh normals z<-0.71).
- Render: Cycles, AgX, studio() infinity backdrop, 60-72 mm lens, RES/SPP env vars. Make contact sheets with PIL.
- Review: design-critic agent on renders BEFORE showing owner. mech-qa for print files.

## Lessons (hard-won)
- Build primitives at origin, transform mesh, then set location (else parts orbit world origin).
- Through-slab groove cutters split walls (hidden by corner posts) -> use groove_ring + split_parts check.
- Floating details: anything merely touching is dropped -> always overlap.
- Print-in-place flexi joint: vertical barrel knuckle (45 deg bulge) in a C-clamp disc centred on the pin,
  discs 2*Rc+0.5 apart, 0.35 mm clearance, neck only in the mid band near the knuckle,
  hole open above the knuckle. Validate: sweep each joint +/-35 deg against the WHOLE rest (dragon.validate_full).
- Bookcase-type recesses: print on the back (no bridges). Cornices: 45 deg taper boxes, never flat ledges.
- Fonts: build123d default "1" glyph looks wrong -> use /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf.
- Cults3D form: creation[name], creation[description], creation[details], category select, keywords,
  two file inputs (models, images). Price is set in a later step. Upload via Claude in Chrome file_upload (<=3.8 MB per call).
- Cults3D best-seller pages are behind Cloudflare (WebFetch fails); use WebSearch.
- Claude in Chrome only works on desktop Chrome (not phone). PC sleeping disconnects the extension.

## AI FIGURE PIPELINE (added 2026-11-23, owner approved; continue here if the session ends)
Owner wants artist-level, realistic figures (see examples: stylised collectible figurines). Code-modelling is not enough,
so the pipeline is: concept image (FLUX.1-schnell) -> image-to-3D (Microsoft TRELLIS.2, MIT) -> printable cleanup -> renders -> upload.
- Runs on **GitHub Actions** (.github/workflows/figure.yml, tools_ci/figure_job.py) with the repo secret **HF_TOKEN**
  (owner's Hugging Face token). NEVER put a token in chat, files or code; the sandbox safety system blocks that anyway.
- Add a job: figures/jobs/<name>.json {"prompt": ..., "seed": N, "concept_only": true|false}. Push -> workflow runs ->
  results committed to figures/out/<name>/ (concept.webp, model.glb, log.txt). Then `git pull`.
- concept_only=true first; show owner the concept; after approval set false and push again (reuses the concept).
- Free ZeroGPU quota ≈ ONE TRELLIS run per day per account. A cron retry was blocked by the safety system,
  so re-push (touch a job file) the next day for queued jobs. Owner budget is $0 (no HF PRO).
- Status 2026-11-23: concepts done for beer_belly_man, hoodie_skeleton, old_fisherman, dragon_statue (owner approved all 4).
  model.glb done: beer_belly_man. Others queued (quota).
- Cleanup: `NAME=<name> HEIGHT=120 python3 system/figure_post.py` -> calls system/solidify.py (voxel flood fill, PITCH 0.5;
  0.35 runs out of RAM) -> solid watertight STL + renders renders/fig_<name>_color.png and _grey.png.
  Known issue: voxel solid loses fine detail (stair-steps). Next step planned: union of Blender voxel-remesh shell (0.25 mm,
  keeps detail) with the eroded voxel core (manifold3d) so it is solid AND detailed.
- Cults3D: tick "made with AI" (honest). No copyrighted characters (no Yoda/Superman/club logos).
- After figures: articulated (flexi) dragon = AI-sculpted head/wings/tail + proven barrel-joint chain (models/flexi).
- Use agents: design-critic (quality), mech-qa (print), listing-writer (marketing/price) before uploading.

- 2026-11-23 11:00: beer_belly_man uploaded (5.99 EUR). Cleanup that worked: figure_post.py (Blender voxel shell 0.25 mm + eroded voxel core, manifold union) -> fast_simplification to ~160k tris -> pymeshfix repair -> zip STL (<3.8 MB for Chrome upload) + 3MF. Render with system/fig_render.py (color = AI texture as paint suggestion, grey = real print file).

- 2026-11-23 12:25 OWNER RULE: only FREE systems, no paid credits. Tripo API key is in secret TRIPO_API_KEY but the account has 0 credits (no free API credits any more) and Tripo free outputs are NOT licensed for commercial use -> do not use Tripo. Free sources: Hugging Face TRELLIS (MIT, ~1 run/day, HF_TOKEN secret) and Hunyuan 3D web (20/day, email login, owner logs in on his PC). Jobs now use engine=trellis. Do not create extra accounts to get around limits.

- 2026-11-23 12:45: Flexi Dragon v2 (models/flexi/dragon2.py, plate scales + spikes, validated) uploaded step 1 on Cults3D; Chrome disconnected before the price step -> finish: Cults3D > Designs (creations/mine) > draft 'Flexi Dragon with Wings...' > set price 2.99 EUR, Publish. Files: upload/flexi_dragon_stl.zip, renders/flexi_dragon_v2*.png.

- 2026-11-23 13:20: Dragon Egg Box uploaded (models/dragonegg/egg.py). Bundles active: Sci-Fi Complete, Fantasy Complete (Cults3D bundles: add designs one checkbox at a time with ~2.5 s pauses, reload to verify, then click ETKINLEŞTIR/Activate).
