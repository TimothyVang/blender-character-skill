---
name: blender-character
description: Build, match 1:1 in 3D space, and deterministically lint a character or creature in Blender from concept art or turnarounds via blender-live MCP tools (blockout, sculpt, body cage, clothes, retopology, UVs, hair, PBR/toon shading, rigging, animation, lighting). Use when asked to create, sculpt, model, retopologize, unwrap, groom, shade, rig, animate, lint, or 1:1 reference-match a human, anime/VRM avatar, low-poly game character, or creature/monster in Blender.
---

# Blender Character from Concept Pictures (Deterministic 1:1 Pipeline)

Build characters in live Blender through `blender-live` MCP tools and `exec_python` (`bpy`). Every stage ends on
**deterministic gates (G0–G7)**—not artist eyeballing—so non-3D-artists get verified 3D geometry that matches
references in true 3D space without AI slop.

Read a stage's or route's reference file when you enter it, not up front.

## Choose a route

Match the user's request to the first fitting row, then follow its file pointers:

| Request / Target | Route | Core method | Read & Verify |
|---|---|---|---|
| Film, hero portfolio, realistic/stylized sculpt, or 1:1 likeness (default) | **Sculpt** | Blockout → sculpt → clothes → retopo → UVs → hair → shading → rig → render | Stages `01`–`11` below + `references/deterministic-gates.md` |
| Game-ready low-poly, mobile, Mixamo/Godot/Unity, strict tri budget (~9k verts) | **Low-poly game** | Mirrored poly-model at final resolution (no sculpt/Subdiv), single 1024 hand-painted texture, Mixamo FBX | Each stage's `"Low-poly game route"` section (skip Stage `06`) |
| Animatable cel-shaded anime, VTuber / VRM avatar (~50k–150k tris), ribbon hair, ARKit 52 | **Anime / VRM** | Quad Round Cube + creased Subdiv cages, NURBS ribbon hair (`Gridify` UVs), 2048 mask layers, VRM 4-bone rig + ARKit 52 | `references/anime-vrm-route.md`, `scripts/anime_vrm_check.py` |
| Anime/manga/chibi stylized sculpt head (sharp planar cheekbones, wedge nose, leaf locks) | **Anime clay planes** | Replaces Stage `03` soft head start with planar cuts, fused wedge nose, flat almond eyes, grooved locks | `references/anime-clay-planes.md`, `scripts/anime_clay_check.py` |
| Clean deformation-ready humanoid body on **any** route (male/female, realistic/stylized) | **Body cage** | Minimal 12-ring torso + crotch gusset + 12/16-vert contour limbs under live Subdiv 1 (replaces Stage `02` torso / Stage `06` body retopo) | `references/body-cage-topology.md`, `scripts/body_cage_check.py`, `scripts/outline_grab_plan.py` |
| Non-humanoid animal, beast, dragon, quadruped, leviathan, kaiju, or creature parts | **Creature / monster** | True 1:1 m scale, skeletal blueprints, `Draw Sharp + Draw` folds, longitudinal UDIMs, 5-part wet eye, modular IK/saliva/muscle/CFX rigs | `references/creature-paleoart-route.md`, `scripts/creature_route_check.py` |
| Static posed still or turntable only (never rigged or exported) | **Speed-sculpt** | Separate spheres in final pose, Grab `0.5`, Mask Extract clothes, vertex paint + toon/rim lighting | `references/speed-sculpt.md`, `scripts/speed_sculpt.py` (skip Stages `02`–`09`) |

**Specialist references (open only when needed):**
- Brush taxonomy & Blender 4.3+ Asset Shelf helpers (`Grab Silhouette`, `Grab 2D`, `Scrape Multiplane`, `Face Sets`, `Boundary`, `Cloth`) → `references/sculpt-brushes-guide.md`, `scripts/sculpt_brushes_check.py`
- Artist-specific Blender habits & `bpy` equivalents across all source courses → `references/how-they-use-blender.md`
- Scraping/indexing a new YouTube course or channel into this skill → `references/learn-from-a-video.md` (`scripts/course_grab.py`, `scripts/make_clips.py`, `scripts/clip_sheets.py`, `scripts/transcribe.py`, `scripts/short_grids.py`)

## Mandatory Deterministic Gate Contract (G0–G7)

Read `references/deterministic-gates.md` for full thresholds and the Anti-Slop Failure Catalogue. Never bypass a
`BLOCKER` or lower a gate threshold.

1. **G0 before Blender (`scripts/ref_blueprint_check.py`):** Verify reference cutouts, resolution (`>= 1800 px`
   tall for paint, `>= 512 px` for blockout), opposite-view parity (`FRONT_BACK`, `LEFT_RIGHT`), and cross-view
   vertical landmark alignment (`neck_z_drift <= 6% H`, `0.15 <= D/W <= 1.80`). Lock `recommended_gated_views` and
   list contradicting views as report-only before placing `REF_*` empties.
2. **Clay-first lock (G1 before Stage `06`/`07`):** Untextured grey clay must pass `outline_match >= 0.98` on every
   gated view, `art_lint.py --stage clay`, `orbit_check(elevations=[-30, 0, 30])` (`failed: 0`,
   `clay_banding_ratio <= 1.60`), measured 3D landmarks (`references/likeness-1to1.md` step 2), and a clean 48-view
   studio+cavity clay pan (`references/clay-first.md`). Never paint to hide bad clay.
3. **Stage linter (`scripts/art_lint.py`):** Run after every stage from `blockout` through `export` (`--stage <stage>
   --route <route> --root CHARACTER`). Zero `BLOCKER` findings allowed on units, transforms, negative scale,
   grounding/depth ratio, non-manifold/lamina/self-intersecting faces, normals, n-gons, UVs/overlaps,
   `Non-Color` vs `sRGB` shader color spaces, PBR albedo range, unweighted/`>4` skin weights, and pose collapse
   (`art_lint.lint_pose_deformation`).
4. **Save-reopen-remeasure at rest pose (G7):** Every 1:1 sign-off runs on the saved and reopened `.blend` at rest
   pose (frame 1 / `REST`) with `visual_match`, `orbit_check`, `three_quarter_check`, and the eye-review sheet
   checklist (`references/likeness-1to1.md`).

## Before you start

1. Call `blender_status`; if unreachable, call `blender_launch`. Stop and report if `blender-live` MCP tools are
   missing. When `blender_scene` relay tools are mounted, call `blender_targets` to verify the active `.blend`.
2. Require reference pictures (ask once if none exist). Run `scripts/ref_blueprint_check.py` (Gate **G0**), read
   `references/01-concept-and-references.md`, and for any 1:1 job read `references/deterministic-gates.md`,
   `references/likeness-1to1.md`, and `references/clay-first.md` now.
3. Save immediately to a numbered `.blend` (`character_01_refs.blend`, `character_02_blockout.blend`, …) and save a
   new file before every risky pass (`*_prefit`, `*_clean_clay`). Set `undo_steps = 8` and `undo_memory_limit = 2048`
   after every file open.

## Stages (Execute in Order; Pass Exit Gate Before Advancing)

| # | Stage | Read | Deterministic Exit Gate (must pass before next stage) |
|---|---|---|---|
| 01 | Concept & references | `references/01-concept-and-references.md` | `ref_blueprint_check.py` passes **G0**; `REF_*` empties placed; gated vs report-only views listed; `character_01_refs.blend` saved. |
| 02 | Blockout | `references/02-blockout.md` | All `BLK_*` parts under `CHARACTER`; `art_lint.py --stage blockout` `0` blockers; `outline_match` baseline recorded. |
| 03 | Sculpt face | `references/03-sculpt-face.md` | Face landmarks match 2K front/side measurements (`likeness-1to1.md` step 2); `art_lint.py --stage clay` `0` blockers. |
| 04 | Sculpt body | `references/04-sculpt-body.md` | Joined limb/torso/hand/foot masses match proportions; `art_lint.py --stage clay` `0` blockers. |
| 05 | Clothes & accessories | `references/05-clothes-accessories.md` | Separate named garments; **full Clay Gate (G1)** passes: gated `outline_match >= 0.98` (paint off), `orbit_check` `failed: 0`, 48-view clay pan clean (`references/clay-first.md`), `art_lint.py --stage clay` `0` blockers. |
| 06 | Retopology | `references/06-retopology.md` | `body_retopo` + garment `*_retopo` meshes pass `art_lint.py --stage retopo` (`0` blockers: `0` non-manifold, `0` n-gons, `0` self-intersections, `0` flipped normals) and hold gated `outline_match >= 0.98`. |
| 07 | UVs | `references/07-uv.md` | `art_lint.py --stage uv` `0` blockers (`0` missing/collapsed/OOB/overlapping UVs, `stretch_p95 <= 4.0`, coverage `>= 45%`). |
| 08 | Hair | `references/08-hair.md` | Single continuous hair volume / groomed curves; close `-35°` under-head capture shows zero nested shells or forehead gap. |
| 09 | Shading & texturing | `references/09-shading-texturing.md` | `art_lint.py --stage shading` `0` blockers (color spaces `Non-Color`/`sRGB`, zero missing images, valid PBR albedo) + **G7 1:1 Proof** (`visual_match`, `orbit_check`, `three_quarter_check`, eye checklist). |
| 10 | Rigging & posing | `references/10-rigging-posing.md` | `art_lint.py --stage rig` `0` blockers (`0` unweighted, `<= 4` weights on game/VRM/export, normalized) + `lint_pose_deformation` `0` collapsed/over-stretched faces across test poses; return to rest frame 1. |
| 10b | Rig for animation | `references/rig-for-animation.md` | *(Skip for stills.)* IK/FK snapping, driven correctives (never apply armature to bound mesh), clean test cycle, actions on NLA, `art_lint.py --stage export` `0` blockers. |
| 11 | Lighting & presenting | `references/11-lighting-presenting.md` | Final studio renders + turntable/proof sheets delivered from reopened `.blend`. |

## Conventions

- **Space:** Z up, feet on `Z = 0`, character faces `-Y` (`FRONT` sees the face; Blender `RIGHT` looks from `+X`
  at the character's left side). Always name reference pictures by Blender view.
- **Pose & scale:** Model in neutral A-pose (arms clear of torso, legs slightly apart) at real-world height
  (`1.7 m` default; stage offsets scale with `H`). Work X-symmetric (`sculpt_begin(obj, symmetry="X")`) until
  asymmetry is required. Apply uniform scale `(1,1,1)` before sculpting or rigging.
- **Canonical object names** (later stage helpers query these exact names):
  - `REF_FRONT`, `REF_LEFT`, `REF_RIGHT`, `REF_BACK`, `REF_TOP` — reference empties (Stage `01`).
  - `CHARACTER` — origin empty parenting every renderable part (Stage `02+`; `turnaround_sheet` and `outline_match`
    automatically include all children).
  - Blockout (`02`–`05`): `BLK_head`, `BLK_neck`, `BLK_ears`, `BLK_nose`, `BLK_eye`, `BLK_torso_upper`,
    `BLK_torso_mid`, `BLK_pelvis`, `BLK_upper_leg`, `BLK_lower_leg`, `BLK_foot`, `BLK_shoulder`, `BLK_upper_arm`,
    `BLK_lower_arm`, `BLK_hand` (Stage `04` fuses into `BLK_leg`, `BLK_torso`, `BLK_arm`, rebuilt `BLK_hand`/`BLK_foot`).
  - Clothes & hair (`05`, `08`): `Shirt`, `Trousers`, `Skirt`, `Boot.L`, `Boot.R`, `Hair.Cap`, `Hair.Lock`,
    `Hair.Band`, `hair_scalp`.
  - Final meshes (`06+`): `Body` (fused sculpt, deleted/hidden after retopo), `body_retopo`, `Shirt_retopo`,
    `Skirt_retopo`, `Boot.L_retopo`, `Boot.R_retopo`, `Eye.L`, `Eye.R`, `Mouth`.
  - Rig & presentation (`10`–`11`): `rig` (generated from `metarig`, widgets in `WGTS_rig`), `rig_baked` (export),
    corrective keys (`elbow_bend.L`, `knee_bend.L`, …), named NLA actions, `backdrop`.
  - Delete or hide throwaway objects (`BLOCKOUT_PROXY`, `BLKC_*`, `BODY_TMP`, `body_pose_fix`, `*_old`,
    `*_blockout`, `body_quadriflow`, `HAIR_OUTLINE_PROXY`, `*_rig_helper`) before Stage `06` exit (`art_lint.py`
    flags leftovers).

## Tight Sculpting Loop

1. **Look:** `turnaround_sheet(object="CHARACTER", references={...})` side by side with references.
2. **Fix biggest error first:** proportion/silhouette → broad anatomical masses → secondary forms → creases.
3. **Stroke:** `sculpt_strokes` with `"snap": true` and radius sized from `mesh_report` bounds; verify
   `moved_verts > 0` and `max_move`. Protect finished regions with `sculpt_mask(op="box", ...)` and clear after.
4. **Cross-check orthogonal + 3/4 views:** verify the front edit did not break side depth or 3/4 curvature.
5. **Measure:** `outline_match` (red = missing shape, blue = extra shape) and `art_lint.py --stage clay`.

| Job | Brush |
|---|---|
| Move region, fix proportion, set silhouette | `grab` (radius 1/3–1/2 part width) |
| Pull limb, ear, horn, finger, tail | `snake_hook` |
| Build broad volume (cheek, muscle, brow) | `clay_strips` |
| Raise/lower smaller form | `draw` |
| Swell volume evenly | `inflate` |
| Cut fold, lid/lip line, hem, pleat | `crease` |
| Blend lumps | `smooth` |
| Iron ripples/terraces over mesh | `sculpt_relax` (`taubin` keeps volume; `laplacian` `along="Z"` removes horizontal bands) |

Grow parts from primitives or voxel remeshes—never ring-stacked slice lofts (terraced bands fail
`clay_banding_ratio`). Use `fit_outline` only after part fitting, with broad `sigma_px` (`6`–`10`), masked
face/hands/crown, and Taubin `sculpt_relax` + clay pan immediately after.

## Two Connections to Blender

| | `blender-live` (primary) | `blender_scene` relay |
|---|---|---|
| Tools | `exec_python`, sculpt, capture, measure, paint, render | `blender_targets`, `blender_observe`, `blender_act`, `blender_wait` |
| Scope | Full `bpy` API on the active file | One pinned saved `.blend` (Object Mode select, world move, frame, save, undo) |
| Sync | Re-check `blender_targets` + `blender_observe` after `save_file`/`open_file` switches the pinned document | Pass latest `id` + `revision`; re-observe on stale revision or unknown outcome |

## Reporting (Non-Artist Proof Dashboard)

End every stage and final delivery with:
1. **Gate table:** Gate ID (`G0`–`G7`), status (`PASS` / `WARN` / `FAIL` / `NOT_RUN`), exact measured numbers vs
   thresholds (`art_lint.py` counts + per-view `outline_match`/`visual_match`/`orbit_check`/`three_quarter_check`
   + `reference_pairs`). Report views without references as `"looked at, not measured"`.
2. **Saved `.blend` path** (reopened and re-measured at rest pose) and **visual proof PNGs** shown directly in
   chat (`turnaround_sheet`, outline overlay, clay pan, and from Stage `09+`: `visual_match`, `orbit_check`,
   `three_quarter_check` sheets).
3. **Plain-English open items:** any remaining visual defects, skipped steps, or stalled gates with measured cause.

## Tools at a Glance

| Tool | Role |
|---|---|
| `blender_status`, `blender_launch`, `open_file`, `save_file`, `set_frame` | Session, files, timeline |
| `exec_python`, `headless_run` | Live `bpy` execution, linters, background bakes/renders |
| `scene_tree`, `object_info`, `mesh_report` | Live scene & mesh stats |
| `reference_setup` | Place `REF_<VIEW>` empties |
| `sculpt_begin`, `sculpt_strokes`, `sculpt_remesh`, `sculpt_relax`, `sculpt_mask` | Direct deterministic sculpting |
| `fit_outline`, `project_paint` | Bounded outline warp and occlusion-aware UV projection |
| `viewport_capture`, `turnaround_sheet`, `render_image`, `motion_preview` | Visual inspection captures |
| `outline_match`, `visual_match`, `orbit_check`, `three_quarter_check`, `compare_images` | Measured 1:1 pixel, colour, clay-banding & cross-view checks |
| `scripts/ref_blueprint_check.py`, `scripts/art_lint.py` | Deterministic **G0** blueprint validator and **G1–G6** 3D art linter |
| `blender_targets`, `blender_observe`, `blender_act`, `blender_wait` | `blender_scene` relay inspection and verified moves/saves |
