# Creature and monster route: any non-humanoid animal, beast or monster

Sources studied visually frame-by-frame across six uploads (all 127 study sheets + 1080p UI crops watched):
- **AnotherDude #1 (70× speed, 15 min 52 s, Blender 5.1.2):** [Blender | Tyrannosaurus Rex timelapse #1 (Basesculpt, Retopology, UVs)](https://www.youtube.com/watch?v=JFP8bHHUUo4) — timestamps `[AD1 mm:ss]`, labels in `annotations/JFP8bHHUUo4/`.
- **AnotherDude #1 Slowed (30× speed, 37 min 01 s):** [(SLOWED) Blender | Tyrannosaurus Rex timelapse #1 (Basesculpt, Retopology, UVs)](https://www.youtube.com/watch?v=W6IeDnLGFOo) — timestamps `[AD1S mm:ss]`, labels in `annotations/W6IeDnLGFOo/`.
- **AnotherDude #3 (27 min 54 s, Blender 5.1.2 + Substance Painter 7.1.0):** [Blender/Substance Painter | Tyrannosaurus Rex timelapse #3 (Texturing, Rigging, Final Touches)](https://www.youtube.com/watch?v=GHAV51igy9c) — timestamps `[AD3 mm:ss]`, labels and walkthrough in `annotations/GHAV51igy9c/`. Channel: [AnotherDude](https://www.youtube.com/channel/UCeRS_CGeOFRA4UXSdd4t7IA); skeletal reference FMNH PR 2081 (*"Sue"*, Brochu 2003) by [Franoys](https://www.deviantart.com/franoys/art/Tyrannosaurus-rex-skeletal-diagram-FMNH-PR-2081-640670460).
- **DemNikoArt (6 min 34 s, 60 fps, Blender 4.5.3 LTS):** [How I animated a Monster - A Blender Breakdown](https://www.youtube.com/watch?v=7dKxq7KWQAs) (rigging & animation by [DemNikoArt](https://www.youtube.com/@DemNikoArt), ZBrush sculpt & Mari textures by [@mrnunez3D](https://www.youtube.com/@mrnunez3D), EEVEE lighting by [@GlebAlexandrov](https://www.youtube.com/@GlebAlexandrov)) — timestamps `[DN mm:ss]`, labels and walkthrough in `annotations/7dKxq7KWQAs/`.
- **Meta Dumplings (57 s, 60 fps, silent, Blender 4.5.3):** [Leviathan Test Rig](https://www.youtube.com/watch?v=dumnJ78SicI) ([channel](https://www.youtube.com/channel/UCWUkuFOX1jVrjoecpU98gFg)) — timestamps `[MD mm:ss]`, labels and walkthrough in `annotations/dumnJ78SicI/`.
- **VFX Grace (60 s, music only):** [Blender Creature Effects: The Complete Workflow - Tutorial Trailer](https://www.youtube.com/watch?v=VRjQHAowu6o) ([channel](https://www.youtube.com/channel/UCi1gfzh-ZIQjphg2Xkj_OLA)) — timestamps `[VG mm:ss]`, labels and walkthrough in `annotations/VRjQHAowu6o/`.

**Every technique below solves a general creature problem** across quadrupeds (wolves, big cats, ungulates), reptiles and dinosaurs, aquatic leviathans, dragons, arachnids, insects, aliens, and kaiju—and individual modules (pre-UV'd teeth/claws, `Draw Sharp + Draw` skin folds, the dual-Shrinkwrap `EyeWet` tear meniscus, hull-support bones for bulky heads, hooked-lattice stretchy saliva, fascia bridges, multi-zone fur coats, and two-tier F-curve `Noise` life) plug straight into humanoid monsters too.

| What differs | Sculpt route (human default) | Anime / VRM route (`WL`) | **Creature & monster route (`AD`, this file)** |
|---|---|---|---|
| Scale & reference | ~1.7 m standing human A-pose | Stylized human proportions | **True 1:1 zoological scale** (real metres so SSS & fur radii work), aligned to orthogonal **lateral + dorsal anatomy/osteology diagrams** |
| Repeating hard parts | One `Mouth` object added at stage 06 | Smooth rest mouth; inner bag for `jawOpen` | **Unwrap one unit first** (tooth, fang, claw, spine, mandible), then populate rows under `Mirror + Subdiv` + UV `Displace` |
| Skin folds & surface relief | Muscle sculpt -> simple normal bake | Smooth cel-shaded cages, zero sculpt folds | **High-density voxel sculpt** (`0.0025 m`) pairing **`Draw Sharp` (`Subtract`) troughs + `Draw` (`Add`) bolsters**, baked to **Normal + Curvature + Height** |
| Retopology (`~20k` quads) | Humanoid face loops + cylindrical limbs | ~2k head + ~2k body cages | **Orifice rims first** (nostril tube, orbit, deep oral/throat bag, jaw hinge) -> neck, torso limb sockets, tail & branching digits |
| UVs, shading & eyes | Single 0–1 UV map per piece, eyeballs + lids | Straightened `Gridify` strips, flat masks | **Longitudinal UDIMs (`1001–1004+`)**, Curvature-masked crevices, **`Random Walk` SSS**, **5-part eye** with **dual-Shrinkwrap tear meniscus (`EyeWet`)** |
| Rig & groom | Rigify `human` metarig + Hair Curves scalp | 54-bone VRM Humanoid + NURBS hair ribbons | **Modular creature rig** (`2/3`-bone limb IK, additive `Copy Rotation` spine/tail, Y-scale `Action` claws, `Spline IK` tentacles, wing fold, `Stretch To` muscles, rigid armor) + **UDIM-tinted Hair Curves** |

All likeness and clay checks (`SKILL.md`, `clay-first.md`, `likeness-1to1.md`) still apply whenever reference views exist. Every pure-`bpy` helper block below is self-contained and verified in headless Blender 4.5.16 (`scripts/creature_route_check.py`).

---

## 1. True-scale osteology references and pre-unwrapped tooth arcades (stages 01 to 03) `[AD1S 00:07–08:54]`

1. **Work at 1:1 zoological scale over dorsal + lateral skeletal diagrams `[AD1S 00:07]`, `[AD3 10:24]`.** Place a lateral skeletal diagram in Right Orthographic (`REF_RIGHT`) and a matching dorsal diagram overhead (`REF_TOP`), scaled so the animal's snout-to-tail length matches reality (`Dimensions: X = 1.9 m, Y = 12.5 m, Z = 4.1 m` on *Sue*). Add a second lateral soft-tissue silhouette drawing to separate bone landmarks (antorbital fenestra, jugal horn, ribcage, gastralia, pelvis) from muscle/fat envelopes. Real meter scale is critical later: `Subsurface Scale = 0.1 m` and `Hair Radius = 0.001–0.002 m` only behave physically when the body is meters long rather than miniature.
2. **Unwrap one low-poly tooth before populating the jaws (`Rex_Teeth`) `[AD1S 00:37, 34:35]`.** A theropod carries dozens of heterodont maxillary, premaxillary, and dentary teeth (`Cube.004` / `Rex_Teeth`, `1,987` verts total). Unwrap **one** low-poly ziphodont crown into two clean longitudinal UV half-shells first (`Uv512` / `Rex_Sharp` tile), then duplicate, scale, and seat crowns along the upper and lower alveolar ridges under `Mirror (X)` + `Subdivision (2/2)`. Group lower-jaw meshes with `Make Parent (Object)` around a `JawRotPoint` pivot `[AD1S 07:47, 25:03]` so you can check occlusion and gape while sculpting.
3. **Keep appendages separate during blockout `[AD1 00:51–05:14]`, `[AD1S 01:06–11:52]`.** Sculpt head, neck/torso/tail, tiny two-fingered forelimbs, thighs, three-toed + rear-hallux digitigrade feet, eyeballs, and claws (`Rex_Claws`) as separate objects (`Grab` strength `0.400`, `Clay Strips`, `Snake Hook`, `Draw`, and `Crease Polish` `Subtract` strength `0.250` around alveoli, nostrils, and finger clefts). Step voxel sizes by region (`0.01 m` on limbs -> `0.002 m` inside the oral cavity `[AD1S 03:50, 06:18]`).

```python
# verified in 4.5.16 background: 1:1 skeletal reference planes + pre-UV-unwrapped heterodont tooth arcade
import bpy, bmesh, math
from mathutils import Euler, Matrix, Vector

def skeletal_ref_planes(side_img_path=None, top_img_path=None, length_m=12.5, height_m=4.1):
    """Place orthogonal lateral (+X looking -X) and dorsal (+Z looking -Z) skeletal reference empties at 1:1 meter scale [AD1S 00:07]."""
    created = {}
    specs = [
        ("REF_RIGHT", (height_m * 0.6, 0.0, height_m * 0.5), (math.pi / 2, 0.0, math.pi / 2), side_img_path),
        ("REF_TOP", (0.0, 0.0, height_m * 1.15), (0.0, 0.0, 0.0), top_img_path),
    ]
    for name, loc, rot, path in specs:
        ob = bpy.data.objects.new(name, None)
        ob.empty_display_type = "IMAGE"
        ob.empty_display_size = length_m
        ob.location = loc
        ob.rotation_euler = rot
        if path:
            ob.data = bpy.data.images.load(path, check_existing=True)
        bpy.context.scene.collection.objects.link(ob)
        created[name] = ob
    return created

def uv_tooth_arcade(name, socket_transforms, mirror_x=True):
    """Build a heterodont tooth row (Rex_Teeth) from a pre-UV-unwrapped low-poly ziphodont crown [AD1S 00:37, 34:35].
    socket_transforms: iterable of (location_xyz, euler_xyz_rad, (radius_x, radius_y, crown_len))."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_seg, n_rings = 8, 4
    for loc, rot, (rx, ry, length) in socket_transforms:
        xform = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4()
        rings = []
        for r_i in range(n_rings + 1):
            t = r_i / n_rings
            taper = max(0.06, (1.0 - t) ** 0.85)
            bend_y = 0.18 * length * (t ** 2)              # slight caudal recurve of ziphodont crown
            ring = []
            for s_i in range(n_seg):
                ang = 2.0 * math.pi * s_i / n_seg
                co_local = Vector((math.cos(ang) * rx * taper, math.sin(ang) * ry * taper + bend_y, -t * length))
                ring.append(bm.verts.new(xform @ co_local))
            rings.append(ring)
        for r_i in range(n_rings):
            v0, v1 = 0.05 + 0.90 * (r_i / n_rings), 0.05 + 0.90 * ((r_i + 1) / n_rings)
            for s_i in range(n_seg):
                s_next = (s_i + 1) % n_seg
                f = bm.faces.new((rings[r_i][s_i], rings[r_i][s_next], rings[r_i + 1][s_next], rings[r_i + 1][s_i]))
                # Split into left [0.04..0.46] and right [0.54..0.96] longitudinal UV half-shells [AD1S 00:37]
                is_outer = s_i < (n_seg // 2)
                u_lo, u_hi = (0.04, 0.46) if is_outer else (0.54, 0.96)
                span = n_seg // 2
                k = s_i if is_outer else (s_i - span)
                u_a, u_b = u_lo + (u_hi - u_lo) * (k / span), u_lo + (u_hi - u_lo) * ((k + 1) / span)
                for lp, uv in zip(f.loops, ((u_a, v0), (u_b, v0), (u_b, v1), (u_a, v1))):
                    lp[uv_layer].uv = uv
        # Close root and tip with quad pairs (8 verts -> two adjacent 4-gons sharing a midline chord)
        for cap_ring, flip in ((rings[0], True), (rings[-1], False)):
            v_a = cap_ring[:5] if not flip else list(reversed(cap_ring[:5]))
            # Bridge 8-ring cleanly into 3 quads: (0,1,6,7), (1,2,5,6), (2,3,4,5)
            for idx4 in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
                verts4 = [cap_ring[j] for j in (reversed(idx4) if flip else idx4)]
                fc = bm.faces.new(verts4)
                for lp in fc.loops:
                    lp[uv_layer].uv = (0.5, 0.02 if flip else 0.98)

    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mirror_x:
        m = ob.modifiers.new("Mirror", "MIRROR")
        m.use_axis[0] = True; m.use_clip = False
    sub = ob.modifiers.new("Subdivision", "SUBSURF")
    sub.levels = 2; sub.render_levels = 2
    return ob
```

---

## 2. Two-pass archosaur compression folds ("omg i hate wrinkles", stage 04) `[AD1S 13:14–19:45]`

On heavy-skinned reptiles and pachyderms, carving creases alone reads like knife scratches on a balloon. At `Voxel Size = 0.0025 m` (`10,455,616` verts on `Cube.006`, `Preserve Volume` on, `Dyntopo` off `[AD1S 17:09]`), AnotherDude alternates **two brushes along every joint fold** `[AD1S 16:56–17:40]`:

1. **`Draw Sharp` (`Subtract`, `Strength = 0.500`, `Size = 62–188 px`)**: incises crisp V-troughs where skin bunches—behind the jaw, along the throat-to-shoulder sling, around the tiny forelimb axilla, across the inguinal/anterior thigh crease, and in transverse bands above the ankle.
2. **`Draw` (`Add`, `Strength = 0.500`, `Size = 44–46 px`)**: immediately puffs up the **convex skin bolster** *between* adjacent `Draw Sharp` troughs so gravity-weighted folds push outward between creases. Zoom out to full-body profile `[AD1S 17:47, 19:22]` after each region so fold amplitude never swallows the underlying muscle masses.

```python
# verified in 4.5.16 background: paired Draw-Sharp V-trough + flanking convex Draw bolster along joint fold curves
import bpy, numpy as np

def crease_and_bolster_folds(ob, fold_paths, groove_width=0.035, depth=0.012, bolster_ratio=0.45, mirror_x=True):
    """Displace vertices along normals with a sharp central trough (-depth) flanked by raised bolsters (+depth * bolster_ratio)
    to match the Draw Sharp (Subtract) + Draw (Add) archosaur wrinkle pass [AD1S 16:56-17:40]."""
    me = ob.data
    n_v = len(me.vertices)
    co = np.empty(n_v * 3, dtype=np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    nrm = np.empty(n_v * 3, dtype=np.float64); me.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)

    mw = np.array(ob.matrix_world, dtype=np.float64)
    rot, trans = mw[:3, :3], mw[:3, 3]
    inv_rot = np.linalg.inv(rot)
    w_co = co @ rot.T + trans
    w_nrm = nrm @ rot.T
    w_nrm /= np.maximum(np.linalg.norm(w_nrm, axis=1, keepdims=True), 1e-12)

    all_paths = list(fold_paths)
    if mirror_x:
        for path in fold_paths:
            arr = np.asarray(path, dtype=np.float64)
            if np.any(np.abs(arr[:, 0]) > 1e-5):
                mir = arr.copy(); mir[:, 0] *= -1.0
                all_paths.append(mir)

    disp = np.zeros(n_v, dtype=np.float64)
    outer_w = 2.2 * groove_width
    for path in all_paths:
        pts = np.asarray(path, dtype=np.float64)
        min_d = np.full(n_v, np.inf, dtype=np.float64)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ab = b - a
            denom = max(float(np.dot(ab, ab)), 1e-12)
            t = np.clip(((w_co - a) @ ab) / denom, 0.0, 1.0)
            proj = a + t[:, None] * ab
            d = np.linalg.norm(w_co - proj, axis=1)
            min_d = np.minimum(min_d, d)

        in_trough = min_d < groove_width
        if np.any(in_trough):
            u = min_d[in_trough] / groove_width
            disp[in_trough] -= depth * ((1.0 - u) ** 2)
        in_bolster = (min_d >= groove_width) & (min_d < outer_w)
        if np.any(in_bolster):
            u = (min_d[in_bolster] - groove_width) / (outer_w - groove_width)
            disp[in_bolster] += depth * bolster_ratio * (np.sin(np.pi * u) ** 2)

    moved_mask = np.abs(disp) > 1e-9
    w_co[moved_mask] += w_nrm[moved_mask] * disp[moved_mask, None]
    new_local = (w_co - trans) @ inv_rot.T
    me.vertices.foreach_set("co", new_local.ravel())
    me.update()
    return int(moved_mask.sum())
```

---

## 3. Four-rim creature retopology (`~20k` quads, stage 06) `[AD1S 19:45–33:55]`

Shade the retopo mesh vivid red over the grey `10.46M`-vert sculpt target (`Cube.006`) so uncovered regions jump out immediately `[AD1S 19:52]`:

1. **Head and oral bag (`Rex_Retop`, `Mirror X` Clipping + `Merge 0.001 m` -> `Shrinkwrap` `Nearest Surface Point`, `On Surface`) `[AD1S 19:52–28:22]`.** Lay **four closed deformation rims** first, then bridge quad strips between them along skull ridges:
   - **External naris ring** extruded inward into a closed nasal vestibule tube `[AD1S 20:48]`;
   - **Concentric keyhole orbit rings** (`Loop Cut` with `Inverse Square` falloff) wrapping the eyeball and postorbital boss `[AD1S 21:02]`;
   - **Continuous labial rim** separating external scales from the **full inner oral cavity** (gingiva, floor-of-mouth/tongue patch, V-ridged choanal palate, and pharynx `[AD1S 25:03–28:07]`);
   - **Mandibular hinge & chin cap** wrapping the adductor cheek mass `[AD1S 23:38–24:35]`.
2. **Body, tail, and digitigrade feet (`Rex_Retop.001`, `Mirror -> Subdivision 1/2 -> Shrinkwrap`) `[AD1S 28:36–33:47]`.** Start a second object at the neck (`Subdivision` *above* `Shrinkwrap` previews smoothed loop spacing snapped onto the sculpt). Extrude cylindrical rings down the S-neck, trunk, and long tapering tail while leaving **circular socket holes** at the shoulder and pelvis `[AD1S 29:32]`. Draft the hindfoot from an ankle cuff ring into **three forward toe tubes** (plus hallux where present), flatten loop cross-sections with `Scale 0` before extruding, bridge limbs into the body sockets, and merge head + body (`19,512–19,714` quads total `[AD1S 34:35]`, `[AD3 01:55]`).

---

## 4. Multi-tile UDIMs (`1001–1004`), baked Curvature scales, `Random Walk` SSS & the 5-part eye (stages 07 & 09) `[AD1S 33:55–37:01]`, `[AD3 00:00–08:09]`

1. **`Minimum Stretch` unwrap -> 4 longitudinal UDIM tiles `[AD1 14:45]`, `[AD3 00:06, 01:55]`.** Mark seams along ventral neck/belly/tail midlines, oral-rim border, limb undersides, and ankle/toe cuffs `[AD1S 35:57]`. Unwrap with **`Minimum Stretch`** (`Iterations = 10`, `Correct Aspect = True`, `Scaled Margin = 0.016`) and inspect distortion against generated UV Grids (`Uv4K` `4096`, `Uv1k` `1024`, `Uv512` `512` on `Rex_Teeth` `[AD1S 34:00–34:35]`). Before high-res painting, spread `Rex_Body` across **four UDIM tiles (`1001–1004`)** along the snout-to-tail axis so 4K-per-tile textures resolve individual snout tubercles and tail stripes alike, keeping teeth and keratin claws on a separate 1-tile set (`Rex_Sharp`, UDIM `1001`).
2. **Curvature-driven scale crevices + `Random Walk` SSS `[AD3 00:20–07:21]`.** Bake **Normal**, **Curvature**, and **Height/Displacement** from the high-res sculpt:
   - Gate a dark interstitial Fill layer by the baked **Curvature** map (`Levels` midtone `0.468` `[AD3 00:47]`) and boost **Specular** / lower **Roughness** on raised scale crowns `[AD3 07:07]`.
   - Layer wet `Mouth` mucosa, warm tan `Belly` countershading, **Tri-planar** procedural grunge (`Scale 7.58`, zero UDIM seam artifacts `[AD3 02:36]`), jagged dorsal transverse bands, warm cranial display flush (`Scattering = 0.6945` `[AD3 04:11]`), and rows of dark maxillary/dentary **neurovascular sensory foramina** `[AD3 04:38]`.
   - In Blender (`Mat_Rex_Body`), enable **`Random Walk` Subsurface Scattering** (`Subsurface Scale = 0.1 m`, `Radius = (1.0, 0.2, 0.1)`, `IOR = 1.45` `[AD3 05:19, 26:22]`) driven by the exported Scattering map, and verify red-orange light transmission through throat folds and dental enamel (`Scattering = 0.6381` on `Rex_Sharp` `[AD3 05:59]`) with a strong rear Point/Area light in Cycles `[AD3 06:40]`. Add a UV-mapped `Displace` modifier (`Strength = 0.025`, `Midlevel = 0.500`) on `Rex_Sharp` `[AD3 07:21]`.
3. **Five-part reptilian/avian eye with dual-Shrinkwrap tear meniscus (`Rex_EyeWet`) `[AD3 05:32, 07:35, 07:48, 17:41]`.**
   - `Rex_Eye_L/R` + `Rex_Pupil_L/R` (with `Contract_L/R` and `Expand_L/R` dilation shape keys `[AD3 17:41]`);
   - `Rex_Cornea_L/R`: transparent/refractive outer dome (`Roughness = 0.054`, `IOR = 1.376`, `Render Method: Dithered`, `Raytraced Transmission = True` `[AD1S 36:55]`, `[AD3 05:32]`);
   - `Rex_NictMem_L/R` (nictitating membrane / third eyelid): `Shrinkwrap` (`Nearest Surface Point`, `Outside Surface`, `Target = Rex_Cornea_L`, `Offset = 0.001 m`) -> `Solidify` (`Simple`, `Thickness = 0.0009 m`, `Offset = -1.0`) -> `Subdivision` `[AD3 07:35]`;
   - **`Rex_EyeWet`**: a 1-quad-wide meniscus ribbon around the eyelid opening whose outer vertex loop (`WrapBody`) shrinkwraps onto `Rex_Retop` and whose inner vertex loop (`WrapEye`) shrinkwraps onto `Rex_Cornea_L`, followed by `Solidify (0.001 m)` and `Mat_Rex_Cornea` `[AD3 07:48]`. The wet tear line bridges skin to cornea automatically across blinks and eye rotations.

```python
# verified in 4.5.16 background: 5-part archosaur eye with NictMem + dual-Shrinkwrap Rex_EyeWet tear meniscus
import bpy, bmesh, math
from mathutils import Vector

def reptile_eye_assembly(body_ob, socket_center, radius=0.048, side="L"):
    """Create Rex_Eye, Rex_Pupil (Contract/Expand keys), raytraced Rex_Cornea, Shrinkwrap+Solidify Rex_NictMem,
    and dual-Shrinkwrap Rex_EyeWet bridging WrapBody -> body_ob and WrapEye -> cornea [AD3 05:32, 07:35, 07:48, 17:41]."""
    c = Vector(socket_center)
    sc = bpy.context.scene.collection

    # 1. Cornea material (Dithered + Raytraced Transmission, Mix of Transparent + glossy Principled)
    mat_cornea = bpy.data.materials.get("Mat_Rex_Cornea") or bpy.data.materials.new("Mat_Rex_Cornea")
    mat_cornea.use_nodes = True
    if hasattr(mat_cornea, "surface_render_method"): mat_cornea.surface_render_method = "DITHERED"
    if hasattr(mat_cornea, "use_raytrace_refraction"): mat_cornea.use_raytrace_refraction = True
    nt = mat_cornea.node_tree; nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_n = nt.nodes.new("ShaderNodeMixShader"); mix_n.inputs[0].default_value = 0.18
    tr_n = nt.nodes.new("ShaderNodeBsdfTransparent")
    pr_n = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pr_n.inputs["Roughness"].default_value = 0.054
    pr_n.inputs["IOR"].default_value = 1.376
    nt.links.new(tr_n.outputs[0], mix_n.inputs[1])
    nt.links.new(pr_n.outputs[0], mix_n.inputs[2])
    nt.links.new(mix_n.outputs[0], out_n.inputs[0])

    # 2. Inner eyeball +outer cornea spheres
    def _sphere(nm, rad):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=rad)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        ob = bpy.data.objects.new(nm, me); ob.location = c; sc.objects.link(ob)
        return ob

    eye = _sphere(f"Rex_Eye_{side}", radius)
    cornea = _sphere(f"Rex_Cornea_{side}", radius * 1.03)
    cornea.data.materials.append(mat_cornea)
    cornea.modifiers.new("Subdivision", "SUBSURF").levels = 1

    # 3. Pupil disc with Basis, Contract_<side>, and Expand_<side> dilation shape keys [AD3 17:41]
    bm_p = bmesh.new()
    inner_r, outer_r = radius * 0.22, radius * 0.52
    ring_in = [bm_p.verts.new((math.cos(a) * inner_r, -radius * 0.96, math.sin(a) * inner_r))
               for a in (2 * math.pi * i / 16 for i in range(16))]
    ring_out = [bm_p.verts.new((math.cos(a) * outer_r, -radius * 0.86, math.sin(a) * outer_r))
                for a in (2 * math.pi * i / 16 for i in range(16))]
    for i in range(16):
        j = (i + 1) % 16
        bm_p.faces.new((ring_in[i], ring_in[j], ring_out[j], ring_out[i]))
    me_p = bpy.data.meshes.new(f"Rex_Pupil_{side}"); bm_p.to_mesh(me_p); bm_p.free()
    pupil = bpy.data.objects.new(f"Rex_Pupil_{side}", me_p); pupil.location = c; sc.objects.link(pupil)
    pupil.shape_key_add(name="Basis")
    sk_con = pupil.shape_key_add(name=f"Contract_{side}")
    sk_exp = pupil.shape_key_add(name=f"Expand_{side}")
    for i in range(16):
        base_co = me_p.vertices[i].co
        sk_con.data[i].co = Vector((base_co.x * 0.35, base_co.y, base_co.z * 0.85))
        sk_exp.data[i].co = Vector((base_co.x * 1.65, base_co.y, base_co.z * 1.65))

    # 4. Nictitating membrane (third eyelid) shrinkwrapped 1 mm outside cornea [AD3 07:35]
    bm_n = bmesh.new()
    cols = []
    for u_i in range(5):
        phi = -0.55 + 1.10 * (u_i / 4)
        col = []
        for v_i in range(5):
            theta = -0.65 + 1.30 * (v_i / 4)
            p = Vector((math.sin(phi) * radius * 1.05, -math.cos(phi) * math.cos(theta) * radius * 1.05, math.sin(theta) * radius * 1.05))
            col.append(bm_n.verts.new(p))
        cols.append(col)
    for u_i in range(4):
        for v_i in range(4):
            bm_n.faces.new((cols[u_i][v_i], cols[u_i + 1][v_i], cols[u_i + 1][v_i + 1], cols[u_i][v_i + 1]))
    me_n = bpy.data.meshes.new(f"Rex_NictMem_{side}"); bm_n.to_mesh(me_n); bm_n.free()
    nict = bpy.data.objects.new(f"Rex_NictMem_{side}", me_n); nict.location = c; sc.objects.link(nict)
    sw_n = nict.modifiers.new("Shrinkwrap", "SHRINKWRAP")
    sw_n.wrap_method = "NEAREST_SURFACEPOINT"; sw_n.wrap_mode = "OUTSIDE_SURFACE"
    sw_n.target = cornea; sw_n.offset = 0.001
    sol_n = nict.modifiers.new("Solidify", "SOLIDIFY")
    sol_n.thickness = 0.000894; sol_n.offset = -1.0; sol_n.use_rim = True
    nict.modifiers.new("Subdivision", "SUBSURF").levels = 1

    # 5. Rex_EyeWet dual-Shrinkwrap meniscus strip (WrapBody -> body_ob, WrapEye -> cornea) [AD3 07:48]
    bm_w = bmesh.new()
    n_seg = 20
    outer_vs, inner_vs = [], []
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        outer_vs.append(bm_w.verts.new((math.cos(a) * radius * 1.12, -radius * 0.72, math.sin(a) * radius * 0.78)))
        inner_vs.append(bm_w.verts.new((math.cos(a) * radius * 0.92, -radius * 0.95, math.sin(a) * radius * 0.62)))
    for i in range(n_seg):
        j = (i + 1) % n_seg
        bm_w.faces.new((outer_vs[i], outer_vs[j], inner_vs[j], inner_vs[i]))
    me_w = bpy.data.meshes.new(f"Rex_EyeWet_{side}"); bm_w.to_mesh(me_w); bm_w.free()
    wet = bpy.data.objects.new(f"Rex_EyeWet_{side}", me_w); wet.location = c; sc.objects.link(wet)
    wet.data.materials.append(mat_cornea)
    vg_body = wet.vertex_groups.new(name="WrapBody")
    vg_eye = wet.vertex_groups.new(name="WrapEye")
    vg_body.add(list(range(0, n_seg)), 1.0, "REPLACE")
    vg_eye.add(list(range(n_seg, 2 * n_seg)), 1.0, "REPLACE")

    sub_w = wet.modifiers.new("Subdivision", "SUBSURF"); sub_w.levels = 1; sub_w.render_levels = 1
    sw_b = wet.modifiers.new("Shrinkwrap", "SHRINKWRAP")
    sw_b.wrap_method = "NEAREST_SURFACEPOINT"; sw_b.wrap_mode = "ON_SURFACE"
    sw_b.target = body_ob; sw_b.vertex_group = "WrapBody"; sw_b.offset = 0.0
    sw_e = wet.modifiers.new("Shrinkwrap.001", "SHRINKWRAP")
    sw_e.wrap_method = "NEAREST_SURFACEPOINT"; sw_e.wrap_mode = "ON_SURFACE"
    sw_e.target = cornea; sw_e.vertex_group = "WrapEye"; sw_e.offset = 0.0
    sol_w = wet.modifiers.new("Solidify", "SOLIDIFY")
    sol_w.thickness = 0.001; sol_w.offset = -1.0

    return {"eye": eye, "pupil": pupil, "cornea": cornea, "nict_mem": nict, "eye_wet": wet}
```

```python
# verified in 4.5.16 background: 4-tile longitudinal UDIM assignment (1001-1004) + Random Walk SSS shader
import bpy, bmesh, numpy as np
from collections import deque

def assign_longitudinal_udims(ob, n_tiles=4):
    """Partition UV-connected islands from snout (-Y) to tail (+Y) across UDIM tiles 1001..1000+n_tiles [AD3 00:06, 01:55]."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    mw = ob.matrix_world

    # Group faces into UV-connected islands (faces sharing non-seam edges with matching UVs)
    visited = set()
    islands = []
    for f in bm.faces:
        if f in visited:
            continue
        comp, q = [], deque([f])
        visited.add(f)
        while q:
            cur = q.popleft(); comp.append(cur)
            for e in cur.edges:
                if e.seam:
                    continue
                for nf in e.link_faces:
                    if nf not in visited:
                        visited.add(nf); q.append(nf)
        mean_y = sum((mw @ v.co).y for cf in comp for v in cf.verts) / max(1, sum(len(cf.verts) for cf in comp))
        islands.append((mean_y, comp))

    islands.sort(key=lambda item: item[0])                 # snout (-Y) -> tail (+Y)
    y_vals = [item[0] for item in islands]
    y_min, y_max = min(y_vals), max(y_vals)
    span_y = max(y_max - y_min, 1e-6)

    buckets = [[] for _ in range(n_tiles)]
    for idx, (my, comp) in enumerate(islands):
        if len(islands) >= n_tiles:
            t_idx = min(n_tiles - 1, (idx * n_tiles) // len(islands))
        else:
            t_idx = min(n_tiles - 1, int(((my - y_min) / span_y) * n_tiles))
        buckets[t_idx].extend(comp)

    used_tiles = []
    for t_idx, faces in enumerate(buckets):
        if not faces:
            continue
        uvs = np.array([lp[uv_layer].uv[:] for f in faces for lp in f.loops], dtype=np.float64)
        lo, hi = uvs.min(axis=0), uvs.max(axis=0)
        scale = np.maximum(hi - lo, 1e-6)
        for f in faces:
            for lp in f.loops:
                u_norm = 0.03 + 0.94 * ((lp[uv_layer].uv.x - lo[0]) / scale[0])
                v_norm = 0.03 + 0.94 * ((lp[uv_layer].uv.y - lo[1]) / scale[1])
                lp[uv_layer].uv = (float(t_idx + u_norm), float(v_norm))
        used_tiles.append(1001 + t_idx)

    bm.to_mesh(me); bm.free(); me.update()
    return used_tiles

def build_creature_udim_sss_material(name="Mat_Rex_Body", tile_numbers=(1001, 1002, 1003, 1004), res=256, sss_scale=0.1):
    """Create 4-tile UDIM image textures + Mat_Rex_Body Principled BSDF with Curvature Multiply, Random Walk SSS
    (Scale 0.1 m, Radius 1.0/0.2/0.1), Normal Map, and Displacement [AD3 00:47, 05:19, 26:22]."""
    def _tiled_img(img_name, is_data=False):
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False, tiled=True, is_data=is_data)
        existing = {t.number for t in img.tiles}
        for num in tile_numbers:
            if num not in existing:
                img.tiles.new(tile_number=num)
        return img

    img_col = _tiled_img(f"{name}_BaseColor", is_data=False)
    img_curv = _tiled_img(f"{name}_Curvature", is_data=True)
    img_rgh = _tiled_img(f"{name}_Roughness", is_data=True)
    img_sss = _tiled_img(f"{name}_Scattering", is_data=True)
    img_nrm = _tiled_img(f"{name}_Normal", is_data=True)
    img_hgt = _tiled_img(f"{name}_Height", is_data=True)

    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.subsurface_method = "RANDOM_WALK"
    bsdf.inputs["IOR"].default_value = 1.45
    bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1)
    bsdf.inputs["Subsurface Scale"].default_value = sss_scale

    def _tex_node(img):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; return n

    t_col, t_curv = _tex_node(img_col), _tex_node(img_curv)
    t_rgh, t_sss = _tex_node(img_rgh), _tex_node(img_sss)
    t_nrm, t_hgt = _tex_node(img_nrm), _tex_node(img_hgt)

    mix_cav = nt.nodes.new("ShaderNodeMix")
    mix_cav.data_type = "RGBA"; mix_cav.blend_type = "MULTIPLY"
    mix_cav.inputs["Factor"].default_value = 0.65
    nt.links.new(t_col.outputs["Color"], mix_cav.inputs[6])
    nt.links.new(t_curv.outputs["Color"], mix_cav.inputs[7])
    nt.links.new(mix_cav.outputs[2], bsdf.inputs["Base Color"])

    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(t_sss.outputs["Color"], bsdf.inputs["Subsurface Weight"])

    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    disp = nt.nodes.new("ShaderNodeDisplacement")
    disp.inputs["Midlevel"].default_value = 0.5
    disp.inputs["Scale"].default_value = 0.01
    nt.links.new(t_hgt.outputs["Color"], disp.inputs["Height"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    return mat
```

---

## 5. Custom non-humanoid creature rig (stages 10 & 10b) `[AD3 08:09–26:16]`

Rigify's `human` metarig does not match a digitigrade theropod with an S-curved neck, 6-meter counterbalance tail, roaring jaws, third eyelids, and multi-phalanx claws. Build `Rex_Armature` (`253` bones at completion `[AD3 22:27]`) from five modular mechanisms:

1. **Three-bone digitigrade hindlimb IK `[AD3 11:22]`.** Place `Femur_L -> Tibia_L -> Metatarsus_L -> Foot_L` over the skeletal diagram (`DewClaw_0_L` + three segmented forward toes branching from `Foot_L` `[AD3 08:59]`). Put an **`IK` constraint on `Foot_L`** (`Target = LegIk_L`, `Pole Target`, **`Chain Length = 3`**, `Iterations = 500`, `Use Tail = True`, `Stretch = True`) so pelvis crouch flexes femur, tibia, *and* the elevated tarsometatarsus together while keeping the toes planted.
2. **Additive Local `Copy Rotation` spine and tail curl chains `[AD3 21:37–22:20]`.** Rather than rotating 15 tail bones one by one, give `Tail_00..Tail_N` (and `Spine_0..Spine_N`) **`Copy Rotation`** constraints targeting `Tail_Ctrl_0` / `Spine_Ctrl_0` with **`Mix = Add`**, **`Target/Owner Space = Local`**, and fractional **`Influence` (`0.250` on tail)** applied across the chain via `Copy Selected Constraints`. Rotating one controller bends the whole tail into a smooth whip curve while still allowing local per-bone offsets (`Before/Add`).
3. **Y-Scale `Action` Constraint digit curl (`FingersToes_Rig_Action`) `[AD3 20:39–21:22]`.** Align horizontal `-Y`-pointing toe/finger phalanx rolls to Global `+Z` (`b.align_roll((0, 0, 1))` `[AD3 21:00]`—unaligned `-Y` bones sit on Blender's `vec_roll_to_mat3` singularity and flip `X` pitch by `180°` between adjacent phalanges!). Key one `FingersToes_Rig_Action` (`Frame 0` = tightly curled, `Frame 10` = neutral rest, `Frame 20` = splayed open). Add **`Action` constraints** (`Mix = Before Original (Split Channels)`, `Channel = Y Scale`, `Local Space`, `Range 0.5..1.5` -> `Frames 0..20`) on every phalanx reading its `*_Ctrl` bone: scaling `< 1.0` curls the whole digit; scaling `> 1.0` splays it. Couple outer digits to inner controls with an additive Local `Copy Rotation` `[AD3 21:08]`.
4. **Volume-preserving `Stretch To` muscles, jiggle bones & driven correctives `[AD3 10:10, 15:10, 19:56, 26:22]`.** Bridge origin-to-insertion spans (`ShoulderMuscle_L`, `NeckMuscle_L`, `LegMembrane_L/R`) with **`Stretch To`** (`Maintain Volume = VOLUME_XZX`, `Volume Variation = 1.0`) plus secondary deform bones (`Neck_Jiggle`, `UpperArmJiggle`, `ChestJiggle` in `WiggleBones`). Add pose-driven corrective shape keys on `Rex_Retop` (`ShinFix_L/R` for sharp ankle flexion, `ElbowFix_L/R`, `JawOpenFix`, and `JawClosedFix` `[AD3 15:10, 26:22]`).
5. **Eyelid fan, master `Big_Ctrl` switches & colour-coded widgets `[AD3 12:59, 18:38, 22:27–26:08]`.** Ring the eye with `Stretch To` eyelid segments clamped by `Limit Location` (`Local Z ±0.05 m`, `Affect Transform` `[AD3 19:35]`) and expose `Eye_Contract` / `Eye_Expand` custom properties driving `Rex_Pupil` keys. Organize bones into 10 `Bone Collections` (`Bones`, `Hidden`, `LegIKSwitch`, `DigitsCtrls`, `ManualEyelids`, `SpineHidden`, `TailHidden`, `WiggleBones`, ...), put master switches on `Big_Ctrl`, and assign wireframe mesh widgets (`Cylinder` rings, `Plane` vertebra bars, `Cube` digit boxes) colour-coded blue (`THEME04` left), red (`THEME01` right), and green (secondary membranes/wiggle).

```python
# verified in 4.5.16 background: theropod creature rig (3-bone digitigrade IK, additive tail curl, Y-scale Action toe curl, Stretch-To muscle)
import bpy, math
from mathutils import Vector

def theropod_creature_rig(name="Rex_Armature"):
    """Build a non-humanoid theropod rig demonstrating 3-bone digitigrade IK, additive Local Copy-Rotation tail curl,
    Y-scale Action-constraint toe curl (FingersToes_Rig_Action), Stretch-To muscle bone, and Big_Ctrl switches [AD3 08:09-26:16]."""
    arm = bpy.data.armatures.new(name)
    arm_ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(arm_ob)
    bpy.context.view_layer.objects.active = arm_ob

    for cname in ("Bones", "Hidden", "LegIKSwitch", "DigitsCtrls", "SpineHidden", "TailHidden", "WiggleBones", "ManualEyelids"):
        arm.collections.new(cname)

    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    def _bone(bname, head, tail, parent=None, connect=False, deform=True, coll="Bones"):
        b = eb.new(bname); b.head = Vector(head); b.tail = Vector(tail)
        b.use_deform = deform
        if parent:
            b.parent = eb[parent]; b.use_connect = connect
        arm.collections[coll].assign(b)
        return b

    _bone("Big_Ctrl", (0.0, 0.0, 0.0), (0.0, 1.2, 0.0), deform=False)
    _bone("Pelvis", (0.0, 0.0, 3.35), (0.0, -0.55, 3.40), parent="Big_Ctrl")
    _bone("Spine_Ctrl_0", (0.0, -0.55, 4.05), (0.0, -1.15, 4.05), parent="Pelvis", deform=False)
    prev_sp = "Pelvis"
    for i, (y0, z0, y1, z1) in enumerate(((-0.55, 3.40, -1.35, 3.45), (-1.35, 3.45, -2.15, 3.38), (-2.15, 3.38, -2.85, 3.30))):
        bname = f"Spine_{i}"
        _bone(bname, (0.0, y0, z0), (0.0, y1, z1), parent=prev_sp, connect=(i > 0), coll="SpineHidden")
        prev_sp = bname

    _bone("Neck_0", (0.0, -2.85, 3.30), (0.0, -3.45, 3.68), parent=prev_sp, connect=True)
    _bone("Head", (0.0, -3.45, 3.68), (0.0, -4.85, 3.72), parent="Neck_0", connect=True)
    _bone("Jaw", (0.0, -3.75, 3.42), (0.0, -4.80, 3.25), parent="Head")

    # Shoulder + Stretch-To muscle target [AD3 19:56]
    _bone("Shoulder_L", (0.42, -2.55, 2.85), (0.50, -2.75, 2.35), parent="Spine_2")
    _bone("ShoulderMuscle_Target_L", (0.46, -2.80, 2.45), (0.46, -2.90, 2.45), parent="Shoulder_L", deform=False, coll="Hidden")
    _bone("ShoulderMuscle_L", (0.36, -2.10, 3.25), (0.46, -2.80, 2.45), parent="Spine_2", coll="WiggleBones")

    # 6-segment tail + single Tail_Ctrl_0 [AD3 21:37]
    _bone("Tail_Ctrl_0", (0.0, 0.25, 3.95), (0.0, 1.05, 3.95), parent="Pelvis", deform=False)
    prev_t = "Pelvis"
    for i in range(6):
        y0, y1 = 0.0 + i * 1.05, 0.0 + (i + 1) * 1.05
        z0, z1 = 3.35 - i * 0.08, 3.35 - (i + 1) * 0.08
        tname = f"Tail_{i:02d}"
        _bone(tname, (0.0, y0, z0), (0.0, y1, z1), parent=prev_t, connect=(i > 0), coll="TailHidden")
        prev_t = tname

    # 3-bone digitigrade hindlimb (Femur -> Tibia -> Metatarsus) + Foot_L + LegIk_L + 3-phalanx MidToe [AD3 11:22, 20:39]
    _bone("Femur_L", (0.55, 0.05, 3.25), (0.55, -0.55, 2.05), parent="Pelvis")
    _bone("Tibia_L", (0.55, -0.55, 2.05), (0.55, 0.25, 0.95), parent="Femur_L", connect=True)
    _bone("Metatarsus_L", (0.55, 0.25, 0.95), (0.55, -0.10, 0.22), parent="Tibia_L", connect=True)
    _bone("Foot_L", (0.55, -0.10, 0.22), (0.55, -0.45, 0.12), parent="Metatarsus_L", connect=True)
    _bone("LegIk_L", (0.55, -0.45, 0.12), (0.55, -0.85, 0.12), parent="Big_Ctrl", deform=False, coll="LegIKSwitch")
    _bone("LegPole_L", (0.55, -2.10, 2.05), (0.55, -2.35, 2.05), parent="Big_Ctrl", deform=False, coll="LegIKSwitch")

    _bone("MidToe_Ctrl_L", (0.55, -0.45, 0.35), (0.55, -0.85, 0.35), parent="Foot_L", deform=False, coll="DigitsCtrls")
    prev_toe = "Foot_L"
    for i in range(3):
        y0, y1 = -0.45 - i * 0.20, -0.45 - (i + 1) * 0.20
        tname = f"MidToe_{i}_L"
        tb = _bone(tname, (0.55, y0, 0.12 - 0.02 * i), (0.55, y1, 0.10 - 0.02 * i), parent=prev_toe, connect=(i > 0), coll="DigitsCtrls")
        tb.align_roll(Vector((0.0, 0.0, 1.0)))          # prevent -Y pole roll flip across connected phalanges [AD3 21:00]
        prev_toe = tname

    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_ob.pose.bones

    # Master custom properties on Big_Ctrl [AD3 22:27]
    for k, v in (("DigitsCtrls", 1), ("HiddenBones", 0), ("LegIKSwitch_L", 1), ("LegIKSwitch_R", 1), ("ManualEyelids", 1)):
        pb["Big_Ctrl"][k] = v

    # 1. 3-bone digitigrade IK on Foot_L [AD3 11:22]
    ik = pb["Foot_L"].constraints.new("IK")
    ik.target = arm_ob; ik.subtarget = "LegIk_L"
    ik.pole_target = arm_ob; ik.pole_subtarget = "LegPole_L"; ik.pole_angle = math.radians(-90.0)
    ik.chain_count = 3; ik.iterations = 500; ik.use_tail = True; ik.use_stretch = True

    # 2. Additive Local Copy Rotation along Spine and Tail [AD3 21:37]
    for i in range(3):
        cr = pb[f"Spine_{i}"].constraints.new("COPY_ROTATION")
        cr.target = arm_ob; cr.subtarget = "Spine_Ctrl_0"
        cr.mix_mode = "ADD"; cr.target_space = "LOCAL"; cr.owner_space = "LOCAL"; cr.influence = 0.5
    for i in range(6):
        cr = pb[f"Tail_{i:02d}"].constraints.new("COPY_ROTATION")
        cr.target = arm_ob; cr.subtarget = "Tail_Ctrl_0"
        cr.mix_mode = "ADD"; cr.target_space = "LOCAL"; cr.owner_space = "LOCAL"; cr.influence = 0.25

    # 3. Volume-preserving Stretch To on ShoulderMuscle_L [AD3 19:56]
    st = pb["ShoulderMuscle_L"].constraints.new("STRETCH_TO")
    st.target = arm_ob; st.subtarget = "ShoulderMuscle_Target_L"
    st.volume = "VOLUME_XZX"; st.bulge = 1.0

    # 4. Author FingersToes_Rig_Action (frame 0 curled, 10 rest, 20 splayed) + Y-Scale Action constraints [AD3 20:54]
    act = bpy.data.actions.new("FingersToes_Rig_Action")
    arm_ob.animation_data_create()
    arm_ob.animation_data.action = act
    toe_names = [f"MidToe_{i}_L" for i in range(3)]
    for tname in toe_names:
        pb[tname].rotation_mode = "XYZ"
    for frame, pitch_x in ((0, -0.55), (10, 0.0), (20, 0.28)):
        for tname in toe_names:
            pb[tname].rotation_euler = (pitch_x, 0.0, 0.0)
            pb[tname].keyframe_insert(data_path="rotation_euler", frame=frame)
    for tname in toe_names:
        pb[tname].rotation_euler = (0.0, 0.0, 0.0)
    act_slot = act.slots[0] if getattr(act, "slots", None) else None
    arm_ob.animation_data.action = None

    for tname in toe_names:
        ac = pb[tname].constraints.new("ACTION")
        ac.target = arm_ob; ac.subtarget = "MidToe_Ctrl_L"
        ac.action = act
        if hasattr(ac, "action_slot") and act_slot is not None:
            ac.action_slot = act_slot
        ac.transform_channel = "SCALE_Y"
        ac.target_space = "LOCAL"
        ac.mix_mode = "BEFORE_SPLIT"
        ac.min = 0.5; ac.max = 1.5
        ac.frame_start = 0; ac.frame_end = 20

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_ob
```

---

## 6. Geometry Nodes Hair Curves protofeather fuzz (`Rex_Fur`, stages 08 & 11) `[AD3 26:16–27:54]`

1. **Paint the dorsal `Fuzz` density vertex group `[AD3 26:22]`.** Paint `Weight = 1.000` along the occiput, dorsal cervical ridge, scapular hump, and dorsal back so snout, belly, and scaly legs stay bare.
2. **Stack Blender's Hair Curves Geometry Nodes assets + `Surface Deform` `[AD3 26:34–27:23]`.** Groom sparse dorsal guide curves (`Rex_Fur`, bound to `Rex_Body` + `UVMap`) and stack:
   - `Set Hair Curve Profile` (`Replace Radius = True`, `Radius = 0.001–0.002 m` — 1–2 mm filament width at 1:1 dinosaur scale, `Shape = 0.500`, `Factor = 0.0–0.35`);
   - `Trim Hair Curves` -> `Interpolate Hair Curves` (`Surface = Rex_Body`, `UVMap`, `Surface Rest Position = True`, `Follow Surface Normal = True`, `Part by Mesh Islands = True`, `Interpolation Guides = 4`, `Density = 5000–10000`, `Density Mask = "Fuzz"`, `Viewport Amount = 0.1–0.5`);
   - `Hair Curves Noise` -> `Frizz Hair Curves` -> **`Surface Deform`** (`Target = Rex_Body`) at the bottom so protofeathers deform live with the posed body.
3. **Tint protofeathers directly from the body's UDIM BaseColor `[AD3 27:11–27:47]`.** Sample `Rex_Body_BaseColor.<UDIM>` (`sRGB`) through `Mix Color (Multiply, Factor = 0.500)` into **`Principled Hair BSDF`** (`Chiang`, `Direct Coloring`), set Cycles Curves to **`Rounded Ribbons`** (`Curve Subdivisions = 2`), and render on a dark studio cyclorama (`Plane.001`) with three rim/key `Area` lights (`4096` samples, `Noise Threshold = 0.01`).

```python
# verified in 4.5.16 background: dorsal Fuzz vertex group + bound Hair Curves + UDIM-tinted Principled Hair BSDF
import bpy, numpy as np
from mathutils import Vector

def attach_creature_fuzz(body_ob, basecolor_img, filament_len=0.075, points_per_curve=5):
    """Paint dorsal 'Fuzz' vertex group on body_ob, create Hair Curves 'Rex_Fur' bound via Surface Deform,
    and build Mat_Rex_Fur sampling basecolor_img -> Multiply(0.5) -> Principled Hair BSDF (Chiang, Direct Coloring) [AD3 26:22-27:35]."""
    me = body_ob.data
    mw = body_ob.matrix_world
    rot = mw.to_3x3()

    vg = body_ob.vertex_groups.get("Fuzz") or body_ob.vertex_groups.new(name="Fuzz")
    dorsal_indices = []
    roots, root_normals = [], []
    for v in me.vertices:
        wn = (rot @ v.normal).normalized()
        if wn.z > 0.35:
            dorsal_indices.append(v.index)
            roots.append(mw @ v.co)
            root_normals.append(wn)
    vg.add(dorsal_indices, 1.0, "REPLACE")

    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    body_ob.select_set(True)
    bpy.context.view_layer.objects.active = body_ob
    bpy.ops.object.curves_empty_hair_add()
    fur_ob = bpy.context.object
    fur_ob.name = "Rex_Fur"
    fur_ob.data.name = "Rex_Fur"
    crv = fur_ob.data
    inv_fur = fur_ob.matrix_world.inverted()

    n_curves = len(roots)
    if n_curves:
        crv.add_curves([points_per_curve] * n_curves)
        coords = np.empty(n_curves * points_per_curve * 3, dtype=np.float32)
        radii = np.empty(n_curves * points_per_curve, dtype=np.float32)
        idx = 0
        for r_pt, r_nrm in zip(roots, root_normals):
            caudal_tilt = (r_nrm + Vector((0.0, 0.35, 0.0))).normalized()
            for k in range(points_per_curve):
                t = k / max(1, points_per_curve - 1)
                pt = inv_fur @ (r_pt + caudal_tilt * (filament_len * t))
                coords[idx * 3 : (idx + 1) * 3] = (pt.x, pt.y, pt.z)
                radii[idx] = 0.002 * (1.0 - 0.85 * t)
                idx += 1
        crv.attributes["position"].data.foreach_set("vector", coords)
        crv.points.foreach_set("radius", radii)
        crv.update_tag()
        bpy.ops.object.select_all(action="DESELECT")
        fur_ob.select_set(True)
        bpy.context.view_layer.objects.active = fur_ob
        bpy.ops.curves.snap_curves_to_surface(attach_mode="NEAREST")
    # UDIM BaseColor -> Multiply (0.5) -> Principled Hair BSDF (Chiang, Direct Coloring) [AD3 27:11-27:23]
    mat = bpy.data.materials.new("Mat_Rex_Fur"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    hbsdf = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    if hasattr(hbsdf, "model"): hbsdf.model = "CHIANG"
    hbsdf.parametrization = "COLOR"
    hbsdf.inputs["Roughness"].default_value = 0.42
    hbsdf.inputs["Radial Roughness"].default_value = 0.48
    hbsdf.inputs["IOR"].default_value = 1.55

    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = basecolor_img
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.clamp_factor = True
    mul.inputs["Factor"].default_value = 0.5
    mul.inputs[7].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(tex.outputs["Color"], mul.inputs[6])
    nt.links.new(mul.outputs[2], hbsdf.inputs["Color"])
    nt.links.new(hbsdf.outputs["BSDF"], out.inputs["Surface"])
    fur_ob.data.materials.append(mat)

    sc = bpy.context.scene
    if hasattr(sc, "cycles_curves"):
        sc.cycles_curves.shape = "RIBBONS"
        sc.cycles_curves.subdivisions = 2
    return fur_ob
```

---

## 7. Generalizing to any monster archetype (our own `bpy` extensions)

AnotherDude's videos cover a **bipedal digitigrade theropod**. Everything in sections 1–6 (1:1 scale, pre-UV'd teeth,
`Draw Sharp + Draw` compression folds, 4-rim cranial/oral retopology, multi-tile UDIMs + `Random Walk` SSS, 5-part
meniscus eyes, Y-scale `Action` claws, `Stretch To` muscles, and UDIM-tinted Hair Curves) carries straight over to any
creature. Non-theropod monsters only swap or add modular body-plan blocks:

| Monster archetype | Blockout & retopology change | Rigging & binding modules |
|---|---|---|
| **Quadruped** (wolf, lion, horse, drake, chimera) | Four torso limb sockets (`Rex_Retop`); scapular mass above front legs; 4–6 UDIMs if >5 m | Two pairs of `add_monster_limb_ik` (`3-bone` digitigrade/unguligrade or `2-bone` plantigrade) + independent `Chest` & `Pelvis` controls |
| **Winged** (dragon, wyvern, bat, gargoyle, harpy) | Scapular wing-socket ring; thin Solidify/two-sided patagium membrane bridged between elongated wing fingers and flank | `wing_patagium_rig`: humerus/forearm/hand + splayed `WingFinger` fan driven by one `WingFold_Ctrl`, with `Stretch To` patagium struts |
| **Serpentine / tentacle** (kraken, hydra, worm, mimic tongue, long tail) | Cylindrical all-quad rings (`12–24` around) with uniform ring spacing so coils never facet | `spline_ik_tentacle_rig`: $N$-bone `SPLINE_IK` (`VOLUME_PRESERVE`) on a 3D NURBS curve driven by `Hook` bones inside the same armature (true S-waves & coils, unlike single-arc `Copy Rotation`) |
| **Hexapod / arachnid / insectoid** (spider, scorpion, crab, mantis boss) | Separate rigid chitin segments (`coxa`, `femur`, `tibia`, `carapace`) + soft inter-segment membrane tubes; mandibles instead of lips | 6–8 radial calls to `add_monster_limb_ik` + `bind_rigid_osteoderms` (`1.0` single-bone weights on chitin shells so armor never rubber-bends) |
| **Multi-headed / multi-eyed / Eldritch** (cerberus, beholder, kaiju) | Sculpt symmetric parts first, then disable `symmetry` (`sculpt_begin(..., symmetry=None)`) for asymmetric growths; open extra neck/eye sockets | Branch multiple `spline_ik_tentacle_rig` necks from `Spine_2`; call `reptile_eye_assembly` once per eye socket (`Eye_0..K`); rigid horns/spikes via `bind_rigid_osteoderms` |

**Honest boundaries (what you still provide vs what these helpers do):**
- **Concept & silhouette:** likeness gates (`outline_match`, `clay-first.md`) still require reference views; views without pictures remain `"looked at, not measured"`.
- **Sculpted character:** code builds clean topology, UVs, shaders, eyes, fuzz, and rigs; primary/secondary monster anatomy still takes iterative `sculpt_strokes` + `turnaround_sheet` passes against your concept.
- **Simulation & gait cycles:** these helpers build **animation-ready control rigs** (IK, `Spline IK`, wing fold, `Action` claws, `Stretch To` muscles, rigid armor). Cloth/flesh FEM physics and multi-legged walk-cycle keyframes sit on top of the finished rig (`rig-for-animation.md`).

```python
# verified in 4.5.16 background: Spline-IK tentacles/necks, folding dragon/bat wings, N-leg quadruped/arachnid IK, and rigid osteoderms/armor
import bpy, math
from mathutils import Vector

def spline_ik_tentacle_rig(arm_ob, prefix, curve_pts, parent_bone="Pelvis", n_bones=8):
    """Add an S-curving tentacle / serpentine neck / tail to arm_ob using SPLINE_IK (VOLUME_PRESERVE)
    bound to a 3D NURBS curve whose control points are hooked to Pose-Mode control bones inside arm_ob."""
    pts = [Vector(p) for p in curve_pts]
    arm = arm_ob.data
    if "Tentacles" not in arm.collections:
        arm.collections.new("Tentacles")

    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    ctrl_names, chain_names = [], []
    for i, pt in enumerate(pts):
        cname = f"{prefix}_Ctrl_{i}"
        cb = eb.new(cname)
        cb.head = pt; cb.tail = pt + Vector((0.0, 0.0, 0.25))
        cb.use_deform = False
        if parent_bone and parent_bone in eb:
            cb.parent = eb[parent_bone]; cb.use_connect = False
        arm.collections["Tentacles"].assign(cb)
        ctrl_names.append(cname)

    # Distribute n_bones evenly along the polyline defined by pts
    cum = [0.0]
    for i in range(len(pts) - 1):
        cum.append(cum[-1] + (pts[i + 1] - pts[i]).length)
    total_len = max(cum[-1], 1e-6)

    def _sample_poly(frac):
        target = frac * total_len
        for i in range(len(pts) - 1):
            if cum[i + 1] >= target - 1e-9:
                seg = max(cum[i + 1] - cum[i], 1e-9)
                return pts[i].lerp(pts[i + 1], (target - cum[i]) / seg)
        return pts[-1].copy()

    prev = parent_bone if (parent_bone and parent_bone in eb) else None
    for b_i in range(n_bones):
        bname = f"{prefix}_{b_i:02d}"
        b = eb.new(bname)
        b.head = _sample_poly(b_i / n_bones)
        b.tail = _sample_poly((b_i + 1) / n_bones)
        b.use_deform = True
        if prev:
            b.parent = eb[prev]; b.use_connect = (b_i > 0)
        b.align_roll(Vector((0.0, 0.0, 1.0)))
        arm.collections["Tentacles"].assign(b)
        chain_names.append(bname)
        prev = bname
    bpy.ops.object.mode_set(mode="OBJECT")

    # Build 3D NURBS curve + Hook modifiers driven by the armature control bones
    cu = bpy.data.curves.new(f"{prefix}_Spline", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        sp.points[i].co = (pt.x, pt.y, pt.z, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    curve_ob = bpy.data.objects.new(f"{prefix}_Spline", cu)
    bpy.context.scene.collection.objects.link(curve_ob)

    bpy.context.view_layer.update()
    for i, cname in enumerate(ctrl_names):
        hm = curve_ob.modifiers.new(f"Hook_{i}", "HOOK")
        hm.object = arm_ob; hm.subtarget = cname
        hm.center = pts[i]
        hm.vertex_indices_set([i])
        bone_world = arm_ob.matrix_world @ arm_ob.pose.bones[cname].matrix
        hm.matrix_inverse = bone_world.inverted()

    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="POSE")
    sik = arm_ob.pose.bones[chain_names[-1]].constraints.new("SPLINE_IK")
    sik.target = curve_ob
    sik.chain_count = n_bones
    sik.xz_scale_mode = "VOLUME_PRESERVE"
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"curve": curve_ob, "controls": ctrl_names, "chain": chain_names}

def wing_patagium_rig(arm_ob, side="L", parent_bone="Spine_2", shoulder=(0.45, -2.0, 3.25), span=3.2, n_fingers=4):
    """Add a folding dragon/bat wing + Stretch-To patagium membrane struts driven by one WingFold_Ctrl bone."""
    sgn = 1.0 if side == "L" else -1.0
    sh = Vector(shoulder)
    elbow = sh + Vector((sgn * span * 0.28, 0.35 * span * 0.25, 0.22 * span))
    wrist = elbow + Vector((sgn * span * 0.34, -0.25 * span * 0.25, 0.18 * span))
    hand_tip = wrist + Vector((sgn * span * 0.10, -0.06 * span, 0.02 * span))

    arm = arm_ob.data
    if "Wings" not in arm.collections:
        arm.collections.new("Wings")
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    def _wb(nm, h, t, par=None, conn=False, defm=True):
        b = eb.new(nm); b.head = h; b.tail = t; b.use_deform = defm
        if par and par in eb:
            b.parent = eb[par]; b.use_connect = conn
        b.align_roll(Vector((0.0, 0.0, 1.0)))
        arm.collections["Wings"].assign(b)
        return b

    _wb(f"WingFold_Ctrl_{side}", sh + Vector((0.0, 0.0, 0.35)), sh + Vector((0.0, 0.0, 0.75)), par=parent_bone, defm=False)
    _wb(f"WingHumerus_{side}", sh, elbow, par=parent_bone)
    _wb(f"WingForearm_{side}", elbow, wrist, par=f"WingHumerus_{side}", conn=True)
    _wb(f"WingHand_{side}", wrist, hand_tip, par=f"WingForearm_{side}", conn=True)

    finger_names, mem_names = [], []
    prev_tip = sh + Vector((0.0, 0.85, -0.35))            # flank attachment anchor for innermost patagium panel
    flank_anchor = f"WingFlankAnchor_{side}"
    _wb(flank_anchor, prev_tip, prev_tip + Vector((0.0, 0.15, 0.0)), par=parent_bone, defm=False)
    prev_target_bone = flank_anchor
    for k in range(n_fingers):
        frac = k / max(1, n_fingers - 1)
        ang_sweep = math.radians(-15.0 + 75.0 * frac)
        f_len = span * (0.55 - 0.16 * frac)
        dir_vec = Vector((sgn * math.cos(ang_sweep), math.sin(ang_sweep), -0.18 - 0.25 * frac)).normalized()
        tip = hand_tip + dir_vec * f_len
        fname = f"WingFinger_{k}_{side}"
        tname = f"WingFingerTip_{k}_{side}"
        mname = f"WingMembrane_{k}_{side}"
        _wb(fname, hand_tip, tip, par=f"WingHand_{side}")
        _wb(tname, tip, tip + dir_vec * 0.08, par=fname, conn=True, defm=False)
        _wb(mname, tip, eb[prev_target_bone].head.copy(), par=fname)
        finger_names.append(fname); mem_names.append((mname, prev_target_bone))
        prev_target_bone = tname

    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_ob.pose.bones
    ctrl = f"WingFold_Ctrl_{side}"
    for bname, inf in ((f"WingForearm_{side}", 0.65), (f"WingHand_{side}", 0.80)):
        cr = pb[bname].constraints.new("COPY_ROTATION")
        cr.target = arm_ob; cr.subtarget = ctrl
        cr.mix_mode = "ADD"; cr.target_space = "LOCAL"; cr.owner_space = "LOCAL"; cr.influence = inf
    for k, fname in enumerate(finger_names):
        cr = pb[fname].constraints.new("COPY_ROTATION")
        cr.target = arm_ob; cr.subtarget = ctrl
        cr.mix_mode = "ADD"; cr.target_space = "LOCAL"; cr.owner_space = "LOCAL"
        cr.influence = 0.35 + 0.22 * k
    for mname, target_bone in mem_names:
        st = pb[mname].constraints.new("STRETCH_TO")
        st.target = arm_ob; st.subtarget = target_bone
        st.volume = "VOLUME_XZX"; st.bulge = 1.0
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"fold_ctrl": ctrl, "fingers": finger_names, "membranes": [m for m, _ in mem_names]}

def add_monster_limb_ik(arm_ob, prefix, joints_xyz, parent_bone="Pelvis", pole_offset=(0.0, -1.0, 0.0)):
    """Add a 2-bone (plantigrade/arachnid, 4 joint points) or 3-bone (digitigrade/unguligrade, 5 joint points) IK limb at any angle."""
    pts = [Vector(p) for p in joints_xyz]
    if len(pts) < 4:
        raise ValueError("joints_xyz needs >= 4 points: [root, mid..., ankle, foot_tip]")
    n_chain = len(pts) - 2
    arm = arm_ob.data
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    seg_names = []
    prev = parent_bone if (parent_bone and parent_bone in eb) else None
    for i in range(len(pts) - 1):
        bname = f"{prefix}_Foot" if i == n_chain else f"{prefix}_Seg_{i}"
        b = eb.new(bname); b.head = pts[i]; b.tail = pts[i + 1]; b.use_deform = True
        if prev:
            b.parent = eb[prev]; b.use_connect = (i > 0)
        b.align_roll(Vector((0.0, 0.0, 1.0)))
        seg_names.append(bname); prev = bname
    ik_b = eb.new(f"{prefix}_IK"); ik_b.head = pts[-2]; ik_b.tail = pts[-1]; ik_b.use_deform = False; ik_b.align_roll(Vector((0.0, 0.0, 1.0)))
    pole_pt = pts[1] + Vector(pole_offset)
    pl_b = eb.new(f"{prefix}_Pole"); pl_b.head = pole_pt; pl_b.tail = pole_pt + Vector((0.0, 0.0, 0.2)); pl_b.use_deform = False
    bpy.ops.object.mode_set(mode="POSE")
    ik = arm_ob.pose.bones[f"{prefix}_Foot"].constraints.new("IK")
    ik.target = arm_ob; ik.subtarget = f"{prefix}_IK"
    ik.pole_target = arm_ob; ik.pole_subtarget = f"{prefix}_Pole"; ik.pole_angle = math.radians(-90.0)
    ik.chain_count = n_chain; ik.iterations = 500; ik.use_tail = False
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"segments": seg_names, "ik_ctrl": f"{prefix}_IK", "pole_ctrl": f"{prefix}_Pole", "chain_count": n_chain}

def bind_rigid_osteoderms(arm_ob, plate_bone_pairs):
    """Bind horns, dorsal spikes, osteoderms, or insect carapace plates rigidly (1.0 single-bone weight, zero rubber bend)."""
    bound = 0
    for plate_ob, bone_name in plate_bone_pairs:
        plate_ob.vertex_groups.clear()
        vg = plate_ob.vertex_groups.new(name=bone_name)
        vg.add(list(range(len(plate_ob.data.vertices))), 1.0, "REPLACE")
        mod = next((m for m in plate_ob.modifiers if m.type == "ARMATURE"), None) or plate_ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_ob
        bound += 1
    return bound
```

---

## 8. Bulky-head support bones, stretchy hooked saliva, serpentine path-trailing, fascia/coat zones & procedural roar life (`[DN]`, `[MD]`, `[VG]`)

Watching the viewport, Outliner, Bone Constraints, Particle Properties, and Graph Editor panels across `7dKxq7KWQAs` (`[DN]`), `dumnJ78SicI` (`[MD]`), and `VRjQHAowu6o` (`[VG]`) adds five production creature workflows that transcripts miss or garble:

### 8.1 Hull-proximity child support bones fix `Automatic Weights` on bulky heads & carapaces `[DN 00:23–01:05]`

On bulbous alien domes, horned skulls, fat bellies, or wide carapaces (`alien_head`, `141,350` verts `[DN 01:01]`), a single centerline neck/head chain sits too far from the outer hull: Blender's bone-heat diffusion overlaps loosely across joints and shears the dome when rotating `-76.88°` `[DN 00:31–00:36]`. Instead of manual weight painting:
1. Place **dorsal, `3D Cursor`-mirrored lateral (`±X`), and ventral volume-support bone chains** just inside the outer hull `[DN 00:39–00:46]`.
2. Parent each support bone (`Keep Offset`, `use_connect=False`) directly to its corresponding `MAIN` centerline neck/skull bone (`6 -> 21` head bones), assign them to a hidden secondary bone collection, and set `armature.display_type = 'STICK'` `[DN 00:47–00:58]`.
3. Run `Automatic Weights` once: every hull region binds to its nearest support bone with crisp local islands `[DN 01:03]`, while animators key only the 3–4 `MAIN` bones `[DN 04:03]`.

### 8.2 Short `IK` chains beat spring add-ons at 60 fps (`Tongue` S-buckle & cheek mandibles) `[DN 01:12–02:16]`

Spring/jiggle add-ons (`Wiggle 2`: `Mass 1.0`, `Stiff 600 -> 100`, `Damp 1.0`, `Quality 12 -> 2` `[DN 01:15–01:29]`) step poorly at **60 fps** during violent head snaps and cannot flare tendrils outward on cue during a scream. Replace them with short `IK` chains + unparented tip targets:
- **4-bone `Tongue` `IK` `[DN 01:52–01:55]`:** pulling the single vertical tip target forward straightens and stretches the tongue out of the jaws; pushing that same target backward (`+8.4 cm Y/Z`) buckles the 4-bone chain automatically into a natural intra-oral **S-wave**.
- **2-to-3-bone lateral cheek/gill mandible & chin-feeler `IK`s `[DN 01:33–01:45, 01:58–02:12]`:** hinge toothed predator side-flaps (auto-captioned `"IS"` in the transcript, visibly `IK` on screen) flush when closed or flared wide during a roar.

```python
# verified in 4.5.16 background: hull-proximity child support bones for bulky heads + extensible/S-buckling tongue & cheek-flap IK
import bpy
from mathutils import Vector

def add_volume_support_bones(arm_ob, main_chain, radial_offsets, collection_name="SupportBones"):
    """Place dorsal, mirrored lateral, and ventral child deform bones near a bulky head/carapace hull and parent
    each (Keep Offset) to its matching MAIN centerline bone so Automatic Weights partitions cleanly [DN 00:39-01:03].
    radial_offsets: list of (dx, dz) hull offsets; dx != 0 is mirrored across +-X automatically."""
    arm = arm_ob.data
    arm.display_type = "STICK"
    supp_coll = arm.collections.get(collection_name) or arm.collections.new(collection_name)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    created = []
    expanded = []
    for k, (dx, dz) in enumerate(radial_offsets):
        expanded.append((f"Sup_{k}_L" if abs(dx) > 1e-5 else f"Sup_{k}", Vector((dx, 0.0, dz))))
        if abs(dx) > 1e-5:
            expanded.append((f"Sup_{k}_R", Vector((-dx, 0.0, dz))))

    for tag, off in expanded:
        for i, mname in enumerate(main_chain):
            mb = eb[mname]
            sb = eb.new(f"{mname}_{tag}")
            sb.head = mb.head + off
            sb.tail = mb.tail + off
            sb.parent = mb
            sb.use_connect = False
            sb.use_deform = True
            sb.align_roll(Vector((0.0, 0.0, 1.0)))
            supp_coll.assign(sb)
            created.append(sb.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    return created

def add_stretchy_tongue_and_flap_ik(arm_ob, head_bone="Head", jaw_bone="Jaw",
                                    tongue_pts=((0.0, -3.6, 3.35), (0.0, -3.85, 3.36), (0.0, -4.10, 3.35), (0.0, -4.35, 3.33), (0.0, -4.58, 3.30)),
                                    flap_pts_l=((0.30, -3.75, 3.45), (0.36, -3.98, 3.40), (0.33, -4.20, 3.36))):
    """Add a 4-bone S-buckling/stretchy Tongue IK chain [DN 01:52-01:55] and mirrored 2-bone lateral cheek/gill
    mandible flap IK chains [DN 01:58-02:12] into a 'Mouth' bone collection."""
    arm = arm_ob.data
    m_coll = arm.collections.get("Mouth") or arm.collections.new("Mouth")
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    t_pts = [Vector(p) for p in tongue_pts]
    t_names = []
    prev = eb[jaw_bone] if jaw_bone in eb else None
    for i in range(len(t_pts) - 1):
        b = eb.new(f"Tongue_{i}")
        b.head = t_pts[i]; b.tail = t_pts[i + 1]
        # Subtle upward rest arc so pushing Tongue_IK backward buckles cleanly into an S-wave
        if i == 1:
            b.tail.z += 0.015
        elif i == 2:
            b.head.z += 0.015; b.tail.z -= 0.010
        elif i == 3:
            b.head.z -= 0.010
        if prev:
            b.parent = prev; b.use_connect = (i > 0)
        b.align_roll(Vector((0.0, 0.0, 1.0)))
        m_coll.assign(b); t_names.append(b.name); prev = b
    t_ik = eb.new("Tongue_IK")
    t_ik.head = t_pts[-1]; t_ik.tail = t_pts[-1] + Vector((0.0, 0.14, 0.0))
    t_ik.align_roll(Vector((0.0, 0.0, 1.0)))
    t_ik.use_deform = False
    if jaw_bone in eb:
        t_ik.parent = eb[jaw_bone]; t_ik.use_connect = False
    m_coll.assign(t_ik)

    flap_ctrls = []
    f_pts = [Vector(p) for p in flap_pts_l]
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        pts_s = [Vector((p.x * sgn, p.y, p.z)) for p in f_pts]
        f_prev = eb[head_bone] if head_bone in eb else None
        f_chain = []
        for j in range(len(pts_s) - 1):
            fb = eb.new(f"CheekFlap_{j}_{side}")
            fb.head = pts_s[j]; fb.tail = pts_s[j + 1]
            if f_prev:
                fb.parent = f_prev; fb.use_connect = (j > 0)
            fb.align_roll(Vector((0.0, 0.0, 1.0)))
            m_coll.assign(fb); f_chain.append(fb.name); f_prev = fb
        fk = eb.new(f"CheekFlap_IK_{side}")
        fk.head = pts_s[-1]; fk.tail = pts_s[-1] + Vector((0.0, 0.12, 0.0))
        fk.align_roll(Vector((0.0, 0.0, 1.0)))
        fk.use_deform = False
        if head_bone in eb:
            fk.parent = eb[head_bone]; fk.use_connect = False
        m_coll.assign(fk); flap_ctrls.append((f_chain[-1], fk.name, len(f_chain)))

    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_ob.pose.bones
    for tn in t_names:
        pb[tn].ik_stretch = 0.25
    ik_t = pb[t_names[-1]].constraints.new("IK")
    ik_t.target = arm_ob; ik_t.subtarget = "Tongue_IK"
    ik_t.chain_count = len(t_names); ik_t.use_stretch = True; ik_t.iterations = 500
    for tip_b, ctrl_b, c_len in flap_ctrls:
        ik_f = pb[tip_b].constraints.new("IK")
        ik_f.target = arm_ob; ik_f.subtarget = ctrl_b
        ik_f.chain_count = c_len; ik_f.iterations = 300
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"tongue_chain": t_names, "tongue_ik": "Tongue_IK", "flap_iks": [c for _, c, _ in flap_ctrls]}
```

---

### 8.3 Simulation-free stretchy saliva (`2×2×2` hooked `Lattice` + 2D breath `Noise` + throat `Spit emitter`) `[DN 02:29–03:25]`

Rigging dozens of thin sculpted saliva strands with individual bones or fluid physics is fragile. DemNikoArt's setup (`Saliva.002` collection `[DN 02:31–03:25]`) runs in real time at 60 fps:
1. **One `2×2×2` `Lattice` (`U=2, V=2, W=2`) wraps all saliva strands `[DN 02:31–02:50]`.** `Hook` the upper 4 lattice points (`W=1`) to `Empty_Saliva_Top` (Bone-parented to upper skull `Bone.001`) and the lower 4 points (`W=0`) to `Empty_Saliva_Bottom` (Bone-parented to lower jaw `Bone.004`). Closing the mouth squashes the strands inside the teeth; dropping the jaw stretches all strands across the gape simultaneously.
2. **Two non-collinear breath-bowed shape keys + phase-offset windowed F-Curve `Noise` `[DN 03:02–03:16]`.** Read directly from the Graph Editor during an un-narrated stretch: `Key 1` (bowed forward) carries `Noise` (`Scale = 4.000`, `Strength = 0.707`, `Offset = 0.000`, `Restrict Frame Range: Start 294, End 373, Blend Out 20`), while `Key 2` (bowed obliquely) carries a **phase-shifted** `Noise` (`Scale = 4.745`, `Strength = 1.333`, `Offset = -24.473`, `Start 294, End 373, Blend Out 20`) so strands whip in 2D turbulence only during the scream.
3. **Hidden oral `Spit emitter` strip `[DN 03:21–03:25]`.** Place a small planar strip behind the tongue with a `PARTICLE_SYSTEM` (`Render As: Object`, `Instance Object: Icosphere`, `Scale = 0.152–0.197`, `Scale Randomness = 1.000`, `Show Emitter` off via `show_instancer_for_render = False`) active across `[roar_start, roar_end]`.

```python
# verified in 4.5.16 background: 2x2x2 jaw-hooked saliva Lattice + dual phase-offset breath Noise shape keys + hidden Spit emitter
import bpy
import numpy as np
from mathutils import Matrix, Vector

def build_hooked_saliva_rig(arm_ob, saliva_ob, upper_bone="Head", lower_bone="Jaw",
                            roar_range=(294, 373), add_spit_emitter=True):
    """Wrap saliva_ob in a 2x2x2 Lattice hooked to upper_bone and lower_bone via Bone-parented Empties [DN 02:31-02:50],
    add 2D breath-flutter shape keys with phase-offset restricted-range Noise [DN 03:02-03:16], and add a hidden throat Spit emitter [DN 03:21-03:25]."""
    bpy.context.view_layer.update()
    w_pts = np.array([tuple(saliva_ob.matrix_world @ v.co) for v in saliva_ob.data.vertices], dtype=np.float64)
    mn = w_pts.min(axis=0) - np.array([0.02, 0.02, 0.01])
    mx = w_pts.max(axis=0) + np.array([0.02, 0.02, 0.01])
    center = Vector(((mn + mx) * 0.5).tolist())
    size = Vector((np.maximum(mx - mn, 0.04)).tolist())

    # 1. 2D breath-bowed shape keys BEFORE lattice deformation, driven by phase-offset F-Curve Noise
    if not saliva_ob.data.shape_keys:
        saliva_ob.shape_key_add(name="Basis")
    sk1 = saliva_ob.shape_key_add(name="Key_Breath_Fwd")
    sk2 = saliva_ob.shape_key_add(name="Key_Breath_Side")
    z_lo, z_hi = float(mn[2]), float(mx[2])
    z_span = max(1e-5, z_hi - z_lo)
    inv_sal = saliva_ob.matrix_world.inverted().to_3x3()
    fwd_l = inv_sal @ Vector((0.0, -0.08 * size.z, 0.0))
    side_l = inv_sal @ Vector((0.06 * size.z, -0.04 * size.z, 0.0))
    for i, v in enumerate(saliva_ob.data.vertices):
        wz = w_pts[i, 2]
        arch = float(np.sin(np.pi * np.clip((wz - z_lo) / z_span, 0.0, 1.0)))
        sk1.data[i].co = v.co + fwd_l * arch
        sk2.data[i].co = v.co + side_l * arch

    for sk, sc, st, off in ((sk1, 4.0, 0.707, 0.0), (sk2, 4.745, 1.333, -24.473)):
        sk.value = 0.0
        sk.keyframe_insert("value", frame=1)
    sk_act = saliva_ob.data.shape_keys.animation_data.action
    for fc, (sc, st, off) in zip(sk_act.fcurves, ((4.0, 0.707, 0.0), (4.745, 1.333, -24.473))):
        nm = fc.modifiers.new("NOISE")
        nm.scale = sc; nm.strength = st; nm.offset = off
        nm.use_restricted_range = True
        nm.frame_start = float(roar_range[0]); nm.frame_end = float(roar_range[1])
        nm.blend_in = 0.0; nm.blend_out = 20.0

    # 2. 2x2x2 Lattice + Bone-parented Top & Bottom Hook Empties
    lat = bpy.data.lattices.new("Saliva_Lattice")
    lat.points_u = lat.points_v = lat.points_w = 2
    lat_ob = bpy.data.objects.new("Saliva_Lattice", lat)
    lat_ob.location = center; lat_ob.scale = size
    bpy.context.scene.collection.objects.link(lat_ob)
    bpy.context.view_layer.update()

    def _bone_parent_empty(ename, world_loc, bname):
        emp = bpy.data.objects.new(ename, None)
        emp.empty_display_size = 0.06
        bpy.context.scene.collection.objects.link(emp)
        pb = arm_ob.pose.bones[bname]
        tail_mat = arm_ob.matrix_world @ Matrix.Translation(pb.tail - pb.head) @ pb.matrix
        emp.parent = arm_ob; emp.parent_type = "BONE"; emp.parent_bone = bname
        emp.matrix_parent_inverse = tail_mat.inverted()
        emp.matrix_world = Matrix.Translation(world_loc)
        return emp

    emp_top = _bone_parent_empty("Empty_Saliva_Top", (center.x, center.y, mx[2]), upper_bone)
    emp_bot = _bone_parent_empty("Empty_Saliva_Bottom", (center.x, center.y, mn[2]), lower_bone)
    bpy.context.view_layer.update()

    top_idx = [i for i, p in enumerate(lat.points) if p.co_deform.z > 0.0]
    bot_idx = [i for i, p in enumerate(lat.points) if p.co_deform.z < 0.0]
    for hname, emp, idxs in (("Hook_Top", emp_top, top_idx), ("Hook_Bottom", emp_bot, bot_idx)):
        hk = lat_ob.modifiers.new(hname, "HOOK")
        hk.object = emp
        hk.vertex_indices_set(idxs)
        hk.matrix_inverse = emp.matrix_world.inverted()

    lm = saliva_ob.modifiers.new("SalivaStretch", "LATTICE")
    lm.object = lat_ob

    emitter_ob = None
    if add_spit_emitter:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.015, location=(0.0, 0.0, -10.0))
        drop_ob = bpy.context.active_object; drop_ob.name = "Spit_Droplet"; drop_ob.hide_viewport = True; drop_ob.hide_render = True
        bpy.ops.mesh.primitive_plane_add(size=max(0.05, size.x * 0.6), location=center + Vector((0.0, size.y * 0.35, 0.0)))
        emitter_ob = bpy.context.active_object; emitter_ob.name = "Spit_Emitter"
        emitter_ob.show_instancer_for_render = False
        emitter_ob.show_instancer_for_viewport = False
        pb = arm_ob.pose.bones[upper_bone]
        tail_mat = arm_ob.matrix_world @ Matrix.Translation(pb.tail - pb.head) @ pb.matrix
        emitter_ob.parent = arm_ob; emitter_ob.parent_type = "BONE"; emitter_ob.parent_bone = upper_bone
        emitter_ob.matrix_parent_inverse = tail_mat.inverted()
        ps = emitter_ob.modifiers.new("SpitBurst", "PARTICLE_SYSTEM").particle_system.settings
        ps.count = 120; ps.frame_start = float(roar_range[0]); ps.frame_end = float(roar_range[1]); ps.lifetime = 35.0
        ps.normal_factor = 3.5; ps.render_type = "OBJECT"; ps.instance_object = drop_ob
        ps.particle_size = 0.17; ps.size_random = 1.0

    return {"lattice": lat_ob, "empty_top": emp_top, "empty_bottom": emp_bot, "spit_emitter": emitter_ob}
```

---

### 8.4 Modular armor sub-meshes & single-lead serpentine path-trailing (`Leviathan` rig) `[MD 00:00–00:56]`

Meta Dumplings' silent `Leviathan Test Rig` (`Blender 4.5.3`, 60 fps `[MD 00:00–00:56]`) shows two structural rules for long armored sea monsters, dragons, centipedes, and wyrms:
1. **Keep overlapping carapace plates, dorsal spines, gill frills, pectoral flippers, and tail flukes as separate sub-meshes (`15+` `Lev*` objects under `LEVI`) `[MD 00:00, 00:22, 00:41]`.** Binding segmented plates to individual vertebral bones (`bind_rigid_osteoderms`) lets armor fan apart on outer arcs and shingle cleanly on inner arcs through 180° hairpin turns without rubbery skin distortion.
2. **One anterior head control (`Bone`) with a toggleable `Follow Path` constraint drives the whole body `[MD 00:03–00:55]`.** On screen, `Bone` carries a `Follow Path` bone constraint (`Offset = 0.00`, `Up = Z`) muted during freehand steering tests (`Dx = -2.928 m` `[MD 00:08]`), while every trailing vertebral segment and banking pectoral fin follows the exact 3D trajectory traced by the head. For scripted `bpy` animation, sample the lead bone's world-space path by **arc-length lag** $s - i \cdot L_{\text{seg}}$ so every spine bone tracks the head's wake without twist lock, and roll the pectoral fins proportionally to lateral turn curvature.

```python
# verified in 4.5.16 background: single-lead Leviathan rig (toggleable Follow Path + arc-length path-trailing spine & banking fins)
import bpy, math
import numpy as np
from mathutils import Matrix, Vector

def serpentine_leviathan_rig(name="LEVI", n_segments=12, seg_len=0.45, fin_span=0.85, path_points=None):
    """Build a single-lead serpentine/aquatic rig matching [MD 00:00-00:56]: anterior lead 'Bone' with a toggleable
    Follow Path constraint, disconnected world-space spine segments for twist-free trajectory trailing, and pectoral fins."""
    arm = bpy.data.armatures.new(name)
    arm_ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(arm_ob)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    lead = eb.new("Bone")
    lead.head = Vector((0.0, 0.0, 0.0)); lead.tail = Vector((0.0, -seg_len * 0.8, 0.0))
    lead.use_deform = True; lead.align_roll(Vector((0.0, 0.0, 1.0)))

    segs = []
    for i in range(n_segments):
        sb = eb.new(f"Spine_{i:02d}")
        sb.head = Vector((0.0, i * seg_len, 0.0))
        sb.tail = Vector((0.0, (i + 1) * seg_len, 0.0))
        sb.use_deform = True; sb.align_roll(Vector((0.0, 0.0, 1.0)))
        segs.append(sb.name)

    fins = []
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        fb = eb.new(f"PecFin_{side}")
        fb.head = Vector((0.18 * sgn, seg_len * 1.1, -0.05))
        fb.tail = Vector(((0.18 + fin_span) * sgn, seg_len * 1.6, -0.18))
        fb.parent = eb["Spine_01"]; fb.use_connect = False; fb.use_deform = True
        fb.align_roll(Vector((0.0, 0.0, 1.0)))
        fins.append(fb.name)

    bpy.ops.object.mode_set(mode="OBJECT")
    curve_ob = None
    if path_points:
        cu = bpy.data.curves.new(f"{name}_SwimPath", "CURVE")
        cu.dimensions = "3D"; cu.use_path = True
        sp = cu.splines.new("NURBS")
        sp.points.add(len(path_points) - 1)
        for idx, pt in enumerate(path_points):
            sp.points[idx].co = (pt[0], pt[1], pt[2], 1.0)
        sp.use_endpoint_u = True; sp.order_u = min(4, len(path_points))
        curve_ob = bpy.data.objects.new(f"{name}_SwimPath", cu)
        bpy.context.scene.collection.objects.link(curve_ob)
        fp = arm_ob.pose.bones["Bone"].constraints.new("FOLLOW_PATH")
        fp.name = "Follow Path"; fp.target = curve_ob; fp.up_axis = "UP_Z"; fp.mute = True

    return {"rig": arm_ob, "lead": "Bone", "segments": segs, "fins": fins, "path": curve_ob}

def bake_serpentine_follow_leader(arm_ob, frame_start, frame_end, seg_len=0.45, bank_gain=0.65):
    """Bake deterministic follow-the-leader swimming onto Spine_00..N-1 and banking PecFin_L/R from any keyframed
    or Follow-Path motion of 'Bone' [MD 00:05-00:56]. Each segment samples the head's 3D wake by arc-length lag."""
    scene = bpy.context.scene
    segs = sorted(b.name for b in arm_ob.data.bones if b.name.startswith("Spine_"))
    total_chain = len(segs) * seg_len

    # Seed initial straight rest wake behind frame_start head position so frame 1 starts fully extended along +Y
    scene.frame_set(frame_start)
    dg = bpy.context.evaluated_depsgraph_get()
    p0 = (arm_ob.evaluated_get(dg).matrix_world @ arm_ob.evaluated_get(dg).pose.bones["Bone"].head).copy()
    history = [p0 + Vector((0.0, total_chain + seg_len, 0.0)), p0]

    inv_arm = arm_ob.matrix_world.inverted()
    for f in range(frame_start, frame_end + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        head_w = (arm_ob.evaluated_get(dg).matrix_world @ arm_ob.evaluated_get(dg).pose.bones["Bone"].head).copy()
        if (head_w - history[-1]).length > 1e-5:
            history.append(head_w)

        # Cumulative arc-length backward from newest head sample history[-1]
        pts_rev = list(reversed(history))
        cum = [0.0]
        for a, b in zip(pts_rev[:-1], pts_rev[1:]):
            cum.append(cum[-1] + (b - a).length)

        def _sample_at_lag(dist_lag):
            if dist_lag <= 0.0:
                return pts_rev[0].copy()
            for idx in range(len(cum) - 1):
                if cum[idx] <= dist_lag <= cum[idx + 1]:
                    span = max(1e-8, cum[idx + 1] - cum[idx])
                    return pts_rev[idx].lerp(pts_rev[idx + 1], (dist_lag - cum[idx]) / span)
            return pts_rev[-1].copy()

        joints_w = [_sample_at_lag(k * seg_len) for k in range(len(segs) + 1)]
        for i, sname in enumerate(segs):
            h_l = inv_arm @ joints_w[i]
            t_l = inv_arm @ joints_w[i + 1]
            y_axis = (t_l - h_l).normalized() if (t_l - h_l).length > 1e-6 else Vector((0.0, 1.0, 0.0))
            up_ref = Vector((0.0, 0.0, 1.0)) if abs(y_axis.z) < 0.98 else Vector((1.0, 0.0, 0.0))
            x_axis = y_axis.cross(up_ref).normalized()
            z_axis = x_axis.cross(y_axis).normalized()
            mat = Matrix((
                (x_axis.x, y_axis.x, z_axis.x, h_l.x),
                (x_axis.y, y_axis.y, z_axis.y, h_l.y),
                (x_axis.z, y_axis.z, z_axis.z, h_l.z),
                (0.0, 0.0, 0.0, 1.0),
            ))
            pb = arm_ob.pose.bones[sname]
            pb.matrix = mat
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)

        # Passive pectoral fin banking proportional to lateral turn between Spine_00 and Spine_02 [MD 00:14, 00:46]
        if len(joints_w) >= 3:
            d0 = (joints_w[0] - joints_w[1]).normalized()
            d1 = (joints_w[1] - joints_w[2]).normalized()
            turn_sign = d0.cross(d1).z + 0.5 * d0.cross(d1).y
            bank = max(-0.6, min(0.6, turn_sign * bank_gain * 3.0))
            for side, sgn in (("L", 1.0), ("R", -1.0)):
                fn = f"PecFin_{side}"
                if fn in arm_ob.pose.bones:
                    fpb = arm_ob.pose.bones[fn]
                    fpb.rotation_mode = "XYZ"
                    fpb.rotation_euler = (0.0, bank * sgn, -0.35 * bank)
                    fpb.keyframe_insert("rotation_euler", frame=f)
    return len(segs)
```

---

### 8.5 Quadruped fascia skin-slide bridges & multi-zone mammal fur coats `[VG 00:19–00:47]`

VFX Grace's wolf breakdown (`VRjQHAowu6o`) shows why furry quadrupeds fail when rigged like bare mannequins or groomed with one hair system:
- **Axilla and groin fascia bridge deformers `[VG 00:30, 00:45]`:** alongside internal `Stretch To` thigh/shoulder muscle bellies, add `Stretch To` **fascia skin-web bones** spanning mid-humerus to sternum/ribcage (axillary fold) and mid-femur/stifle to flank (flank fold) so loose mammal skin slides across limb-trunk triangles during full gallop extension `[VG 00:34]`.
- **Partition fur into anatomical coat zones with emitter clearance `[VG 00:19–00:25, 00:41–00:47]`:** `Wolf_Body` splits its groom into `Hair_Head_A..G` (short facial fur), `Hair_Neck_A..B` (long overlapping cervical ruff/cape), `Hair_Leg_A..D` (tight anterior shin fur + posterior feathering), flank coat, and bushy tail, combed over cross-contour fur-flow guides (`[VG 00:41]`) with **`Deflect Emitter` (`Distance 0.1 m` `[VG 00:42]`)** so strands never sink into skin.

```python
# verified in 4.5.16 background: axilla/stifle Stretch-To fascia skin-slide bridges + multi-zone Hair Curves mammal coat
import bpy
from mathutils import Vector

def add_fascia_web_and_zone_groom(body_ob, arm_ob, fascia_specs, coat_zones):
    """Add Stretch-To fascia skin-slide bridge bones across limb-trunk junctions [VG 00:30, 00:45] and create
    separate vertex-masked Hair Curves coat objects per anatomical mammal fur zone [VG 00:19-00:25, 00:42, 00:47].
    fascia_specs: [(name, origin_bone, origin_head_tail_t, target_bone), ...]
    coat_zones:   [(zone_name, predicate_world_xyz, length_m, radius_m, melanin), ...]"""
    arm = arm_ob.data
    f_coll = arm.collections.get("Fascia") or arm.collections.new("Fascia")
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    bridge_names = []
    for fname, orig_b, t_fac, tgt_b in fascia_specs:
        ob_src, ob_dst = eb[orig_b], eb[tgt_b]
        p_start = ob_src.head.lerp(ob_src.tail, t_fac)
        p_end = ob_dst.head.copy()
        fb = eb.new(fname)
        fb.head = p_start; fb.tail = p_end
        fb.parent = ob_src; fb.use_connect = False; fb.use_deform = True
        fb.align_roll(Vector((0.0, 0.0, 1.0)))
        f_coll.assign(fb)
        bridge_names.append((fname, tgt_b))

    bpy.ops.object.mode_set(mode="POSE")
    for fname, tgt_b in bridge_names:
        st = arm_ob.pose.bones[fname].constraints.new("STRETCH_TO")
        st.target = arm_ob; st.subtarget = tgt_b
        st.volume = "VOLUME_XZX"; st.bulge = 0.65
    bpy.ops.object.mode_set(mode="OBJECT")

    mw = body_ob.matrix_world
    mw3_inv = mw.inverted().to_3x3()
    created_grooms = {}
    for zname, pred, length_m, radius_m, melanin in coat_zones:
        vg = body_ob.vertex_groups.get(zname) or body_ob.vertex_groups.new(name=zname)
        zone_polys = []
        for poly in body_ob.data.polygons:
            cw = mw @ poly.center
            if pred(cw):
                zone_polys.append(poly)
                vg.add(list(poly.vertices), 1.0, "REPLACE")
        if not zone_polys:
            continue

        bpy.ops.object.select_all(action="DESELECT")
        body_ob.select_set(True)
        bpy.context.view_layer.objects.active = body_ob
        bpy.ops.object.curves_empty_hair_add()
        fur_ob = bpy.context.object
        fur_ob.name = zname
        curves = fur_ob.data
        curves.name = zname
        inv_fur = fur_ob.matrix_world.inverted()

        n_guides = len(zone_polys)
        n_pts = 5
        curves.add_curves([n_pts] * n_guides)
        pts = curves.points
        # Deflect strands smoothly backward (+Y) while maintaining positive normal clearance above skin [VG 00:42]
        flow_back = mw3_inv @ Vector((0.0, 1.0, -0.15)).normalized()
        k = 0
        for poly in zone_polys:
            root = poly.center.copy()
            nrm = poly.normal.normalized()
            for s in range(n_pts):
                u = s / (n_pts - 1)
                offset = nrm * (length_m * (0.35 * u + 0.20 * (u ** 0.6))) + flow_back * (length_m * 0.78 * (u ** 1.35))
                pts[k].position = inv_fur @ (mw @ (root + offset))
                pts[k].radius = radius_m * (1.0 - 0.85 * u)
                k += 1
        curves.update_tag()
        bpy.ops.object.select_all(action="DESELECT")
        fur_ob.select_set(True)
        bpy.context.view_layer.objects.active = fur_ob
        bpy.ops.curves.snap_curves_to_surface(attach_mode="NEAREST")

        mat = bpy.data.materials.new(f"Mat_{zname}")
        mat.use_nodes = True
        nt = mat.node_tree; nodes, links = nt.nodes, nt.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        hair = nodes.new("ShaderNodeBsdfHairPrincipled")
        if hasattr(hair, "model"):
            hair.model = "CHIANG"
        hair.parametrization = "MELANIN"
        hair.inputs["Melanin"].default_value = melanin
        hair.inputs["Melanin Redness"].default_value = 0.25
        hair.inputs["Roughness"].default_value = 0.28
        hair.inputs["Radial Roughness"].default_value = 0.35
        links.new(hair.outputs["BSDF"], out.inputs["Surface"])
        curves.materials.append(mat)
        created_grooms[zname] = fur_ob

    return {"fascia_bridges": [b for b, _ in bridge_names], "groom_zones": created_grooms}
```

---

### 8.6 Two-tier F-Curve `Noise`, frame-offset damped neck shake, saccadic eye leads & eye `Light Linking` `[DN 04:03–05:25]`

DemNikoArt's Graph Editor breakdown (`[DN 04:05–05:10]`) layers four procedural/semi-procedural animation passes onto a clean primary pose pass:
1. **Continuous living idle (`Scale = 50.0`, `Strength = 0.05`) `[DN 04:05–04:20]`:** an ultra-stretched, low-amplitude Quaternion `Noise` modifier across the whole shot prevents the head and jaw from ever freezing robotic-still.
2. **Windowed roar strain tremor (`Scale = 5.0`, `Strength = 0.05`, `Restrict Frame Range`) `[DN 04:31–04:46]`:** stack a second `Noise` modifier (`Offset = 4.76`, `Start = 299.3`, `End = 408.5`, `Blend In = 5.0`, `Out = 33.25`) on jaw/head rotations **and** on the XYZ Location channels of appendage IK targets so feelers and mandibles vibrate violently at 60 fps only during the scream.
3. **Frame-offset decaying neck shake `[DN 04:47–04:57]`:** key an 8-extrema exponentially decaying Y-Quaternion oscillation after the roar on the proximal neck bone, copy it down the `MAIN` neck/head chain, and shift keyframes forward by `~6–10` frames per bone for a fluid whip relaxation wave.
4. **Saccadic eyes lead head turns + dedicated eye `Light Linking` `[DN 05:01–05:25]`:** key sharp 3-to-6-frame step-hold gaze jumps **several frames ahead** of each head turn (`eyes show intention first`), and link a dedicated `light_eyes` specular light (`light.light_linking.receiver_collection`) exclusively to the eye objects so dark EEVEE/Cycles fog shots keep crisp wet eye glints.

```python
# verified in 4.5.16 background: two-tier idle/roar F-Curve Noise, frame-offset damped neck shake, saccadic eye leads, and eye Light Linking
import bpy, math

def layer_creature_life_and_shake(arm_ob, neck_chain, jaw_bone, ik_targets=(), eye_ob=None,
                                  idle_scale=50.0, idle_strength=0.05,
                                  roar_range=(299, 409), roar_scale=5.0, roar_strength=0.05,
                                  shake_start=465, shake_frames=120, frame_lag=8,
                                  gaze_beats=((60, 0.35), (140, -0.40), (240, 0.0)), eye_lead_frames=5):
    """Apply continuous Scale-50 idle Noise + windowed Scale-5 roar tremor [DN 04:05-04:46], copy a decaying
    8-extrema Y-Quaternion shake down neck_chain with frame_lag offset per bone [DN 04:47-04:57], key saccadic
    eye jumps leading head turns, and attach a Light-Linked eye glint light [DN 05:01-05:10]."""
    pb = arm_ob.pose.bones
    main_rot_bones = list(neck_chain) + ([jaw_bone] if jaw_bone in pb else [])
    for bname in main_rot_bones:
        pb[bname].rotation_mode = "QUATERNION"
        pb[bname].keyframe_insert("rotation_quaternion", frame=1)
    for tname in ik_targets:
        if tname in pb:
            pb[tname].keyframe_insert("location", frame=1)

    # Frame-offset 8-extrema exponentially decaying Y-Quaternion head shake [DN 04:47-04:57]
    extrema = [(0.0, 0.0), (0.10, -0.22), (0.22, 0.34), (0.35, -0.21), (0.48, 0.12),
               (0.62, -0.08), (0.76, 0.04), (0.88, -0.02), (1.0, 0.0)]
    for idx, bname in enumerate(neck_chain):
        lag = idx * frame_lag
        atten = 0.85 ** idx
        for frac, val in extrema:
            fr = int(round(shake_start + lag + frac * shake_frames))
            q = pb[bname].rotation_quaternion.copy()
            q.y = val * atten
            pb[bname].rotation_quaternion = q
            pb[bname].keyframe_insert("rotation_quaternion", frame=fr)
        pb[bname].rotation_quaternion = (1.0, 0.0, 0.0, 0.0)

    act = arm_ob.animation_data.action
    noise_count = 0
    for fc in act.fcurves:
        # Continuous living idle + stacked roar tremor on MAIN Quaternion X/Y/Z components (indices 1..3)
        if any(f'pose.bones["{bn}"].rotation_quaternion' in fc.data_path for bn in main_rot_bones) and fc.array_index in (1, 2, 3):
            n_idle = fc.modifiers.new("NOISE")
            n_idle.scale = idle_scale; n_idle.strength = idle_strength
            n_roar = fc.modifiers.new("NOISE")
            n_roar.scale = roar_scale; n_roar.strength = roar_strength; n_roar.offset = 4.76 + fc.array_index * 3.1
            n_roar.use_restricted_range = True
            n_roar.frame_start = float(roar_range[0]); n_roar.frame_end = float(roar_range[1])
            n_roar.blend_in = 5.0; n_roar.blend_out = 33.25
            noise_count += 2
        # Windowed 60 fps scream jitter on appendage IK target XYZ locations [DN 04:38-04:46]
        elif any(f'pose.bones["{tn}"].location' in fc.data_path for tn in ik_targets):
            n_ik = fc.modifiers.new("NOISE")
            n_ik.scale = roar_scale * 0.8; n_ik.strength = roar_strength * 0.6; n_ik.offset = 11.3 * (fc.array_index + 1)
            n_ik.use_restricted_range = True
            n_ik.frame_start = float(roar_range[0]); n_ik.frame_end = float(roar_range[1])
            n_ik.blend_in = 5.0; n_ik.blend_out = 20.0
            noise_count += 1

    eye_light = None
    if eye_ob is not None:
        eye_ob.display_bounds_type = "BOX"; eye_ob.show_bounds = True
        eye_ob.rotation_mode = "XYZ"
        prev_yaw = 0.0
        eye_ob.rotation_euler = (0.0, 0.0, 0.0)
        eye_ob.keyframe_insert("rotation_euler", frame=1)
        for head_frame, yaw_rad in gaze_beats:
            jump_start = max(2, head_frame - eye_lead_frames - 4)
            jump_end = max(3, head_frame - eye_lead_frames)
            eye_ob.rotation_euler = (0.0, 0.0, prev_yaw)
            eye_ob.keyframe_insert("rotation_euler", frame=jump_start)
            eye_ob.rotation_euler = (0.0, 0.0, yaw_rad)
            eye_ob.keyframe_insert("rotation_euler", frame=jump_end)
            prev_yaw = yaw_rad

        lt_data = bpy.data.lights.new("light_eyes_glint", "SPOT")
        lt_data.energy = 25.0
        eye_light = bpy.data.objects.new("light_eyes_glint", lt_data)
        eye_light.location = eye_ob.matrix_world.translation + Vector((0.35, -0.85, 0.25))
        bpy.context.scene.collection.objects.link(eye_light)
        eye_coll = bpy.data.collections.get("EyeLightTargets") or bpy.data.collections.new("EyeLightTargets")
        if eye_ob.name not in eye_coll.objects:
            eye_coll.objects.link(eye_ob)
        eye_light.light_linking.receiver_collection = eye_coll

    return {"noise_modifiers": noise_count, "eye_light": eye_light}
```
