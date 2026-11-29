# Deterministic 3D Art Gates & Anti-Slop Linters (G0–G7)

Use this contract on every character or creature build, especially when the requester is not a 3D artist.
Never declare a stage done by eye alone: every stage ends with deterministic numbers from
`scripts/ref_blueprint_check.py`, `scripts/art_lint.py`, and the `blender-live` measurement tools.

A render that "looks fine" from one front camera regularly hides 3D slop: flat cardboard depth, narrow
visual-hull box corners, nested shells under hair, self-intersecting folds, inverted UVs, Normal/Roughness
maps left in `sRGB`, pure-black/white PBR albedos, unweighted vertices, or joints that crush when posed.
Gates **G0–G7** catch every one of those deterministically.

---

## Gate Pipeline Overview

| Gate | When it runs | Tool / Script | Hard pass bar (BLOCKERs = 0) |
|------|--------------|---------------|------------------------------|
| **G0. Reference Blueprints** | Stage 01, before opening Blender | `scripts/ref_blueprint_check.py` | Clean cutouts (`0.02 <= fill <= 0.90`, uniform bg or alpha); `figure_px_tall >= 1800` for paint (`>= 512` for blockout); cross-view neck landmark drift `<= 6% H`; `0.15 <= D/W <= 1.80`; opposite-view parity (`FRONT_BACK`, `LEFT_RIGHT`) computed and gated views locked. |
| **G1. 3D Space & Multi-View Shape** | Stages 02–05 (clay gate before UVs/paint) | `art_lint.py --stage clay` + `outline_match` + `orbit_check` + 48-view clay pan | Grounded at `Z = 0` (`|z_min| <= 3% H`); target height `±8%`; `depth_y / width_x >= 0.12` (no cardboard slabs); gated views `outline_match >= 0.98` with paint off; `orbit_check(elevations=[-30,0,30])` `failed: 0` and `clay_banding_ratio <= 1.60`; smooth-edge spikes `<= 3%`; zero open defects on 48-view clay pan. |
| **G2. Scene & Transform Hygiene** | Every stage (`blockout` through `export`) | `art_lint.py` | `METRIC` units (`scale_length = 1.0`); zero negative scales (`det > 0`); uniform scale `(1,1,1)` and zero rotation `(0,0,0)` from `retopo` onward; `CHARACTER` root present; zero leftover temp/default names at `retopo+`; only `ARMATURE` modifier left unapplied at `export`; `VIEW_3D` area present on saved `.blend`. |
| **G3. Mesh & Topology Hygiene** | Every stage (`retopo+` enforces full rules) | `art_lint.py --stage retopo` | `0` NaN/Inf verts, `0` non-manifold edges, `0` lamina faces, `0` inconsistent normals / inside-out shells, `0` zero-area faces, `0` zero-length edges, `0` loose verts/wire edges, `0` floating debris shells, `0` self-intersecting triangle pairs, `0` n-gons (`retopo+`, except `speed_sculpt`), sliver faces `<= 0.5%`, quad aspect ratio `> 6:1` on `<= 2%` quads. |
| **G4. UV & Texel Density** | Stage 07 (`uv` through `export`) | `art_lint.py --stage uv` | Active UV map on every render mesh; `0` collapsed zero-area UV faces; `0` out-of-`[0,1]` loops (or `0` UDIM border crossings with `--udim`); `0` overlapping UV islands (unique-bake / `project_paint` meshes); inverted UV faces `<= 1%`; area stretch `p95 <= 4.0`; tile coverage `>= 45%`; texel density `p90/p10 <= 4.0`. |
| **G5. Materials, Textures & PBR** | Stage 09 (`shading` through `export`) | `art_lint.py --stage shading` + `visual_match` | `0` missing/empty material slots; `0` missing or zero-size images; power-of-two textures `<= 4096`; **Normal / Roughness / Metallic / AO / Bump MUST be `Non-Color`** and **Base Color / Emission MUST be `sRGB`**; PBR dielectric albedo `<= 5%` pixels outside `[30..243]` sRGB (skipped on unlit/toon/`PROJ_*`). |
| **G6. Rig, Skinning & Deformation** | Stages 10–10b (`rig`, `export`) | `art_lint.py --stage rig` + `art_lint.lint_pose_deformation` | Applied armature scale/rot; `0` zero-length bones; `0` negative pose bone scales; single root for game/export; L/R paired bones with mirrored roll; `0` unweighted verts; `<= 4` deform bones/vert (game/VRM/export) or `<= 8` (film); weights normalized (`|sum - 1| <= 0.01`); test poses show `0` collapsed faces (`area < 0.25x`) and `0` over-stretched faces (`area > 3.0x`). |
| **G7. 1:1 Painted Proof & Anti-Gaming** | Stage 09+ after every shape/UV/paint edit | `visual_match` + `orbit_check` + `three_quarter_check` + eye checklist | Run on a **saved and reopened `.blend` at rest pose** (frame 1): every gated view passes `iou >= 0.98`, `ssim >= 0.78`, `interior_edge_f1 >= 0.60`, `delta_e_mean <= 10`, `clay_banding_ratio <= 1.60`; `orbit_check` `failed: 0`, `missing_texture_pct <= 0.5%`; `three_quarter_check` `delta_e_mean <= 12` per region (head/body/legs). |

---

## How to Run the Linters

### 1. Gate G0 — Pre-3D Reference Blueprint Check (Pure Python, Before Blender)

```bash
python skill/blender-character/scripts/ref_blueprint_check.py \
  --front refs/front.png --left refs/left.png --back refs/back.png --right refs/right.png \
  --mode paint --out .scratch/g0_blueprints.json --overlay .scratch/g0_alignment.png
```

Read `recommended_gated_views`, `ungated_views`, `landmarks`, and `blockers` before placing `REF_*` empties.
If `ref.cross_view_landmark_drift` fails (FRONT and SIDE disagree on head/neck height by `> 6% H`), fix or
align the reference images first. Do not try to sculpt around mathematically contradictory blueprints.

### 2. Gates G1–G6 — Headless or Live Blender Art Linter

From the command line (headless verification on any saved stage `.blend`):

```bash
blender --background character_06_retopo.blend --python skill/blender-character/scripts/art_lint.py -- \
  --stage retopo --route sculpt --root CHARACTER --target-height 1.7 --out .scratch/lint_retopo.json
```

Inside a live `blender-live` session (`exec_python`):

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("skill/blender-character/scripts").resolve()))
import art_lint

result = art_lint.lint_scene(stage="retopo", route="sculpt", root="CHARACTER", target_height=1.7)
```

For Stage 10 / 10b pose-survival checks (after posing the armature into elbow bend, knee 70°, arm raise, crouch):

```python
import art_lint

result = art_lint.lint_pose_deformation(
    armature_name="rig",
    mesh_names=["body_retopo"],
    min_area_ratio=0.25,
    max_area_ratio=3.0,
)
```

---

## Anti-Slop Failure Catalogue (What Breaks, What Catches It, How to Fix)

| AI Slop / Bad 3D Failure | Why single-view eyes miss it | Deterministic Rule That Catches It | Exact Fix |
|--------------------------|------------------------------|------------------------------------|-----------|
| **Contradicting AI turnaround** (Front/Side height drift, mismatched Back) | Each 2D picture looks crisp alone | `ref.opposite_parity`, `ref.cross_view_landmark_drift` | Lock the agreeing primary pair (`FRONT` + `LEFT`), mark contradicting views report-only, or align/regenerate views before Stage 02. |
| **Cardboard / pancake 3D mesh** (flat in Y, cheats FRONT IoU) | FRONT camera scores `>= 0.98` | `scene.depth_to_width_ratio`, `outline_match(LEFT)`, 48-view clay pan | Sculpt real depth against `LEFT`/`RIGHT` profiles before fine fitting. |
| **Visual-hull box corners & crumpled fingers** (narrow `fit_outline` sigma) | Level FRONT & LEFT scores rise | `mesh.self_intersections`, `mesh.organic_sharp_spikes`, 48-view clay pan | Keep `fit_outline` `sigma_px >= 6.0`, mask face/hands/crown, run Taubin `sculpt_relax`, or rebuild from part profile curves. |
| **Terraced / slice-lofted rings** | Paint covers horizontal ridges from straight-on | `visual_match` / `orbit_check` `clay_banding_ratio > 1.60` | `sculpt_remesh` (~H/200) + `sculpt_relax(method="laplacian", along="Z")` (thin tips masked) + broad re-fit. |
| **Janus / double face or hair-flap ghosting** | Straight FRONT and straight LEFT both look clean | `three_quarter_check` `delta_e_mean > 12`, `project_paint` `cross_view.conflict_pct` | Measure front skin width + side hairline + iris depth (`likeness-1to1.md` step 2) and move only the ungated axis; never hack painter settings first. |
| **Nested shells / floating debris / inside-out normals** | Backface culling or front-only views hide them | `mesh.no_floating_debris`, `mesh.consistent_normals`, `-35°` close head pan | Delete inner overlapping shells, separate & purge debris islands, `recalc_face_normals`. |
| **Broken shading from wrong texture color space** | Looks subtly "plastic" or flat in viewport | `mat.colorspace_correct` (**BLOCKER**) | Set `image.colorspace_settings.name = 'Non-Color'` on Normal/Roughness/Metallic/AO maps and `'sRGB'` on Base Color/Emission. |
| **Un-relightable pure-black / blown-white PBR albedo** | Unlit preview hides clipped highlights/shadows | `mat.pbr_albedo_range` | Keep dielectric PBR Base Color inside `[30..243]` sRGB (`[50..243]` ideal) and metals `>= 180` sRGB; separate lighting from albedo. |
| **Stretched, overlapping, or inverted UVs** | Flat base color hides seam/normal corruption | `uv.no_overlaps`, `uv.no_inverted_faces`, `uv.area_stretch`, `uv.texel_density_consistency` | Add seams, unwrap with `Minimum Stretch`, `Average Islands Scale`, pack with margin `>= 0.008`. |
| **Stuck vertices, >4 bone weights, crushed joints** | Rest pose looks identical to a clean rig | `rig.no_unweighted_verts`, `rig.max_influences`, `rig.weights_normalized`, `lint_pose_deformation` | Assign missing weights, run `vertex_group_limit_total(limit=4)` + `vertex_group_normalize_all`, add joint support loops or driven corrective shape keys (Stage 10b). |

---

## Anti-Reward-Hacking Laws

1. **Clay before paint.** Never run UVs or `project_paint` until Gate **G1** (untextured clay `outline_match >= 0.98` + `orbit_check` `failed: 0` + 48-view clay pan clean) passes.
2. **Never lower a threshold or hide a failing view.** A `0.97` outline or `13.5` three-quarter delta E is `FAIL`. Report the number and the cause, or fix the geometry.
3. **Never move cameras to hide shape errors.** Calibrate references once at Stage 01 and keep them locked.
4. **Never claim a "3D match" from one picture.** Views without a real reference picture are `NOT_RUN` ("looked at, not measured"), never `PASS`.
5. **Save, reopen, re-measure at rest pose.** Every stage sign-off runs on the freshly saved & reopened `.blend` at rest pose (frame 1 / `REST`).
6. **Non-artist delivery dashboard.** End every stage with a compact status table: Gate ID, Status (`PASS`/`WARN`/`FAIL`/`NOT_RUN`), Measured vs Target, Saved `.blend` path, Visual proof PNG paths, and Plain-English open defects. Never summarize away a sheet—show the actual PNGs.
