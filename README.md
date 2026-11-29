# blender-character-skill

Teach an AI agent to build a character in Blender from concept pictures, by hand: blockout, sculpt, clothes,
retopology, UVs, hair, shading, rig, lighting.

Parts:

| Part | Where | What it does |
|------|-------|--------------|
| The skill | `skill/blender-character/` | A Claude skill: one entry file and one reference file per stage of the character pipeline. |
| The MCP server | `mcp/blender-live/` | Drives a running Blender: run Python, capture the viewport, sculpt, remesh, mask, place references, and measure the model's outline against reference pictures. |
| The course grabber | `skill/blender-character/scripts/course_grab.py` | Turns a video course into a transcript per chapter plus the frames that go with it, for writing skills like this one. |
| Visual study annotations | `annotations/qy-wwP-b9HY/` | 1,253 structured visual study labels across 11 stage JSONL files (`53` in stage 01 + `120` each in stages 02–11) backing the stage notes. |
| Low-poly route annotations | `annotations/mlnR-Eyazh0/` | 366 labels read off the screen of a silent speed-model (157 study sheets, every one labelled), in 11 JSONL files (stages 01–05 and 07–11, plus `00-intro`), backing each stage file's "Low-poly game route" section. |
| Speed-sculpt annotations | `annotations/FGU0ZwYub-0/`, `umF8UhsczO4/`, `huJs2R7JckM/`, `Yq9Dzaw2f1k/`, `ainRAUwXMO4/` | 252 labels from five YanSculpts videos: the D.Va Short (30), two 22-minute timelapses (89 + 73, from 91 study sheets) and the Venom and Spider-Man Shorts (28 + 32, narration transcribed with Whisper), backing `references/speed-sculpt.md`. |
| Anime clay annotations | `annotations/mrscapsule/` | 285 labels (200 seen, 85 inferred) read off the screens of all 48 MRScapsule Shorts (music only, ZBrush, filmed with a phone), one JSONL per Short, backing `references/anime-clay-planes.md`. |
| Speed-sculpt recipe | `skill/blender-character/scripts/speed_sculpt.py` | That method as Python: an ordered plan of `blender-live` tool calls (spheres per part, face strokes, eyes before lids, brow/lash strips, hair locks, mask-extract clothes, vertex paint, toon material, rim lights). Tested without Blender in `tests/test_speed_sculpt.py`. |
| Anime / VRM route annotations | `annotations/duXdjShJlD4/` | 907 labels (789 seen, 118 inferred) across 10 stage JSONL files plus `walkthrough.md`, read from all 898 one-minute 2×2 study sheets of Wulong's 14.5-hour silent *Arcana* build, backing `references/anime-vrm-route.md` and `scripts/anime_vrm_check.py`. |
| Body cage annotations | `annotations/NO7a5AUef7U/` | 112 labels across 9 chapter JSONL files, read from all 44 one-minute 2×2 study sheets (plus extra frames at every topology step) of 2AM's narrated body-topology video, backing `references/body-cage-topology.md` and `scripts/body_cage_check.py`. |
| Creature / paleoart & monster annotations | `annotations/GHAV51igy9c/`, `W6IeDnLGFOo/`, `JFP8bHHUUo4/`, `7dKxq7KWQAs/`, `dumnJ78SicI/`, `VRjQHAowu6o/` | 263 labels across 23 stage JSONL files plus 4 `walkthrough.md` files, read visually from all 127 study sheets (plus 1080p UI crops) across AnotherDude's three *T. rex* timelapses, DemNikoArt's monster rig/roar breakdown, Meta Dumplings' silent *Leviathan* test rig, and VFX Grace's wolf CFX workflow, backing `references/creature-paleoart-route.md` and `scripts/creature_route_check.py`. |
| Sculpt brush shelf annotations | `annotations/5-mNgCpEkCI/` | 82 labels across 3 stage JSONL files plus `walkthrough.md`, read visually from all 82 study sheets across all 51 chapters of Grant Abbitt's Blender 4.3.1 brush masterclass, backing `references/sculpt-brushes-guide.md` and `scripts/sculpt_brushes_check.py`. |

## Status

- **Speed-sculpt plan** (`skill/blender-character/scripts/speed_sculpt.py`): all 79 steps replayed in live Blender
  4.5.16 over real MCP stdio (`uv run --script mcp/blender-live/speed_sculpt_smoke.py OUT_DIR` with `BLENDER_EXE`
  set), 12 of 12 checks passing:
  - every stroke moved vertices;
  - every part exists, and the one-sided parts are mirrored;
  - the brow and lash strips have their modifier stack;
  - the top was extracted from the mask;
  - paint reached vertices;
  - the toon material and the 4 rim lights are in place;
  - the figure stands at the requested height.

  The result is a posed, painted mannequin, not a likeness: the face and front hair locks are crude until shaped
  against reference pictures. The smoke uses its own bridge port (9891) and never touches an open Blender.
- **Anime / VRM avatar helpers** (`skill/blender-character/scripts/anime_vrm_check.py`): extracts all 7 Python helper
  blocks verbatim from `references/anime-vrm-route.md` (`round_cube`, `lash_cage`, `pleated_skirt_cage`,
  `nurbs_ribbon_to_strip_mesh` + `gridify_quad_strip`, `build_mask_layer_material` + `flatten_mask_layers_to_image`,
  `vrm_humanoid_armature` + `add_secondary_chain` + `limit_and_normalize_weights` + `weight_hair_ribbon_chain` +
  `copy_seam_weights`, and `join_face_islands` + `build_eye_look_keys` + `ensure_arkit_keys` +
  `mirror_shape_key_from_mix` + `add_stacked_corrective_key` + `.glb` skin/morph export) and runs them in headless
  Blender 4.5.16 (`--background --factory-startup`), 10 of 10 checks passing.
- **MCP sculpt, 1:1 and review tools:** tested against live Blender 4.5.16 over real MCP stdio
  (`mcp/blender-live/sculpt_smoke.py`, 60 checks passing, including `sculpt_relax`, `fit_outline`, `project_paint`,
  `visual_match`, `orbit_check` and `three_quarter_check`).
- **Outline and pixel measuring, projection helpers, MCP contracts, and course/sheet tools:** tested without Blender
  (`tests/`, 62 tests passing).
- **Body cage helpers** (`skill/blender-character/scripts/body_cage_check.py`): runs the 3 Python helper blocks of
  `references/body-cage-topology.md` verbatim in headless Blender 4.5.16 (`--background --factory-startup`). It
  builds a female body end to end and a male body (`RINGS_MALE`, no breast step) through the apply and limbs.
  9 of 9 checks pass:
  - one-triangle cage under unapplied Mirror + Subdivision 1;
  - the apply keeps the evaluated mesh and leaves 12 / 16-vertex arm and leg rings;
  - all-quad contour limbs;
  - isolated relax back toward the surface with the border pinned;
  - flatten and circle loops;
  - Linear Connected pelvic tilt;
  - matching-ring bridge that refuses unequal rings;
  - the same rules on the male table;
  - measuring an existing body: a known cage read back to 5e-9 H, a culled band filled in, leg radii within 6 %.

  Live test: in a GUI Blender over real MCP stdio, a measured body cage (1,159 verts) replaced the Ghibli girl's
  142,130-vert body under her own clothes, head and hands. After 14 `fit_outline` rounds FRONT stalled at 0.9791.
  Grab strokes planned from the overlay (`scripts/outline_grab_plan.py`, tested in `tests/test_outline_grab_plan.py`)
  then took FRONT to **0.9807**, passing; LEFT stayed **0.9813**, passing. The old body measured 0.9832 / 0.9837.
  Both views held after saving and reopening `ghibli_cage_04_grab.blend`. The mesh had 0 n-gons, 0 non-manifold
  edges and 0 flipped edges, and a 70° knee bend gave no collapsed faces. See the end of
  `references/body-cage-topology.md`.
- **Creature / paleoart & monster helpers** (`skill/blender-character/scripts/creature_route_check.py`): extracts all 12
  Python helper blocks verbatim from `references/creature-paleoart-route.md` (`skeletal_ref_planes` + `uv_tooth_arcade`,
  `crease_and_bolster_folds`, `reptile_eye_assembly` with dual-Shrinkwrap `Rex_EyeWet` tear meniscus,
  `assign_longitudinal_udims` + `build_creature_udim_sss_material`, `theropod_creature_rig` with 3-bone digitigrade IK,
  additive `Copy Rotation` tail curl, Y-scale `Action` toe curl and `Stretch To` muscle, `attach_creature_fuzz`,
  generalized monster rigs `spline_ik_tentacle_rig` + `wing_patagium_rig` + `add_monster_limb_ik` +
  `bind_rigid_osteoderms`, plus `add_volume_support_bones` + `add_stretchy_tongue_and_flap_ik`,
  `build_hooked_saliva_rig`, `serpentine_leviathan_rig` + `bake_serpentine_follow_leader`,
  `add_fascia_web_and_zone_groom`, and `layer_creature_life_and_shake`) and runs them in headless Blender 4.5.16
  (`--background --factory-startup`), 15 of 15 checks passing.
- **Sculpt brush shelf helpers** (`skill/blender-character/scripts/sculpt_brushes_check.py`): extracts all 6 Python
  helper blocks verbatim from `references/sculpt-brushes-guide.md` (`silhouette_grab` + `ortho_slab_grab`,
  `planar_scrape_fill` + `multiplane_scrape`, `tangential_slide_relax`, `assign_anatomical_face_sets` +
  `face_set_pose_bend`, `open_cuff_multires_setup` + `boundary_cuff_deform`, and `cloth_tension_fan` +
  `cloth_pinch_seam` + `tufted_button_dimple`) and runs them in headless Blender 4.5.16 (`--background
  --factory-startup`), 6 of 6 checks passing.
- **Skill stage files (Stages 01–11 E2E proof):** executed end to end in live Blender 4.5.16 through the `blender-live` MCP server from a real front concept image (`character_01_refs.blend` through `character_11_final.blend`): 13 blockout parts, sculpted face/body (`BLK_head` `symmetry_error=0.000385`, `symmetry_p95_error=0.001598`, `symmetry_max_error=0.004978`), clothes/cloak/hair/goggles, manifold retopo (`body_retopo` 6,060 faces, `non_manifold_edges=0`), 13 UV-unwrapped meshes, `hair_scalp` + 710 hair curves, 15 shaded renderables, Rigify 918-bone rig (`0` unweighted body vertices, `0.4618 m` verified pose deformation), and Cycles studio renders.
  - **Likeness measurement (`outline_match`, `threshold=0.98`):** `FRONT` measured `0.9055` IoU (`failed` at the strict `0.98` target; remaining gap comes from the reference's studio floor cast shadow, inter-boot shadow, and fine hair/cuff differences). `BACK`, `LEFT`, `RIGHT`, and `TOP` were `not_run` ("looked at, not measured", no reference pictures for those views).
  - **Limitations:** retopology in the scripted E2E run used voxel/clean-mesh lowpoly proxies rather than hand-placed edge-loop patches; hitting `>= 0.98` across multiple views still requires multi-view clean-cutout references and iterative sculpting/fitting. Bpy snippets in stage files carry explicit verification markers for Blender 4.5.16.
- **1:1 run (Ghibli-style girl, Midjourney FRONT/BACK/LEFT/RIGHT/TOP pictures):** the slice-lofted model from the
  earlier run (FRONT `iou 0.972`, clay banding `14.3`, delta E `13.8`) was remeshed, relaxed, outline-fitted,
  sculpted (nose, brow, collar, pleats, hair clumps, boot folds), the face cut out of the hair helmet, the forearms
  moved onto the drawn arm, and painted with `project_paint`. FRONT and LEFT pass every `visual_match` gate
  (FRONT `iou 0.984`, SSIM `0.820`, edge F1 `0.965`, delta E `1.6`; LEFT `iou 0.981`, SSIM `0.786`, edge F1
  `0.978`, delta E `1.6`), reproduced after saving and reopening; `orbit_check` passes all 16 angles. BACK and RIGHT
  stop near `0.89` outline because their pictures disagree with FRONT and LEFT (`reference_pairs` `0.893` and
  `0.880`); TOP is drawn in a T-pose. `three_quarter_check` (neighbouring pictures painted on their own, compared at
  45/135/225/315 degrees, CIEDE2000 `<= 12` per region) passes 135, 225 and 315 degrees; at 45 degrees the head
  measures `12.97`: the right picture's eye sits about 1 cm off the front picture's eye on the surface. The double
  face it caught measured `17` to `24`, the hair flap `17`.

## Set up

Needs [uv](https://docs.astral.sh/uv/), Blender 4.5, and for the grabber `yt-dlp` and `ffmpeg`.

1. Register the MCP server with your client (see `mcp/mcp-client.example.json`), pointing `BLENDER_EXE` at your
   Blender. The server starts Blender with its bridge when you call `blender_launch`.
2. Copy `skill/blender-character/` into your skills folder (for Claude Code: `~/.claude/skills/`).
3. Ask for a character and give it reference pictures. For a 1:1 match, run it as an omp goal (needs the
   `goal.enabled` setting): fill in `goals/character-1to1.md`, then
   `omp --goal (Get-Content -Raw goals/character-1to1.md)` in PowerShell, or `/goal` with the text in a session.
   `goals/ghibli-1to1.md` is the filled-in goal that continues the Ghibli run from its current state.
   `goals/body-cage-ghibli.md` finishes her on the new body cage: topology edits, head and hands joined in, rig
   test poses, paint, `visual_match` and `orbit_check`, committing each criterion. Start it with
   `omp --goal (Get-Content -Raw goals/body-cage-ghibli.md)`.

Run the tool checks yourself:

```
uv run --script mcp/blender-live/sculpt_smoke.py .scratch/sculpt-smoke
python -m pytest tests
```

## Security

The bridge listens on 127.0.0.1 only, and its `exec` command runs any Python it is sent. Any program on the same
computer can send it. Set `BLENDER_LIVE_TOKEN` (the same value for Blender and the MCP server) to require a token.

## How likeness is measured

`outline_match` captures the model as a flat orthographic silhouette from each view that has a reference picture
(Standard view transform, so an edge pixel is cut at half coverage), registers it onto the picture with a small
reported shift and scale (at most 4 px and 1.5 %), and reports their overlap (intersection over union, target `0.98`
per view). A view with no reference picture is reported `not_run`: it was not checked, and the skill never counts it
as a pass. `reference_pairs` reports how well opposite pictures agree (BACK is the FRONT outline mirrored): below
0.98 no single model can pass both.

Inside the outline, `visual_match` proves pixels per referenced view with five gates — outline IoU (`>= 0.98`),
masked SSIM (`>= 0.78`), interior edge F1 (`>= 0.60`), a CIEDE2000 colour proof like a printer's (mean delta E
`<= 10`, with the reference's dominant inks as hex beside the model's) and untextured clay banding (`<= 1.60`, so
ring-stacked geometry cannot hide behind a projected texture). `orbit_check` scores the surface from every angle
and returns a sheet for review by eye. `skill/blender-character/references/likeness-1to1.md` is the loop that uses
them, with `fit_outline` (warp the outline onto the pictures), `sculpt_relax` (iron terraces) and `project_paint`
(paint the pictures onto the UVs with depth-buffer occlusion, reporting where pictures disagree in 3D).

The same Blender can also be reached through the `blender_scene` relay of the app-automation-relay skill
(document identity, verified moves and saves); the skill's "Two connections to Blender" says which to use.

## How the sculpt tools work

Blender's own brush operator cannot be scripted reliably (it crashed Blender 4.5.16 when driven from a timer), so
`sculpt_strokes` moves vertices directly with numpy. The brushes share Blender's names (`grab`, `snake_hook`,
`draw`, `clay_strips`, `inflate`, `crease`, `smooth`) but are simpler; `sculpt_cmds.py` says exactly what each does.
Strokes do not depend on the viewport, repeat exactly, and each one reports how many vertices it moved.

## Grab a course

```
python skill/blender-character/scripts/course_grab.py "https://www.youtube.com/watch?v=VIDEO_ID" --out references/video-courses
python skill/blender-character/scripts/course_grab.py urls.txt --chapters 3-6
```

Per video it writes `chapters/NN-<slug>.md` (timed transcript), `frames/NN-<slug>/HHMMSS.jpg` (where the picture
changes, where the speaker points at the screen, and at least one per 30 seconds) and `index.json`. Running it again
skips what is already there. It needs English captions and exits with code 2 without them, unless the video has
no narration (a speed-model set to music): then pass `--silent` to all three tools. The grabber keeps the chapters and
frames with empty transcripts, and `make_clips.py` / `clip_sheets.py` cut every chapter into equal clips of at most
`--max` seconds. The study labels then come from what is on screen: the key-cast overlay, redo panels and modifier
panels.

```
python skill/blender-character/scripts/course_grab.py "https://www.youtube.com/watch?v=mlnR-Eyazh0" --silent
python skill/blender-character/scripts/make_clips.py references/video-courses/mlnR-Eyazh0 --silent
python skill/blender-character/scripts/clip_sheets.py references/video-courses/mlnR-Eyazh0 --silent
```

If YouTube answers "Sign in to confirm you're not a bot" or HTTP 429, update yt-dlp first
(`python -m pip install -U "yt-dlp[default]"`); that was enough here.

Then cut it into short captioned clips and make study sheets an agent can read:

```
python skill/blender-character/scripts/make_clips.py references/video-courses/VIDEO_ID           # 8-30 s clips + clips/manifest.jsonl
python skill/blender-character/scripts/clip_sheets.py references/video-courses/VIDEO_ID          # 2x2 full-resolution frames + transcript per clip
```

Each clip starts where the narrator starts a line, never crosses a chapter, and its manifest row carries the spoken
text and the skill stage it belongs to. Sheets let an agent that cannot play video see what the artist did on screen.

The output is study material for your own use. It is git-ignored here; do not republish someone else's course.

## Credit

The stage files are our own notes on the method taught in Kenny Praise's free masterclass
[How to Create Stylized 3D Characters](https://www.youtube.com/watch?v=qy-wwP-b9HY), with timestamps pointing back
at it. No part of the video, its captions or its frames is included in this repository. Watch the course: it shows
what these notes can only describe.

The "Low-poly game route" sections are our own notes on Nhij Quang's
[Blender 3D Quick Modeling Character For Game - Girl#01](https://www.youtube.com/watch?v=mlnR-Eyazh0), read from
the screen (the video has no narration); their timestamps are marked `NQ`. The same applies: nothing from the video
is included here.

`references/rig-for-animation.md` takes its rigging steps and its list of pose fixes from YanSculpts'
[3D Character Creation Walkthrough - Part 2 - Rigging and Posing Tifa](https://www.youtube.com/watch?v=vPFRxvsOBb4)
(timestamps marked `YT`). The video rigs for a still pose only; the animation steps in that file (snapping, driven
correctives, cycle check, actions, bake) are our own, checked in Blender 4.5.16.

`references/speed-sculpt.md` is our own notes on YanSculpts'
[How to Sculpt D.Va in 1 Minute](https://youtube.com/shorts/FGU0ZwYub-0),
[Sculpting a Girl (Summer)](https://www.youtube.com/watch?v=umF8UhsczO4),
[Sculpting a Girl (Black and White)](https://www.youtube.com/watch?v=huJs2R7JckM),
[Venom in 1 minute](https://youtube.com/shorts/Yq9Dzaw2f1k) and
[Spider-Man in 1 minute](https://youtube.com/shorts/ainRAUwXMO4) (his channel: https://www.youtube.com/@yansculpts);
its timestamps are marked `YS`. Only the method is described; the characters and the videos are theirs.

`references/anime-clay-planes.md` is our own notes on the 48 Shorts on
[MRScapsule's channel](https://www.youtube.com/@MRScapsule/shorts), read from the screen (the Shorts are music
only, sculpted in ZBrush); its timestamps are marked `MRS <video id>`. We translated the ZBrush steps to Blender and
tested the helpers in Blender 4.5.16. The characters are their original creators', and the sculpts and videos are
MRScapsule's; nothing from the videos is included here.

`references/anime-vrm-route.md` and `annotations/duXdjShJlD4/walkthrough.md` are our own notes on 乌龙's (Wulong,
[@Wulong3D](https://www.youtube.com/@Wulong3D))
[[Blender] Original Character Modeling Process [Arcana]](https://www.youtube.com/watch?v=duXdjShJlD4) (14 h 33 min,
silent, recorded at 5 fps and played back at 6×); timestamps are marked `WL`. Only the workflow is described and
re-implemented in pure `bpy`; the character *Arcana* and the video are Wulong's, and nothing from the video or its
frames is included here.

`references/body-cage-topology.md` is our own notes on 2AM's ([@2amgoodnight](https://www.youtube.com/@2amgoodnight))
[Method Revealed! How to Make Beautiful 3D Bodies Like a Pro](https://www.youtube.com/watch?v=NO7a5AUef7U);
timestamps are marked `2AM`. The video studies HoYoverse gacha bodies; the notes generalise the method to any
character body. The cage helpers are our own `bpy` re-implementation, not the artist's file, and nothing from the
video is included here.

`references/creature-paleoart-route.md` and `annotations/GHAV51igy9c/walkthrough.md` are our own notes on AnotherDude's
([channel](https://www.youtube.com/channel/UCeRS_CGeOFRA4UXSdd4t7IA)) three *Tyrannosaurus rex* V7 timelapses:
[Blender | Tyrannosaurus Rex timelapse #1 (Basesculpt, Retopology, UVs)](https://www.youtube.com/watch?v=JFP8bHHUUo4),
[(SLOWED) Blender | Tyrannosaurus Rex timelapse #1 (Basesculpt, Retopology, UVs)](https://www.youtube.com/watch?v=W6IeDnLGFOo)
and [Blender/Substance Painter | Tyrannosaurus Rex timelapse #3 (Texturing, Rigging, Final Touches)](https://www.youtube.com/watch?v=GHAV51igy9c)
(timestamps marked `AD1`, `AD1S` and `AD3`; skeletal restoration reference of FMNH PR 2081 by
[Franoys](https://www.deviantart.com/franoys/art/Tyrannosaurus-rex-skeletal-diagram-FMNH-PR-2081-640670460)). Only the
workflow is described and re-implemented in pure `bpy`; the model and videos are AnotherDude's, and nothing from the
videos or their frames is included here.

Section 8 of `references/creature-paleoart-route.md` and `annotations/{7dKxq7KWQAs,dumnJ78SicI,VRjQHAowu6o}/walkthrough.md`
are our own visual study notes on DemNikoArt's
[How I animated a Monster - A Blender Breakdown](https://www.youtube.com/watch?v=7dKxq7KWQAs) (timestamps `DN`;
rigging & animation by [DemNikoArt](https://www.youtube.com/@DemNikoArt), ZBrush sculpt & Mari textures by
[@mrnunez3D](https://www.youtube.com/@mrnunez3D), EEVEE lighting by [@GlebAlexandrov](https://www.youtube.com/@GlebAlexandrov)),
Meta Dumplings' [Leviathan Test Rig](https://www.youtube.com/watch?v=dumnJ78SicI) (timestamps `MD`;
[channel](https://www.youtube.com/channel/UCWUkuFOX1jVrjoecpU98gFg)), and VFX Grace's
[Blender Creature Effects: The Complete Workflow - Tutorial Trailer](https://www.youtube.com/watch?v=VRjQHAowu6o)
(timestamps `VG`; [channel](https://www.youtube.com/channel/UCi1gfzh-ZIQjphg2Xkj_OLA)). Only the workflows are
described and re-implemented in pure `bpy`; nothing from the videos or their frames is included here.

`references/sculpt-brushes-guide.md` and `annotations/5-mNgCpEkCI/walkthrough.md` are our own visual study notes on
Grant Abbitt's ([Gabbitt](https://www.youtube.com/channel/UCZFUrFoqvqlN8seaAeEwjlw))
[Master Blender Sculpting: Every Brush Explained](https://www.youtube.com/watch?v=5-mNgCpEkCI) (timestamps `GA`). All
mouse-free helper blocks are our own `bpy`/numpy implementations; nothing from the video or its frames is included here.
