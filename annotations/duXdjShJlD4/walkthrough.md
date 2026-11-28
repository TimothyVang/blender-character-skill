# How Wulong made "Arcana": the 14.5-hour silent build in words

Video: [[Blender] Original Character Modeling Process [Arcana]](https://www.youtube.com/watch?v=duXdjShJlD4),
乌龙 (Wulong, [@Wulong3D](https://www.youtube.com/@Wulong3D)), Blender 4.4.0, 14 h 32 min 59 s across 55 dated
recording chapters (2026-07-14 to 2026-09-11), recorded at 5 fps and played back at 6× (~87 hours of real work),
no narration.

How this was written: every chapter was cut into ~1-minute sequences (`clip_sheets.py --silent --max 60`), producing
898 full-resolution 2×2 study sheets (~3,592 stamped 1080p frames). Every sheet was read in chronological order for
workspace, mode, active brush/tool, redo panel numbers, modifier stacks, outliner collections, status-bar counts,
UV tools, Ucupaint layer masks, Krita 2D round-trips, VRM skeleton/weights, and ARKit blendshapes. Values below come
from the screen; deduced transitions are marked inferred. The 907 time-indexed labels (789 seen, 118 inferred) sit
beside this file in `02-blockout.jsonl` through `rig-for-animation.jsonl`.

## The idea in one paragraph

Wulong builds an animatable cel-shaded anime / VRM character by combining fast clay blockout with clean Subdivision
cages, straightened strip UVs, mask-driven flat colour layers, and deform-only humanoid + secondary bone chains.
Soft anatomy (head and body) starts from Round Cubes shaped with Grab (strength 0.4) and is hand-retopologized under
`Mirror -> Subdivision -> Shrinkwrap`, with stocking and lingerie borders built directly into the body topology so
tight layers never clip. Hard graphic features (eyelashes, brows, iris rings, hair spikes, sailor uniform, knife-pleat
skirt, loafers, bows) are never sculpted in clay: they are built immediately as low-poly `Mirror + Subdivision +
Solidify` cages with Edge Crease on crisp folds, while hair locks start as bevelled NURBS paths (`BezierCircle`
profile, `Alt+S` radius, `Ctrl+T` tilt) converted to mesh ribbons and squared with Mio3 UV `Gridify` into vertical
columns. In EEVEE (`View Transform: Standard`, `Look: None`), every colour, shadow tier, highlight, rim light, AO, and
reflected tint is a separate Ucupaint `Solid Color` layer (`Mix` or `Multiply`) revealed through a painted 2048 black
image mask (Paint Hard, Paint Soft, Smear 0.6), supplemented by Krita 2D lace/zipper round-trips over exported UV
wires. Finally, a VRM Humanoid skeleton (`<= 4` weights per vertex via Handy Weight Edit, painted while joints are
bent) plus `Skirt`, `Hair`, tie, and cape bone chains and all 52 ARKit (`Perfect Sync`) facial shape keys prepare the
avatar for live tracking and animation.

## 1. Head, face cages, and body sculpt [WL 0:00:00 to 0:27:49] (ch. 1)

- **Scene start [0:00:07]:** Blender 4.4.0, Sculpting workspace, Solid grey matcap, no reference empties on screen,
  and an empty `Export` collection already created in the Outliner. Scale is large and unapplied (~15 m tall body;
  later scaled 0.1 at the object level).
- **Head blockout & sculpt [0:00:07 to 0:03:06]:** `Roundcube` (`Add > Mesh > Round Cube`, Radius 1.0, Division
  Method `Corners`, Arc `8`) shaped with **Grab** (Radius 215–355 px, Strength 0.400, X symmetry), **Crease Polish**
  (0.250) on the ear fold, **Clay Strips** (0.500) and **Inflate** (0.500) on nose and lips. Neck is a Cylinder; ear
  plates start as flat Circles with Solidify applied and joined into `Roundcube`. Eye whites (`Mesh`) are made with
  **Mask Extract** (`geometry_extract_solidify`, Simple, Thickness 0.01 m, Offset -1, Rim Fill) [0:00:52].
- **Eyes, lashes, and brows as low-poly cages [0:03:50 to 0:12:47]:** `Cube` in Edit Mode with Mirror (`Axis X`,
  `Mirror Object = Roundcube`, Merge 0.001 m) and `Subdivision` (Catmull-Clark 1/2). Extrudes upper lid band, spiky
  upper/lower lash tips, and eyebrow strip with tiny Connected Proportional Editing (0.006–0.112), holding sharp tips
  with **Vertex/Edge Crease 1.00**. Iris ring `Circle` (16 verts, Fill Nothing) gets the same Mirror setup.
- **Body blockout & sculpt [0:13:17 to 0:27:41]:** torso, thighs, shins, feet, upper arms, and forearms placed in an
  A-pose from mirrored Round Cubes around a hidden VRM `Armature` proportion guide [0:14:01]. Fingers are vertex
  chains with **Skin** (Branch Smoothing 0, Symmetry X, `Skin Resize` 1.467) + Subdivision on a cube palm [0:16:16].
  Body parts and hands are joined and voxel-remeshed into `Roundcube.001` [0:18:00, 0:21:58], breasts added as a
  separate mirrored Round Cube and blended with Clay Strips [0:20:29], and landmarks carved with **Draw Sharp**
  (0.500, clavicles/sternum) and **Crease Polish** (0.320, spine/navel/linea alba). Head (`Roundcube`) stays separate
  from body (`Roundcube.001`).

## 2. NURBS ribbon hair [WL 0:27:49 to 0:44:40] (ch. 2)

- **Curve setup [0:27:56 to 0:28:26]:** `Add > Curve > Bezier Circle` (`BezierCircle`..`.002`) for cross-sections;
  `Add > Curve > Path` (`NurbsPath`..`.003`, 3D, Resolution Preview 12, Twist `Minimum`, `Bevel Object =
  BezierCircle`, `Fill Caps` off, Taper Radius `Override`). Width shaped per point via **Alt+S** (`Shrink/Fatten`)
  and ribbon twist via **Ctrl+T** (`Tilt`), bent with Smooth Proportional Editing.
- **Build order [0:28:00 to 0:44:32]:** front bangs (`NurbsPath`) -> crown/ahoge/face-framing locks (`NurbsPath.001`,
  `.002`) -> thigh-length back hair fanned outward (`NurbsPath.003`) -> subdivided `Sphere` scalp cap with creased
  zigzag nape [0:41:04] and creased feather sideburn spikes [0:42:18]. Curves carry a `Subdivision` modifier.

## 3. Uniform, shoes, lingerie, and braid lattice [WL 0:44:40 to 2:07:10] (ch. 3–7)

- **Sailor top, collar, neckerchief, and pleated skirt [0:44:47 to 1:00:37]:** cropped top `Circle.001` extruded down
  from a neckline ring (Mirror Clipping, LoopTools `Relax`, Subdivision, Solidify 0.025 m). Sailor collar `Cube.001`
  (Mirror -> Solidify -0.036 m -> Subdivision), front insert `Plane`, tie knot/tails `Cube.002`–`.005`. Skirt
  `Circle.002` starts as a 16-vert Circle turned into a **zigzag star ring** [0:49:01], extruded down with creased
  pleat edges, Subdivision 1/2, Solidify 0.018 m (Offset -1), and fitted over the hips with **Sculpt Grab (0.4)**
  directly on the low-poly cage; body and cloth are both nudged with Grab to clear intersections.
- **Mask-extracted tight layers & loafers [1:01:27 to 1:24:42]:** stockings, bra, panties, and garter bands extracted
  via **Mask brush + Mask Extract** (`geometry_extract_solidify` -0.005 to -0.027 m); one thigh band retopologized
  with **Quad Remesher 1.4** (`Retopo_Mesh.004`), and thigh flesh inflated around the garter [1:19:45]. Loafers
  built in Bottom/Right Ortho (`Plane.001` sole, `Plane.002` upper with Edge Crease 0.848 moc-toe seam, `Plane.003`
  slotted penny strap, Solidify 0.017–0.024 m + Subdivision + Mirror X last). Garter straps are bevelled NURBS paths;
  figure-8 buckles (`Plane.004/.005`) use **Skin + Subdivision + dual Mirror** (`Mirror Object = Roundcube`).
- **Sash, braided cord net, hardware, and remodeled puff sleeve [1:24:49 to 2:07:02]:** back sash loop (`NurbsPath.007`)
  and shoulder bows (`Cube.006`). Repeating braid unit `Plane.006` (`Array` Fit Type = `Fit Curve` + `Curve` modifier
  + `Mirror Y` + `Subdivision`) duplicated across `NurbsPath.009`–`.019` to form a hanging braided cord lattice,
  adjusted per strand using **Face Sets from Edit Mode Selection + Grab (Auto-Masking: Face Sets)** [1:43:44].
  Zipper slider/tab (`Cube.008`, `Circle.006`) and 3-petal radial-Array flower hair clip (`Cube.011`, `Empty` rotated
  Z -120°) [1:52:36]. Puff sleeve first sculpted on `Circle.005` at **Multires 4** (82,432 faces), then rebuilt from
  scratch as a clean 352-vert low-poly fold cage (`Circle.008`) snapped to the sculpt and welded into `Circle.001`
  [1:55:15 to 2:07:02].

## 4. Head and body retopology, and hair mesh cleanup [WL 2:07:00 to 3:38:35] (ch. 7–11)

- **Head retopology (`Cube.012`) [2:07:46 to 2:18:05]:** `Mirror X (clip) -> Subdivision 1/2 -> Shrinkwrap (Nearest
  Surface Point, On Surface, Target Roundcube)` with `Project Individual Elements` snap. Loop order: eyes -> mouth ->
  nose bridge -> nasolabial/cheek -> jaw -> ear helix -> 32-vert neck ring -> cranium (~274 cage verts). Applies the
  stack (~1,978 verts), relaxes with Sculpt Grab, re-Shrinkwraps and applies, deletes half and re-adds Mirror X
  (final head: 2,048 verts / 4,056 tris; later 3,643 verts with inner mouth).
- **Body retopology (`Cube.014`) [2:19:41 to 3:09:08]:** same `Mirror + Shrinkwrap` onto `Roundcube.001`. Traces
  neck, clavicle, deltoid, breast rings, waist, navel, and **traces the underwear V and stocking-top band directly as
  topology loops** (`Bridge Edge Loops`), followed by knees, **Relax Slide** (strength 1.0) on shins, feet, 4-sided
  finger rings, and separate subdivided fingernail cards (`Plane.020`–`.024`).
- **Hair curve-to-mesh cleanup [3:10:28 to 3:38:35]:** hair curves (`NurbsPath`, `.001`, `.002`) are now mesh cages
  under Subdivision 1/2. Overlapping rows and stray vertices are cleaned with `Dissolve Edges` (`NurbsPath.002` drops
  1,845 -> 1,407 -> 1,096 verts), `Merge At Center`, `LoopTools Circle`, `Relax Slide` on the cap, and `Edge Crease 1.0`.

## 5. UV unwrapping and Gridify strip layout [WL 3:38:35 to 4:52:05] (ch. 12–15)

- **Tools & checker [3:44:11 to 4:51:57]:** UV Editing workspace with **Mio3 UV** (`Mio3CheckerMapModifier` at 2048,
  UV Stretching overlay on). Seams mirrored via `Select Mirror`; Subdivision `UV Smooth = Keep Corners`.
- **Straightened strips (`Gridify`) [3:49:06 to 4:35:01]:** every hair ribbon (`NurbsPath`..`.002`), collar border,
  cuff, waistband, stocking band, and garter strap is unwrapped and squared with **Mio3 Gridify** (`Standard`,
  Normalize off, Keep Aspect off) or `Align UVs` so each ribbon/trim becomes a straight vertical or horizontal
  rectangle in UV space.
- **Organic parts & manual packing [4:11:46 to 4:50:44]:** body (`Cube.014`), shirt (`Circle.001`), and loafers
  (`Plane.002`) unwrapped with **Minimum Stretch** (10 iterations, Correct Aspect, Margin 0); collar with `Conformal`.
  Multi-object Edit Mode (`Select Grouped > Collection`) packs shared atlases **by hand** using Proportional Editing
  moves/scales rather than `Pack Islands`. Scene sorted into `Hair`, `Face`, `Body`, `Cloth`, `Acc`, `Eye`, `Archive`,
  and `Export`.

## 6. Hand-painted anime cel textures with Ucupaint & Krita [WL 4:52:05 to 13:03:52] (ch. 16–47)

- **Display & layer architecture [4:52:12]:** EEVEE with **View Transform = Standard, Look = None** so painted hex
  values display unshifted; eye-shadow uses Ucupaint `Type: Emission`, clothes/body use Ucupaint layers (`Ucupaint
  2.3.4`). Every colour, shadow tier (`ShirtMainShadow`, `ShirtSecondShadow`, `ShirtBlueShadow`, `ShadowBlueTint`,
  `GreenShadowTrans`), highlight (`ShoeHiLight`), rim (`ShoeRimLight`), and AO (`ShoeAO`) is its own **Solid Color
  layer** (`Mix` or `Multiply`) with a **black 2048 Image Mask**, painted in white in split 2D Image Editor + 3D view.
- **Three-brush cel workflow:** **Paint Hard** (strength 1.0; `Stroke Method = Line` at 1–8 px along Gridified UV
  columns for crisp hair strands, collar stripes, sock ribs, and lingerie trims), **Paint Soft** (radii 15–500 px for
  root-to-tip gradients and blush), and **Smear** (strength 0.600, spacing 5% to pull highlights and fold shadows into
  tapered anime flame/claw points), plus Edit-Mode face-masked **Fill**.
- **Order of painting:**
  1. **Face & eyes [4:57:08 to 5:26:07]:** neck/chin Multiply shadow, painted mouth line, under-eye blush + diagonal
     blush hatching (5–33 px), pink nose mark, radial iris layers on `Circle` (`Dithered` alpha), `EyeShadow` emission
     strip (`Cube.015`), bang cast shadow on forehead, 3-layer lash gradients, ear & scalp.
  2. **Hair [5:26:37 to 6:50:39, 13:01:00]:** bangs (`NurbsPath`), crown/side locks (`.001`), back hair (`.002`), and
     scalp (`Sphere`): dark-blue-to-lavender base gradient, crown "angel ring" highlight band cut with gaps and
     smeared into spikes, skin-tone fade on bang tips over the eyes, Multiply cast shadows, and 3–6 px `Line` strand
     strokes on isolated Seam islands (`Select Linked > Delimit: Seam`).
  3. **Jacket, zipper, collar, and pleated skirt [6:50:39 to 8:52:46]:** 3D figure-8 zipper chain (`Cube.017/.018`,
     Mirror + Subdiv + Array 85) converted to a 2048 white-on-black mask in **Krita** (`zip.png`) and aligned to
     jacket UV strips; collar/cuff stripes painted with `Line`; multi-tier cel shadows (`MainShadow`, `SecondShadow`
     valley strips, `BlueShadow`, `ShadowBlueTint`, `GreenShadowTrans`, `AO`) smeared along sleeves and every skirt
     pleat.
  4. **Lingerie, lace cape, skin, loafers, braid net, tie, and hardware [8:52:46 to 13:00:53]:** flat honeycomb hex
     grid (`Cube.023`, 3 Arrays) + flower/leaf/crescent motif meshes (`Circle.009`–`.015`) + 3-lobe scallop helper
     mesh (`Circle.022`) built in Blender Top Ortho, stamped over exported UV layouts (`Lingerie.kra`, `AccUV.png`) in
     Krita for sheer floral lingerie on `Cube.014` and sleeve/cape tulle on `NurbsPath.008/.020`; warm Multiply skin
     shading + 1024 leg highlights + Krita/Line sock ribs; named lighting-role layers on loafers (`ShoeHiLight`,
     `ShoePurpleTint`, `ShoeGreenTint`, `ShoeAO`, `ShoeRimLight`); two-pass chevron strand marks copied in Krita +
     contact shadows across the braid lattice (`Plane.006`–`.016`); mint/blue tie gradients and white cross motif;
     "ARCANA" badge text, toon-metal clover clip, zipper pulls, and garter buckles.

## 7. VRM Humanoid rig, weight painting, and secondary chains [WL 13:03:52 to 14:07:51] (ch. 47–52)

- **VRM Humanoid skeleton [13:03:52 to 13:05:51]:** `VRM add-on > Add VRM Humanoid` (`Armature`, `Bone tall = 1.70`,
  Unity/VRM humanoid bone names `hips`, `spine`, `chest`, `neck`, `head`, `shoulder.L/R`, `upper_arm.L/R`,
  `lower_arm.L/R`, `hand.L/R`, 3-phalange fingers, `upper_leg.L/R`, `lower_leg.L/R`, `toes.L/R`, `breast.L/R`). Joints
  fitted in Right/Front Ortho with bone axes checked.
- **4-influence weight painting while bent [13:06:05 to 13:36:28]:** head `Cube.012` weighted 1.0 to `head` with typed
  N-panel neck-seam weights (`neck` ~0.89–0.91, `chest` ~0.004–0.008, `head` ~0.006–0.056). **Handy Weight Edit**
  enforces `VertexGroup Limit = 4`, `Remove Weight = 0.01`, `Increment = 0.10`. Body, jacket, collar, tie
  (`chest_tie_0..2`), ribbons (`ribbon_cloak_lower_*`, `cloak_tail_*`), and lace net are painted bone by bone
  (Strength 1.0 block -> 0.04–0.29 smooth, `Mirror Vertex Groups` on), rotating each joint in Local Z/X to test
  immediately; a sculpted `cloak_dummy` proxy assists back-cape gradients [13:32:12].
- **Skirt, hair, and hem bone chains [13:36:28 to 14:07:51]:** dedicated `Skirt` bone collection holds ~24 columns of
  4–5 bones (`skirt_0_0` .. `skirt_24_4`) around the pleats, weighted patch by patch with custom smooth falloff and
  1.0 hem loop assignments in Edit Mode, fading into `spine` at the waistband. `Hair` bone collection holds subdivided
  chains along bangs, side locks, and rear locks, weighted per isolated Seam island (`Select Linked > Seam`), followed
  by short jacket-hem/zipper bones.

## 8. ARKit 52 facial blendshapes [WL 14:07:51 to 14:32:59] (ch. 53–55)

- **Brows, eyes, and 3D lash blink [14:07:57 to 14:13:59]:** on `Cube.012` (3,643 verts), brow and eye shape keys are
  built at `Value = 1.0` (`Relative To: Basis`) with Connected Smooth Proportional Editing; during `eyeBlinkLeft/Right`,
  both the eyelid skin and the 3D eyelash blades/spikes are moved and rotated together so the closed eye has zero gaps.
- **Inner mouth on `Basis` mid-pass [14:15:00 to 14:17:10]:** when `jawOpen` exposes the mouth, Wulong switches back
  to `Basis`, extrudes the inner-mouth bag so every shape key inherits it, unwraps (`Angle Based`) onto the face
  atlas, and paints it dark red with Paint Hard (6 px).
- **Cheeks, jaw, stacked `mouthClose`, and L->R mirroring [14:14:05 to 14:32:59]:** Sculpt Grab (0.4) builds soft
  `cheekPuff`; `mouthClose` is sculpted **while `jawOpen = 1.0`** so it acts as a true ARKit lip-seal corrective over
  an open jaw [14:26:26]; asymmetric pairs (`mouthSmileLeft` -> `mouthSmileRight`, etc.) are mirrored via **New Shape
  From Mix + Mirror Shape Key** ("1887 vertices mirrored") [14:27:55]. Completes all 52 ARKit (`Perfect Sync`) keys
  through `tongueOut` and tests combinations in dual 3D viewports (`Export` collection ready; scene ends at 25
  objects, 75,578 verts, 147,212 tris).

## What the frames do not show

- Any work before `0:00:00` (initial Round Cube creation of `Roundcube` and any off-screen 2D concept art).
- Exact voxel remesh size when `Roundcube.001` and the hands were fused in chapter 1, and the exact curve-to-mesh
  click on the hair and sash ribbons.
- Internal Ucupaint node-tree wiring (the Shader Editor is never opened; Ucupaint manages the material tree from its
  N-panel), and exact hex values of most `Solid Color` layers.
- VRM Spring Bone collider/stiffness setup, IK/control rig setup, keyframes, final render, or the `.vrm` export click
  itself (the recording ends right after testing the 52nd ARKit blendshape `tongueOut`).
