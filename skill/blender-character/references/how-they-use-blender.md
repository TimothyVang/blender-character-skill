# How the artists drive Blender

The stage files say *what* each artist builds. This file says *how they use the program*: which mode, which
tool, which settings, which habits, read off their screens. Each section ends with the agent equivalent (you have
no mouse or hotkeys: every action is a `blender-live` tool call or `exec_python`).

Five sources:

| Artist | Route | Videos studied | How it was read |
|---|---|---|---|
| Kenny Praise | sculpt route (stages 01 to 11) | the 20-hour masterclass `qy-wwP-b9HY` | narration plus 1,253 frame labels |
| Nhij Quang | low-poly game route | `mlnR-Eyazh0` (1 h 15 min, no narration) | key-cast overlay, redo panels, status bar: 157 sheets, 366 labels |
| YanSculpts | speed-sculpt route | five videos: two 22-minute timelapses, three narrated Shorts | frames, his narration (Whisper), 252 labels |
| MRScapsule | anime clay (`anime-clay-planes.md`) | all 48 Shorts on `@MRScapsule` (23 min, music only), in ZBrush | stroke overlay, DynaMesh field, brush shelf, before/after forms: 100 frame grids, 285 labels |
| Wulong (`@Wulong3D`) | anime / VRM avatar route (`anime-vrm-route.md`) | `duXdjShJlD4` (14 h 33 min silent, 5 fps at 6×) | all 898 one-minute 2×2 sheets read in order: 907 labels |
| AnotherDude | creature / paleoart route (`creature-paleoart-route.md`) | `JFP8bHHUUo4` (16 min), slowed `W6IeDnLGFOo` (37 min), `GHAV51igy9c` (28 min), silent | all 87 one-minute 2×2 sheets + 1080p UI crops: 181 labels |

Kenny Praise's screen habits are already in each stage file under "How the artist works on screen". The other
four are here.

## Nhij Quang: box modelling in Edit Mode (low-poly game route)

**Set-up.** Blender 4.2.1, Layout workspace for all modelling. The concept sheet is in an Image Editor on the
left the whole time, and it is also set behind the model as two Image Empties (front and side, opacity 0.3,
depth Back). Units are metres.

**Views.** He switches between Front and Right Orthographic constantly. X-ray is on while tracing over the
reference and off to judge volume. He checks in Object Mode with Shade Smooth (Keep Sharp Edges).

**One half only.** Every object has a Mirror modifier (X, Clipping on, Merge 0.001 m), and Mirror Editing shows in
every redo panel. Clipping is switched off only to place a part off the centre line (the breast sphere, back
hair), then back on.

**The keys he uses, and what they do here:**

| Key (as shown on the key-cast overlay) | Operation | Agent equivalent |
|---|---|---|
| E | extrude (vertex, edge, region; often with S or G after) | `bmesh.ops.extrude_vert_indiv` / `extrude_edge_only` / `extrude_face_region` + `translate` |
| G, S, R (+ axis, + number) | move, scale, rotate; S Z 0 flattens | `bmesh.ops.translate` / `scale` / `rotate` |
| Ctrl R | loop cut, 1 cut, factor read in the panel | `bmesh.ops.subdivide_edges(edges=ring, cuts=1)` |
| F | fill a face between selected verts or edges | `bmesh.ops.contextual_create` |
| M | merge At Center (closes a sleeve end, a sole ring) | `bmesh.ops.pointmerge` |
| L | select linked, Delimit Normal or Seam | walk `link_faces` from a face |
| Alt-click, Shift-Alt-click | select an edge loop | walk the loop with bmesh |
| Ctrl-click | shortest path, extrude to cursor | — |
| K | knife a new edge across faces | `bmesh.ops.connect_verts` |
| J | connect a vertex pair (keeps quads) | `bmesh.ops.connect_verts` |
| V | rip (split strands) | `bmesh.ops.split_edges` |
| Shift D | duplicate a piece (belt loops, petals, strands) | `bmesh.ops.duplicate` |
| P | separate into a new object (waistband) | copy faces to a new mesh |
| Ctrl J | join (the hand into the mirrored body) | `bpy.ops.object.join` in an override, or merge meshes with bmesh |
| W | Shade Smooth, Keep Sharp Edges | `polygon.use_smooth` + sharp edges |
| Ctrl Z | undo, often 2 to 9 steps | save a `.blend` per part; there is no undo across tool calls |

**Two more tools he relies on.** Snapping set to **Face** lets new verts land on the body (the halter straps).
**Proportional editing** (Sharp or Root falloff, size about 0.18) moves a whole shoe or bends a long strand.

**Painting.** Texture Paint workspace, painted in the 2D Image Editor with the concept picture in a second Image
Editor. One brush, TexDraw at Blend Mix, strength 1.0, radius 1 to 170 px. The colours sit in a palette. His
recurring move: paint a soft blob, then move or scale the UV island onto it in UV Editing (Straighten X, Align
Horizontally). Agent equivalent: `project_paint` from reference pictures, or numpy writes into the image pixels
per UV island (`09-shading-texturing.md`, low-poly section).

## YanSculpts: separate spheres in Sculpt Mode (speed-sculpt route)

**Set-up.** He sculpts straight on a pen display. At least the Black-and-White timelapse and the Shorts are
filmed with a camera pointed at it, so small header text is often unreadable. He stays in Sculpt Mode almost the whole time, switching objects from the outliner or by
clicking. Edit Mode is used only for flat strips (brows, lashes) and an iris inset.

**Brushes and settings** (read from the header, where legible):

| Brush | Strength | What he uses it for | Agent equivalent |
|---|---|---|---|
| **Grab** | **0.45** (Black and White), **0.60** (Summer); radius about 40 px up to 500 px | in most frames: silhouettes, moving whole parts and hair locks, the face | `sculpt_strokes` brush `grab` (moves by (last − first) × strength) |
| Draw | 0.28 to 0.50, about 19 to 43 px | carving nostrils, lips, ears, clavicles | `draw` (subtract to carve) |
| Clay Strips | 0.44 | lids, nose, cheeks, lips | `clay_strips` |
| Crease Polish | 0.25, about 33 to 98 px | lid and lip lines, ear, folds, neck lines | `crease` |
| Snake Hook | 1.0 | each hair lock, shoulders | `snake_hook` |
| Inflate/Deflate | 0.5 | thicken locks, the ear | `inflate` |
| Mask | 1.0 | mark where clothes go | `sculpt_mask` |
| Paint Soft / Paint Soft Pressure (Blend Mix) | 1.0 for fills, lower for blush; radius 69 to 401 px | colour on the sculpt | `exec_python` colour attribute (`speed_sculpt.code_paint`) |

He uses no Smooth brush in Summer: the forms stay faceted right into painting.

**Objects, not one mesh.**
- Add > Mesh > UV Sphere (picked from the add menu, "Add UV Sphere" in the redo panel) for every part. The outliner
  climbs to `Sphere.040`, and nothing is joined.
- One remesh on the head early (Summer, 00:00:25); the Dyntopo and Remesh menus are otherwise never opened.
- Hair strands carry Subdivision modifiers, so the base stays low-poly.
- Hide and unhide: he hides the top to sculpt the body underneath.

**Modifiers instead of sculpt symmetry.** The ear has a Mirror modifier whose *mirror object is the head*. The head
has Subdivision + Mirror. Brow and lash planes have **Subdivision + Mirror + Shrinkwrap (target: head) + Solidify**.
Clothes have Mirror (X, Clipping, Merge 0.001 m).

**Clothes.** He paints a Mask on the torso, then uses Mask Extract: a new `Mesh.001` appears with a
`geometry_extract_solidify` modifier. Agent equivalent: `sculpt_mask(op="box")` + `speed_sculpt.code_extract_masked`.

**Colour.**
- **Paint in Sculpt Mode:** colour attributes, not Vertex Paint or Texture Paint mode. The colour is picked from
  the wheel.
- **Order:** a base colour on each part, then blocks, then edges. In Summer: hair purple, top olive, skin pale
  pink, then lips coral, blush, iris.
- **Ink:** **Grease Pencil** in Draw Mode, brush Ink Pen, colour Black, placement **Surface**, Stroke & Fill. The
  Grease Pencil objects have Mirror (object: head) and **Opacity** modifiers, and he lowers the opacity. White
  strokes make hair highlights.
- **Order in Black and White:** ink first, then soft painted values, then last ink touches.

**Presenting.**
- Viewport only, with Scene Lights and Scene World on, and the World background edited.
- Up to six lights in a `LIGHTS` collection: mostly Suns (Strength and Angle edited), one Area (Square). Warm peach,
  orange and red-orange, placed for rims.
- The black-and-white look is a material: `skin.001` has two Principled BSDFs mixed through a Color Ramp.
- He goes back to the face after lighting.
- Agent equivalent: `speed_sculpt.code_toon_material` and `code_rim_lights`, then `viewport_capture`.

**Order in the narrated Shorts** (his own words, condensed):
1. "Start with a sphere, pull down his face."
2. Carve the sockets, nose, mouth; pull the ears out.
3. Place the eyes, then sculpt the lids.
4. "Duplicate his head for his neck, duplicate his neck for his torso."
5. Arms from a duplicated part, inflated and placed.
6. Paint the base colour per part, then the eyes, then refine the edges.
7. Sketch emblems and webs rough first, then refine.
8. "Continue refining till satisfied", add lights.

## MRScapsule: planes in ZBrush (anime clay)

**Set-up.**
- ZBrush with a Spanish UI ("Resolución", "Intensidad Z", "Pre-procesar Actual") on an XP-Pen display, filmed
  with a phone.
- The 2D concept, or his own pose drawing in Clip Studio, sits on a second monitor
  [MRS kXZh6oOuNXQ 0:01], [MRS pelkVBXpjmk 0:01].
- A few Shorts are screen recordings with readable values (`mtQMrrS3EpY`, `whL56jhQImY`).

**Brush palette** (read at [MRS ljcO0KMf0z4 0:28] and [MRS gNWARadhjOo 0:29]):

| His brush or tool | What he uses it for | Agent equivalent |
|---|---|---|
| Slice / Trim / Clip curve ("SLICE Angle=…" overlay) | cutting a sphere into head planes, brow and mouth steps | `slice_flat` (02) / `anime_head_planes` |
| DynaMesh, resolution raised by stage (64 → 368 → 1296 read) | even faces after each cut; more resolution only for finer work | `sculpt_remesh`, `h/90` → `h/220`; never coarser than `h/90` in Blender |
| Move, very large (size 206, Intensidad Z 51 read) | the nose wedge, silhouettes | `grab`; for a pointed nose a fused `nose_wedge` block |
| Smooth | rounding the plane breaks after a remesh | `smooth` strokes (not `sculpt_relax`, which keeps corners) |
| Dam_Standard / ZSub strokes (Intensidad Z 14 to 50 read), LazyMouse | lid lines, iris rings, lock grooves, hatching | `crease` (`"subtract": true` for a ridge) |
| ClayBuildup, ClayTubes, hPolish | muscle bulges, fold ridges, flat planes | `clay_strips`; `flatten` / `slice_flat` |
| Inflat, SnakeHook | thickening; torn-hem points | `inflate`, `snake_hook` |
| MaskPen / MaskLasso + Gizmo | moving or rotating a finished ear, mouth, hand or lock | `sculpt_mask` + `exec_python` transform of the masked verts; or separate objects |
| ZModeler, polygroups | low-poly hair strips, clothing shells, chokers, swords | `bmesh` in `exec_python` (`hair_lock`, box-modelled shells) |

**Habits.**
- He changes the resolution far more often than he changes brushes: cut coarse, then refine.
- Parts that might move (ears, locks, accessories, clothes) stay separate pieces until late.
- He orbits under the chin and behind the head in almost every Short.
- He finishes the face bald and zooms out to the whole bust after each detail pass.


## Wulong (`@Wulong3D`): Sculpt-workspace cages, Ucupaint masks and VRM/ARKit (anime / VRM route)

**Set-up.** Blender 4.4.0, Solid grey matcap during modelling (`View Transform: Standard`, `Look: None` once painting
starts), no viewport reference empties on screen, and an empty `Export` collection created at minute zero
[WL 0:00:07, 4:52:12]. Almost all Sculpt *and* Edit Mode modelling happens inside the **Sculpting** workspace via the
`Ctrl+Tab` mode pie, `Numpad /` Local View, and Front/Right/Back/Bottom Orthographic views. Default object names
(`Roundcube`, `Cube.012`, `Cube.014`, `Circle.001`, `NurbsPath.002`) are never renamed; top-level collections (`Hair`,
`Face`, `Body`, `Cloth`, `Acc`, `Eye`, `Archive`, `Export`) carry the structure [WL 4:22:36].

**Tools, modifiers and add-ons on screen, and their agent equivalents:**

| What Wulong uses | Settings read on screen | Agent equivalent (`anime-vrm-route.md`) |
|---|---|---|
| `Add > Mesh > Round Cube` (`Extra Objects`) | Radius 1.0, Division `Corners`, Arc `8` [WL 0:13:17] | `round_cube(name, radius, cuts=8)` (pure `bmesh`, all quads) |
| Sculpt `Grab` on clay *and* low-poly cages | Strength **0.400**, radius 100–539 px; `Face Sets` auto-masking on crossing cords [WL 0:00:07, 1:43:44] | `sculpt_strokes(brush="grab", strength=0.4)` |
| `Clay Strips` / `Draw Sharp` / `Crease Polish` / `Inflate` | 0.500 / 0.500 / 0.250–0.320 / 0.500 (flesh squeeze under garters [WL 1:19:45]) | `clay_strips`, `crease`, `inflate` |
| Low-poly cages (`Cube`, `Circle.001`, `Circle.002`) | `Mirror X` (`Mirror Object = Roundcube`, `Merge 0.001`) -> `Subdivision 1/2` (`UV Smooth: Keep Corners`) -> `Solidify` (`Simple`, `Offset -1`, `Rim Fill`) + `Edge Crease 0.85–1.0` | `lash_cage`, `pleated_skirt_cage`, `bmesh` crease layers |
| Bevelled 3D NURBS hair & straps | `Path` (3D, Res 12, Twist `Minimum`, `Fill Caps` off) + `BezierCircle` profile, `Alt+S` radius, `Ctrl+T` tilt -> converted to mesh [WL 0:28:11, 3:10:28] | `nurbs_ribbon_to_strip_mesh` |
| Hardware & cord lattices | `Skin` (`Branch Smoothing 0`) + `Subdivision` for fingers/buckles; `Array (Fit Curve)` + `Curve` for braids; radial `Array` (`Empty` `-120°`) [WL 0:16:16, 1:37:04, 1:52:36] | `exec_python` modifier stacks |
| Retopo cages (`Cube.012`, `Cube.014`) | `Mirror -> Subdivision 1/2 -> Shrinkwrap (Nearest Surface Point, On Surface)`, baked at Subdiv 1; stocking/lingerie loops built into `Cube.014` [WL 2:07:46, 2:47:18] | `bmesh` + Shrinkwrap bake; tight layers painted on body |
| **Mio3 UV** (`Gridify`, `Align UVs`, `Checker 2048`) | Squares hair ribbons, cuffs, collar trims, straps into straight columns; `Minimum Stretch` (10 iter) on body/shoes; hand-packed 2048 atlases [WL 3:50:05, 4:11:46] | `gridify_quad_strip` + `bpy.ops.uv.unwrap(method='MINIMUM_STRETCH')` |
| **Ucupaint 2.3.4** + **Krita** 2048 masks | One `Solid Color` (`Mix` or `Multiply`) + black 2048 `Image` mask per lighting role; `Paint Hard` (`Line` 1–8 px on Gridified strips), `Paint Soft`, `Smear` (**0.600**, spacing 5%); Krita stamps hex tulle, motifs & zipper chains over UV wires [WL 4:57:37, 6:52:30, 8:57:21] | `build_mask_layer_material` + numpy/PIL 2048 mask rasterization |
| **VRM** (`Add VRM Humanoid`) + **Handy Weight Edit** | 54 humanoid bones (incl. `breast.L/R`) + `Skirt` (`skirt_<col>_<row>`) & `Hair` chains; `Limit = 4`, `Remove = 0.01`; painted while rotating joints in Local Z/X; `cloak_dummy` proxy [WL 13:03:52, 13:08:26, 13:39:24] | `vrm_humanoid_armature`, `add_secondary_chain`, `limit_and_normalize_weights` |
| **ARKit 52 (`Perfect Sync`)** shape keys | Modelled at `1.0` (`Connected` Smooth Proportional); `Basis` mouth bag; 3D lashes moved inside `eyeBlink*`; `mouthClose` sculpted with `jawOpen = 1.0`; `New Shape From Mix + Mirror Shape Key` [WL 14:07:57–14:32:51] | `ensure_arkit_keys`, `mirror_shape_key_from_mix`, `add_stacked_corrective_key` |

## 2AM (`@2amgoodnight`): low-poly cage, Grab under Subdivision, relax passes (body cage, any body)

**Set-up.** Blender 4.x with two add-ons in the Edit tab of the N-panel: **Auto Mirror** (X, Negative, Cut and
Mirror, Use Clip) and **LoopTools**. A key-cast overlay is on, and the viewport statistics overlay stays on the whole
time, so the face count is always visible. Every checkpoint is a new object in the outliner (`Step 001 | Pelvis Box`,
`Step 002 | Subdiv Mod, Torso`, ... `5. Apply Subdiv + Body Detail`, `6. Legs & Arms`), and the earlier ones are
hidden. Front and side reference images sit beside the mesh `[2AM 01:44, 20:44]`.

**Tools on screen, and their agent equivalents:**

| What 2AM uses | Settings read on screen | Agent equivalent (`body-cage-topology.md`) |
|---|---|---|
| Mirror modifier from Auto Mirror | X, Clipping on, Merge 0.001 m; Clipping off only while extruding the breast from a loop touching the centre `[2AM 02:12, 11:26]` | `ob.modifiers.new("Mirror", "MIRROR")`, `use_clip=True` |
| `Ctrl+R` Loop Cut | 4 cuts on the torso, 1 elsewhere; Smoothness 0, Falloff Inverse Square, Correct UVs `[2AM 08:00, 20:44]` | `extrude_rings` (a ring per contour) or `bmesh.ops.subdivide_edgering` |
| `F` + split edge + `F` | The fill that turns a 7-vertex half ring into the 5-vertex neck, caps the shoulder, and closes the breast radially `[2AM 08:18, 09:55, 11:43]` | `bm.faces.new` quads as in `body_cage` |
| Delete one vertex | Opens the 8-vertex shoulder socket and breast loops `[2AM 08:56, 11:17]` | `bmesh.ops.delete(bm, geom=[v], context="VERTS")` |
| LoopTools Circle / Relax | Circle: Best Fit, Flatten, Regular. Relax: Cubic, 1 iteration, Regular, repeated 10–18× on a hidden-around region (`Shift+H`) `[2AM 05:09, 16:07, 21:56]` | `circle_loop`, `relax_region` |
| Sculpt `Grab` (Pose brush for limb angles) | Strength **0.400**, radius 63–225 px; small radius near the seam `[2AM 06:51, 21:24]` | `sculpt_strokes(brush="grab", strength=0.4)` |
| Subdivision Surface | Catmull-Clark, 1 / 2, Optimal Display, under Mirror; applied once, top to bottom `[2AM 06:51, 13:19]` | `apply_stack_and_remirror` |
| Knife `K`, Dissolve Vertices, `M > At Center`, Mark Sharp | Stage 4 topology edits `[2AM 14:06-19:31]` | `connect_verts`, `dissolve_verts`, `pointmerge`, `edge.smooth = False` |
| Proportional editing `O` | Linear, Connected Only, size 0.29–0.62 m (scroll wheel); rotate −3° for pelvic tilt `[2AM 20:44, 25:03]` | `proportional_transform` |
| `Ctrl+J` + Bridge Edge Loops | Wrist rings 12 + 12 vertices `[2AM 23:00]` | `bridge_matching_loops` |

**Habits.**
- **Phased modelling.** He shapes at the lowest density that can hold the shape, and adds loops only for a contour
  he is about to shape.
- **Big changes are select-and-scale** while the cage is small (Scale Z 0.938 on the torso), and **proportional
  editing** once it is dense, so the topology stays clean.
- **Every view.** He orbits to front, side, **top and bottom**, so one view does not bias the shape.
- **Isolate before relaxing.** `Shift+H`, relax each region across and along, then `Alt+H`.
- **Triangles are tolerated** where little bends. N-gons are not.
- **He admits mistakes on screen** ("retention baiting with bad topo") and fixes them a few minutes later
  `[2AM 17:45, 19:15]`. Reading `topology_report` after every pass catches the same detours.

## AnotherDude: skeletal blueprints, 4-UDIM Curvature/SSS, custom creature IK and Hair Curves fuzz (creature / paleoart route)

**Set-up.** Blender 5.1.2 (Layout, Sculpting, UV Editing, Shading, RetopoFlow header installed) paired with Substance
Painter 7.1.0 for 4-tile UDIM painting `[AD1S 00:07]`, `[AD3 00:06, 01:55]`. Built at true 1:1 zoological scale
(`1.9 m × 12.5 m × 4.1 m`) over perpendicular lateral and dorsal skeletal Image Empties (`FMNH PR 2081 "Sue"`) plus a
2D soft-tissue profile drawing. Retopo cages are shaded vivid red over the grey `10.46M`-vertex sculpt target
(`Cube.006`) so un-retopologized regions show through immediately `[AD1S 19:52]`.

**Tools, modifiers and constraints on screen, and their agent equivalents:**

| What AnotherDude uses | Settings read on screen | Agent equivalent (`creature-paleoart-route.md`) |
|---|---|---|
| Orthogonal skeletal Image Empties + pre-UV'd teeth | `Empty` (`Image`, `Size 2 m`), `Rex_Teeth` (`1,987` verts, `Mirror X + Subdiv 2`, longitudinal half-shell UVs on `Uv512`) `[AD1S 00:07, 00:37, 34:35]` | `skeletal_ref_planes`, `uv_tooth_arcade` |
| Sculpt `Grab` / `Crease Polish` / `Clay Strips` | `Grab` **0.400** (`214 px`), `Crease Polish` **0.250** (`Subtract`, `108–244 px`); voxel sizes `0.01 -> 0.0025 -> 0.002 m` (`Preserve Volume` on, `Dyntopo` off) `[AD1 02:19]`, `[AD1S 03:50, 06:18, 17:09]` | `sculpt_strokes`, `sculpt_remesh` |
| Paired `Draw Sharp` + `Draw` wrinkle pass | `Draw Sharp` (`Subtract`, **0.500**, `62–188 px`) for V-troughs + `Draw` (`Add`, **0.500**, `44–46 px`) for convex bolsters between troughs `[AD1S 16:56–17:40]` | `crease_and_bolster_folds` |
| Head & body retopo cages (`Rex_Retop`, `.001`) | Head: `Mirror X` (`Clipping`, `Merge 0.001 m`) + `Shrinkwrap` (`Nearest Surface Point`, `On Surface`). Body inserts `Subdivision 1/2` *before* `Shrinkwrap`; ~19.5k–19.7k quads `[AD1S 19:52, 28:36, 34:35]` | `bmesh` 4-rim strips + `Mirror -> Subdiv -> Shrinkwrap` |
| `Minimum Stretch` UVs -> 4 UDIM tiles (`1001–1004`) | `Unwrap > Minimum Stretch` (`10` iter, `Scaled Margin 0.016`), `Uv4K` (`4096`) / `Uv1k` / `Uv512` grids -> `Rex_Body` 4 UDIMs + `Rex_Sharp` 1 UDIM `[AD1 14:45]`, `[AD3 00:06]` | `assign_longitudinal_udims` + `bpy.ops.uv.unwrap(method='MINIMUM_STRETCH')` |
| Substance Curvature masks + Blender `Random Walk` SSS | Baked Normal + Curvature (`Levels 0.468`), Tri-planar `Grunge Dirt` (`Scale 7.58`), `Random Walk` SSS (`Scale 0.1 m`, `Radius 1.0, 0.2, 0.1`), `Rex_Sharp` UV `Displace` (`0.025`) `[AD3 00:47, 02:36, 05:19, 07:21]` | `build_creature_udim_sss_material` |
| 5-part eye + `Rex_EyeWet` meniscus | `Rex_Cornea` (`Dithered`, `Raytraced Transmission`, `IOR 1.376`), `Rex_NictMem` (`Shrinkwrap Outside Surface 0.001 m + Solidify 0.0009 m`), `Rex_EyeWet` (`Subdiv` + **dual Shrinkwrap** `WrapBody` / `WrapEye` + `Solidify 0.001 m`) `[AD3 05:32, 07:35, 07:48]` | `reptile_eye_assembly` |
| 253-bone custom creature rig (`Rex_Armature`) | `Foot_L` **3-bone IK** (`500` iter, `Stretch`); **additive Local `Copy Rotation`** spine/tail (`Influence 0.25`); **Y-scale `Action`** digit curl (`FingersToes_Rig_Action`); `Stretch To` muscles; driven `ShinFix` / `ElbowFix` / `Jaw*Fix`; `Big_Ctrl` switches `[AD3 11:22–26:22]` | `theropod_creature_rig` |
| Geometry Nodes Hair Curves (`Rex_Fur`) | `Fuzz` vertex group + `Set Hair Curve Profile` (`0.001–0.002 m`) + `Trim` + `Interpolate` (`Density 5000–10000`, `Guides 4`) + `Noise` + `Frizz` + `Surface Deform`; UDIM BaseColor × `0.5` -> `Principled Hair BSDF` (`Chiang`, `Direct Coloring`) `[AD3 26:22–27:35]` | `attach_creature_fuzz` |

**Habits.**
- **Check every wrinkle pass from full-body profile.** He zooms right out after carving joint folds so local creases
  never break the 12.5 m silhouette `[AD1S 17:47, 19:40]`.
- **Round-trip textures into Cycles early.** He exports rough UDIMs into Blender after the first oral/base pass and
  checks `Random Walk` SSS against a strong rear Point light `[AD3 01:55, 06:40]`.
- **One control per biological synergy.** Tail sweep (`Tail_Ctrl_0`), digit curl (`Y Scale` on `*_Ctrl`), pupil
  dilation (`Eye_Contract` / `Eye_Expand`), and collection visibility (`Big_Ctrl`) are collapsed onto single controls.


## Grant Abbitt (`5-mNgCpEkCI`): Blender 4.3.1 Brush Asset Shelf, Multires open cuffs & cloth fold presets

**Set-up.** Blender 4.3.1, Sculpting workspace with the expanded four-row **Brush Asset Shelf** (`All | General | Add &
Subtract | Paint | Simulation`), brush names visible, Statistics overlay toggled on when checking remesh density (`2,046`
coarse vs `279k–485k` fine faces `[GA 00:51, 02:49, 03:16]`). Starts on an `Icosphere` (`Subdivisions 6`, `20,480` faces)
for solid clay and an uncapped loop-cut `Cylinder` + `Multires` (`Level 5`, `327,680` faces) for open-boundary cloth
`[GA 41:41–42:07]`.

| What Grant uses on screen | Settings read on screen | Agent equivalent (`sculpt-brushes-guide.md`) |
|---|---|---|
| `Crease Polish` / `Crease Sharp` / `Draw Sharp` | `0.250` (`Pinch 0.5`) / `0.600` (`Pinch 0.8`) / `0.500` (no pinch, `Ctrl` gill ribs) `[GA 08:27–10:50]` | `sculpt_strokes(brush="crease")` / `crease_and_bolster_folds` |
| `Flatten` / `Scrape/Fill` / `Fill/Deepen` / `Plateau` / `Scrape Multiplane` | `0.500–0.700`; `Scrape Multiplane` `Dynamic Mode` on `[GA 14:44–18:16]` | `planar_scrape_fill`, `multiplane_scrape` |
| `Grab` / `Elastic Grab` / `Grab 2D` / `Grab Silhouette` | `Grab` `0.400`; `Elastic` `0.500` (`Volume Preservation 0.4`); `Grab Silhouette` on `[GA 20:02–25:04]` | `sculpt_strokes(brush="grab")`, `ortho_slab_grab`, `silhouette_grab` |
| `Pinch/Magnify` + `Relax Pinch` / `Relax Slide` | `Pinch` `0.500` (re-pinch after `Ctrl+R` remesh); `Relax` `1.000` (`Shift` does not smooth) `[GA 25:32–28:33]` | `tangential_slide_relax` |
| `Face Set Paint` + `Pose` (`Rotation Origins = Face Sets`, `IK Segments 1->2`) | `Pose` `210 px`, `0.500`, `Pose Origin Offset 0.35`, `Smooth Iterations 4` `[GA 29:19–30:18]` | `assign_anatomical_face_sets`, `face_set_pose_bend` |
| `Multires 5` + `Bend` / `Twist Boundary Cloth` & `Cloth` presets | `202 px`, `0.500`, `Cloth Simulation`, `Boundary Falloff: Constant`; `Inflate Cloth` `0.300` (`25.8k` vs `349k` faces) `[GA 36:05–43:36]` | `open_cuff_multires_setup`, `boundary_cuff_deform`, `cloth_tension_fan`, `cloth_pinch_seam`, `tufted_button_dimple` |

## DemNikoArt, Meta Dumplings & VFX Grace (`7dKxq7KWQAs`, `dumnJ78SicI`, `VRjQHAowu6o`): monster rigs, saliva, swimming & mammal CFX

| Source & setup | Key visual screen setups | Agent equivalent (`creature-paleoart-route.md` §8) |
|---|---|---|
| **DemNikoArt** (`Blender 4.5.3 LTS`, 60 fps, `163k` verts `[DN]`) | `6 -> 21` head bones (`Display As: Stick`) with hull-support children for `Automatic Weights` `[DN 00:39–01:03]`; 4-bone S-buckling `Tongue` IK + 2-bone cheek-flap IK replacing 60 fps `Wiggle 2` `[DN 01:15–02:12]`; `2×2×2` jaw-hooked saliva `Lattice` + phase-offset `Noise` (`Scale 4.0 / 4.745`, `Offset 0 / -24.473`, `Start 294, End 373, Out 20`) + hidden `Spit emitter` `[DN 02:31–03:25]`; `Scale 50, Strength 0.05` idle Quaternion `Noise` + `Scale 5` roar `Noise.001` + 8-frame-offset neck shake + saccadic eye leads + `light_eyes_*` `Light Linking` `[DN 04:05–05:10]` | `add_volume_support_bones`, `add_stretchy_tongue_and_flap_ik`, `build_hooked_saliva_rig`, `layer_creature_life_and_shake` |
| **Meta Dumplings** (`Blender 4.5.3`, 60 fps, silent `[MD]`) | `LEVI` armature + `15+` separate `Lev*` armor/fin/spine sub-meshes; single head control `Bone` (`Follow Path` muted during freehand `Front Orthographic` `G` Grab up to `2.93 m`) with full-body trajectory trailing and banking pectoral flippers `[MD 00:00–00:56]` | `serpentine_leviathan_rig`, `bake_serpentine_follow_leader`, `bind_rigid_osteoderms` |
| **VFX Grace** (music-only wolf breakdown `[VG]`) | Anatomical Sculpt `Face Sets` + `Grab` `0.400` (`Grab Silhouette`) `[VG 00:38]`; `Multires` Level `5` wet nose papillae `[VG 00:40]`; internal `Stretch To` muscles + axilla/stifle fascia skin-slide bridges + 2D facial picker `[VG 00:27–00:45]`; Grease Pencil flow guides + multi-zone `Hair_Head_A..G` / `Hair_Neck_A..B` / `Hair_Leg_A..D` coats (`Deflect Emitter 0.1 m`) `[VG 00:19–00:47]` | `assign_anatomical_face_sets`, `add_fascia_web_and_zone_groom` |
## What carries over to an agent

- Brush *strengths* from the videos are used as given in `scripts/speed_sculpt.py`. Brush *radii* in px depend on
  the screen and zoom: convert to world units from the part's size (the scripts use fractions of the head height).
- Where an artist relies on undo, save a numbered `.blend` before each part instead.
- Every "looks right" moment in the videos is an orbit and a look. Do the same with `viewport_capture` from front,
  side and 3/4, and the likeness tools, after each part.
