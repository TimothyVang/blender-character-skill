# Sculpt brushes & mouse-free equivalents (Blender 4.3+ Brush Asset Shelf)

Sources studied visually frame-by-frame:
- **Grant Abbitt ([Gabbitt](https://www.youtube.com/channel/UCZFUrFoqvqlN8seaAeEwjlw)):** [Master Blender Sculpting: Every Brush Explained](https://www.youtube.com/watch?v=5-mNgCpEkCI) (43 min 40 s, **Blender 4.3.1**, all 51 chapters / 82 study sheets watched) — timestamps `[GA mm:ss]`, labels in `annotations/5-mNgCpEkCI/`.
- **VFX Grace:** [Blender Creature Effects: The Complete Workflow](https://www.youtube.com/watch?v=VRjQHAowu6o) (60 s, anatomical `Face Sets`, `Grab Silhouette`, and `Multires` Level 5 nose detailing) — timestamps `[VG mm:ss]`, labels in `annotations/VRjQHAowu6o/`.

Blender 4.3+ reorganizes Sculpt Mode into the bottom **Brush Asset Shelf** (`All | General | Add & Subtract | Paint | Simulation`), splitting former dropdown modes (`Crease Polish` vs `Crease Sharp`, `Relax Pinch` vs `Relax Slide`, and 13 `Cloth` / `Boundary Cloth` presets) into standalone brush assets `[GA 00:51–01:16, 31:43, 33:14]`.

Because scripted `bpy.ops.sculpt.brush_stroke` crashes Blender when driven from a bridge timer, `blender-live` moves vertices directly in numpy with seven core brushes (`grab`, `snake_hook`, `draw`, `clay_strips`, `inflate`, `crease`, `smooth`) plus `sculpt_remesh`, `sculpt_relax`, and `sculpt_mask`. Use the decision tables and six verified pure-`bpy` helper blocks below whenever a stage calls for one of Blender's specialized planar, silhouette, topology-relax, Face-Set pose, open-boundary, or cloth-simulation brushes.

---

## 1. Resolution regimes: Voxel Remesh vs Dyntopo vs Multires `[GA 00:25–03:55, 20:44–22:14, 41:41–42:27]`

| Regime | What the screen shows | When to use | Failure mode to avoid | Agent call |
|---|---|---|---|---|
| **Dense primitive start** `[GA 00:25–01:16]` | Delete 8-vert `Cube`; add `Icosphere` (`Subdivisions = 6`, `Radius = 1 m`, `20,480` faces) | Fresh organic sculpt without blockout | Sculpting an 8-vert cube does nothing until subdivided/remeshed | `bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6)` |
| **Voxel Remesh (`R` / `Ctrl+R`)** `[GA 02:22–03:55]` | `Voxel Size: 0.1 m` (`2,046` faces, faceted) -> `0.0297 m` preview -> `279k–485k` faces (`Preserve Volume` on, `Adaptivity 0`) | Closed solid volumes (`BLK_*`, fused `Body`) after stretching strokes (`Grab`, `Snake Hook`, `Blob`) | **Destroys `Pinch` edge sharpness** `[GA 25:59]` (re-pinch after remeshing) and **breaks open garment tubes** `[GA 41:41]` | `sculpt_remesh(object, voxel_size=...)` |
| **Dyntopo** `[GA 20:44–22:14]` | `Detail Size ~3 px`; `Draw` (`110 px`, `0.50`) and `Clay Strips` (`1.2` normal radius) add tris (`94,966 -> 95,221` verts) | Interactive local sketching when human-driven | **`Grab` ignores Dyntopo** and only stretches existing faces `[GA 21:10]`; only `Snake Hook` subdivides while pulling, and thin tips tear if radius is too small `[GA 21:36]` | Prefer step-wise `sculpt_strokes` + `sculpt_remesh` |
| **Multiresolution (`MULTIRES`)** `[GA 31:43, 42:07]`, `[VG 00:40]` | `Level Viewport / Sculpt / Render = 5` (`327,680` faces on open cylinder `[GA 42:07]`; wet nose papillae `[VG 00:40]`) | **Open-ended cuffs/sleeves/skirts** needing `Boundary` brushes, or baked low-poly cages needing pore/scale displacement (`Erase` / `Smear Multires Displacement` `[GA 31:43]`) | Requires clean base quad topology first | `open_cuff_multires_setup(name, levels=5)` (section 6) |

---

## 2. Additive, clay, and crease brushes (stages 02 to 04) `[GA 01:44–14:35]`

| Blender 4.3 brush asset | Screen defaults (`Radius`, `Strength`, key settings) | Visual clay profile | Agent equivalent |
|---|---|---|---|
| **Draw** `[GA 01:44]` | `50 px`, `0.500`, `Normal Radius 0.500`, `Hardness 0` (`Ctrl` digs) | Soft bell-curve ridge or trough along average normal | `sculpt_strokes(brush="draw", strength=0.5, subtract=False/True)` |
| **Clay Strips** `[GA 06:20]` | `132 px`, `0.500`, `Normal Radius 1.200`, `Tip Roundness 0.150` | Flat-topped, square-ish overlapping strips that build broad muscle/cheek mass fast | `sculpt_strokes(brush="clay_strips", strength=0.5)` |
| **Clay Thumb** vs **Nudge** vs **Thumb** `[GA 07:10–08:18, 25:05, 28:39]` | `Clay Thumb`: `0.500`, `Hardness 0.500`; `Nudge`: `0.669`, `Normal Radius 0.300`; `Thumb`: `0.500`, `Normal Radius 0.300` | `Clay Thumb` piles a forward mound; `Nudge` slides a wide patch tangentially; `Thumb` slides only vertices directly under the cursor | Mound: `clay_strips` + short forward `grab`; slide: short tangent `grab` |
| **Blob** `[GA 04:46–06:09]` | `43–132 px`, `0.500`, `Magnify 0.500` (`Ctrl` stamps recessed dimple) | Hemispherical warts/buttons or recessed sockets; stacking stamps stretches tips until `Ctrl+R` remeshed | Short single-point `inflate` / `draw` stamp (+ `subtract=True` for dimple) |
| **Inflate/Deflate** `[GA 11:19–12:55]` | `60–291 px`, `0.500`, `Normal Radius 0.500` | Swells each vertex along its own normal; restores thickness to `Smooth`-thinned stalks, but self-intersects across concave junctions `[GA 11:46]` | `sculpt_strokes(brush="inflate", strength=0.5)` |
| **Layer** `[GA 13:07–14:35]` | `152 px`, `1.000`, `Height 0.05 -> 0.0186 m`, `Hardness 0.350` | Uniform-elevation plateau; **high `Height` (`0.05 m`) over curved gills causes ugly striated bars**, cured by lowering `Height` to `~0.018 m` `[GA 14:02]` | `planar_scrape_fill(ob, ..., mode="plateau")` with small `plane_offset` |
| **Crease Polish** vs **Crease Sharp** vs **Draw Sharp** `[GA 08:27–11:19]` | `Crease Polish`: `0.250`, `Pinch 0.500`; `Crease Sharp`: `0.600`, `Pinch 0.800`; `Draw Sharp`: `0.500` (zero pinch; `Ctrl` raises sharp gill ribs) | `Crease Polish` = soft anatomical boundary; `Crease Sharp` = deep pinched cleft; `Draw Sharp` = crisp V-trough without pulling flanking faces inward | `sculpt_strokes(brush="crease", strength=0.25..0.6)` or `crease_and_bolster_folds` (`creature-paleoart-route.md`) |
| **Smooth** `[GA 04:06]` | `50 px`, `0.700`, `Deformation: Laplacian` (`Shift` on most brushes) | Averages vertices and **shrinks thin stalks/ridges** `[GA 12:13, 16:55]` | Prefer volume-preserving `sculpt_relax(method="taubin")` or `tangential_slide_relax` |

---

## 3. Silhouette & orthographic-slab move brushes `[GA 20:02–27:02]`, `[VG 00:38]`

| Blender 4.3 brush asset | Screen defaults & behavior | Why plain `Grab` differs | Agent equivalent |
|---|---|---|---|
| **Grab** `[GA 20:02]` | `279 px`, `0.400`, 3D sphere falloff around hit point | Moves front-surface vertices only; thins slabs if back side stays behind | `sculpt_strokes(brush="grab", strength=0.4)` |
| **Elastic Grab** `[GA 22:16]` | `231 px`, `0.500`, `Tri-Scale Grab`, `Volume Preservation 0.4` | Kelvinlet falloff shifts a much wider region smoothly while conserving thickness | `sculpt_strokes(brush="grab", radius=1.8*r, strength=0.45)` |
| **Grab 2D** `[GA 23:35–24:12]` | `247 px`, `0.400` in `Front Orthographic` | Moves the **entire cylinder of depth** behind the 2D cursor circle (front + back faces together) | `ortho_slab_grab` below |
| **Grab Silhouette** `[GA 24:15–25:04]`, `[VG 00:38]` | `247 px`, `0.400`, `Grab Silhouette` checked | Moves **only grazing-angle outline vertices** ($\mathbf{n} \perp \mathbf{v}$), leaving front-facing interior features untouched | `silhouette_grab` below |
| **Snake Hook** / **Elastic Snake Hook** / **Pull** `[GA 21:36–23:32, 26:38]` | `Snake Hook`: `1.000`, `Magnify 0.5`, `Rake 1.0`; `Pull`: `0.400`, `Magnify 0`, `Rake 0` | `Pull` extrudes slow, untwisted tendrils; `Snake Hook` whips fast curved horns/tentacles (remesh between pulls) | `sculpt_strokes(brush="snake_hook", strength=0.4..1.0)` + `sculpt_remesh` |

```python
# verified in 4.5.16 background: Grab Silhouette (grazing-normal outline pull) + Grab 2D (orthographic full-depth slab drag)
import bpy, numpy as np
from mathutils import Vector

def silhouette_grab(ob, center_world, delta_world, radius, view_dir=(0.0, 1.0, 0.0), grazing_power=2.5, mirror_x=False):
    """Blender 4.3 Grab Silhouette equivalent [GA 24:15-25:04]: weight displacement by (1 - |n . view_dir|)^p
    so grazing silhouette rims move onto the reference outline while front/back interior detail stays put."""
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    vn = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get("vector", vn); vn = vn.reshape(n, 3).astype(np.float64)

    mw = np.array(ob.matrix_world, dtype=np.float64)
    inv = np.array(ob.matrix_world.inverted(), dtype=np.float64)
    v_local = inv[:3, :3] @ np.asarray(view_dir, dtype=np.float64)
    v_local /= max(1e-12, np.linalg.norm(v_local))

    grazing = np.clip(1.0 - np.abs(vn @ v_local), 0.0, 1.0) ** grazing_power
    disp = np.zeros_like(co)
    strokes = [(Vector(center_world), Vector(delta_world))]
    if mirror_x:
        strokes.append((Vector((-center_world[0], center_world[1], center_world[2])),
                        Vector((-delta_world[0], delta_world[1], delta_world[2]))))
    r_local = radius / max(1e-8, max(ob.matrix_world.to_scale()))
    for cw, dw in strokes:
        c_loc = np.array(ob.matrix_world.inverted() @ cw, dtype=np.float64)
        d_loc = inv[:3, :3] @ np.array(dw, dtype=np.float64)
        dist = np.linalg.norm(co - c_loc, axis=1)
        sel = dist < r_local
        if not np.any(sel):
            continue
        falloff = (1.0 - (dist[sel] / r_local) ** 2) ** 2
        disp[sel] += (falloff * grazing[sel])[:, None] * d_loc[None, :]

    moved = np.linalg.norm(disp, axis=1) > 1e-7
    co += disp
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.update()
    return int(moved.sum())

def ortho_slab_grab(ob, center_world, delta_world, radius, view="FRONT"):
    """Blender 4.3 Grab 2D equivalent [GA 23:35-24:12]: drag every vertex inside the 2D orthographic circle
    through the entire object depth so front and back faces of thin ears, fins, jaws or plates move together."""
    plane_axes = {"FRONT": (0, 2), "BACK": (0, 2), "RIGHT": (1, 2), "LEFT": (1, 2), "TOP": (0, 1)}[view]
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    mw = np.array(ob.matrix_world, dtype=np.float64)
    inv = np.array(ob.matrix_world.inverted(), dtype=np.float64)
    w_co = co @ mw[:3, :3].T + mw[:3, 3]

    cw = np.asarray(center_world, dtype=np.float64)
    dw = np.asarray(delta_world, dtype=np.float64)
    d2 = np.linalg.norm(w_co[:, plane_axes] - cw[list(plane_axes)], axis=1)
    sel = d2 < radius
    if not np.any(sel):
        return 0
    w = (1.0 - (d2[sel] / radius) ** 2) ** 2
    w_co[sel] += w[:, None] * dw[None, :]
    co_new = w_co @ inv[:3, :3].T + inv[:3, 3]
    me.vertices.foreach_set("co", co_new.astype(np.float32).ravel())
    me.update()
    return int(sel.sum())
```

---

## 4. Planar, hard-surface, and dihedral multiplane brushes `[GA 14:44–19:50]`

| Brush asset | Plane rule | Best character/creature use |
|---|---|---|
| **Flatten/Contrast** (`0.500`, `Normal Radius 0.750`) `[GA 15:23]` | Pulls peaks down **and** lifts hollows up to the mean plane | Cheek/jaw/brow construction planes (`anime-clay-planes.md`) |
| **Scrape/Fill** (`0.700`, `Area Radius 0.500`) `[GA 17:48–18:38]` | Shaves **only peaks** above the plane (`Ctrl` fills crisp-edged basins) | Battered armor, rock scales, skull bone flats |
| **Fill/Deepen** (`0.700`, `Area Radius 1.000`) `[GA 14:44]` | Raises **only valleys** up to surrounding rim (`Ctrl` deepens) | Softening harsh unwanted creases without shaving high landmarks |
| **Plateau** (`0.600`, `Hardness 0.500`) `[GA 16:02]` | Pushes a flat-topped mesa outward by `plane_offset` | Armor pads, scutes, raised strap beds |
| **Scrape Multiplane** (`0.700`, `Dynamic Mode` on) `[GA 16:55–17:39]` | Fits **two angled planes** on either side of a stroke path | Polishing opposing slopes of a crease/ridge where `Smooth` washes out the center line |
| **Trim** (`0.700`, `Hardness 0.600`) `[GA 18:43–19:50]` | Cuts directional flat bevels straight into the mesh | Stylized hair lock tips, crystal/horn facets (`plane_squash` in `04-sculpt-body.md`) |

```python
# verified in 4.5.16 background: Scrape/Fill, Fill/Deepen, Flatten, Plateau + Scrape Multiplane dihedral slope polish
import bpy, numpy as np
from mathutils import Vector

def planar_scrape_fill(ob, center_world, radius, strength=0.7, mode="scrape", plane_offset=0.0):
    """Unified mouse-free planar brush [GA 14:44-18:38]:
    mode='scrape' (peaks down), 'fill' (valleys up), 'flatten' (both), 'plateau' (flat-topped raised mesa)."""
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    c = np.array(ob.matrix_world.inverted() @ Vector(center_world), dtype=np.float64)
    r = radius / max(1e-8, max(ob.matrix_world.to_scale()))
    d = np.linalg.norm(co - c, axis=1)
    sel = d < r
    if sel.sum() < 4:
        return 0
    w = (1.0 - (d[sel] / r) ** 2) ** 2
    mean = (co[sel] * w[:, None]).sum(0) / w.sum()
    _, _, vt = np.linalg.svd((co[sel] - mean) * np.sqrt(w)[:, None], full_matrices=False)
    nrm = vt[2]
    if np.dot(nrm, mean - co.mean(0)) < 0:
        nrm = -nrm
    target_plane = mean + nrm * plane_offset
    signed_h = (co[sel] - target_plane) @ nrm
    if mode == "scrape":
        delta_h = np.maximum(signed_h, 0.0)
    elif mode == "fill":
        delta_h = np.minimum(signed_h, 0.0)
    elif mode in ("flatten", "plateau"):
        delta_h = signed_h
    else:
        raise ValueError(f"unknown planar mode {mode!r}")
    co[sel] -= nrm[None, :] * (delta_h * w * strength)[:, None]
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.update()
    return int(sel.sum())

def multiplane_scrape(ob, path_world, radius, strength=0.7):
    """Blender 4.3 Scrape Multiplane equivalent [GA 16:55-17:39]: fit separate left and right slope planes
    across a crease/ridge path so both flanks plane cleanly without erasing the central dihedral edge."""
    pts = np.asarray(path_world, dtype=np.float64)
    if len(pts) < 2:
        raise ValueError("path_world needs >= 2 points")
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    inv = np.array(ob.matrix_world.inverted(), dtype=np.float64)
    pts_l = pts @ inv[:3, :3].T + inv[:3, 3]
    r = radius / max(1e-8, max(ob.matrix_world.to_scale()))

    touched = np.zeros(n, dtype=bool)
    for a, b in zip(pts_l[:-1], pts_l[1:]):
        seg = b - a
        seg_len = np.linalg.norm(seg)
        if seg_len < 1e-8:
            continue
        t_hat = seg / seg_len
        rel = co - a[None, :]
        proj = np.clip((rel @ t_hat) / seg_len, 0.0, 1.0)
        closest = a[None, :] + proj[:, None] * seg[None, :]
        d = np.linalg.norm(co - closest, axis=1)
        band = d < r
        if band.sum() < 8:
            continue
        # Outward radial normal + binormal splitting left vs right flank of the stroke
        mean_all = co[band].mean(0)
        up = mean_all - co.mean(0)
        up_norm = np.linalg.norm(up)
        up = up / up_norm if up_norm > 1e-8 else np.array([0.0, 0.0, 1.0])
        side_axis = np.cross(t_hat, up)
        sa_norm = np.linalg.norm(side_axis)
        if sa_norm < 1e-8:
            continue
        side_axis /= sa_norm
        side_coord = (co - closest) @ side_axis

        for sign in (-1.0, 1.0):
            half = band & ((side_coord * sign) > (0.05 * r))
            if half.sum() < 4:
                continue
            w = (1.0 - (d[half] / r) ** 2) ** 2
            hm = (co[half] * w[:, None]).sum(0) / w.sum()
            _, _, vt = np.linalg.svd((co[half] - hm) * np.sqrt(w)[:, None], full_matrices=False)
            nrm = vt[2]
            if np.dot(nrm, up) < 0:
                nrm = -nrm
            sh = (co[half] - hm) @ nrm
            co[half] -= nrm[None, :] * (sh * w * strength)[:, None]
            touched |= half

    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.update()
    return int(touched.sum())
```

---

## 5. Ridge-preserving topology relax (`Relax Pinch` / `Relax Slide`) `[GA 25:32–28:33]`

`Pinch/Magnify` (`Strength 0.500` `[GA 25:32]`) pulls edges tightly onto a ridge, leaving stretched skinny triangles alongside it, while `Smooth` (`Shift`) rounds and destroys the ridge itself `[GA 27:32]`. Grant Abbitt shows Blender 4.3's **`Relax Pinch`** (`Strength 1.000`, `Deformation: Pinch`) and **`Relax Slide`** (`Strength 1.000`, `Deformation: Drag`) sliding vertices **tangentially along the surface** to equalize edge spacing while keeping the sharp ridge crest intact (`Shift` deliberately does nothing on them `[GA 27:32–28:33]`).

```python
# verified in 4.5.16 background: Relax Slide / Relax Pinch tangential vertex relaxation preserving sharp ridge crests
import bpy, bmesh, numpy as np

def tangential_slide_relax(ob, iterations=5, factor=0.55, crease_angle_deg=32.0):
    """Slide vertices in their tangent plane (and exclusively along the ridge tangent on sharp dihedral edges)
    so stretched triangles relax without Smooth shrinking volume or rounding sharp crests [GA 27:06-28:33]."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    cos_thresh = np.cos(np.radians(crease_angle_deg))

    for _ in range(iterations):
        bm.normal_update()
        deltas = []
        for v in bm.verts:
            if v.is_boundary or len(v.link_edges) < 2:
                deltas.append((0.0, 0.0, 0.0))
                continue
            sharp_dirs = []
            for e in v.link_edges:
                if len(e.link_faces) == 2:
                    f0, f1 = e.link_faces[0], e.link_faces[1]
                    if f0.normal.dot(f1.normal) < cos_thresh:
                        other = e.other_vert(v)
                        sharp_dirs.append((other.co - v.co))
            avg = sum((e.other_vert(v).co for e in v.link_edges), v.co * 0.0) / len(v.link_edges)
            raw = avg - v.co
            if sharp_dirs:
                # Feature-edge vertex: slide only along the ridge direction so the crest never rounds down
                axis = sharp_dirs[0].normalized()
                step = axis * raw.dot(axis) * factor
            else:
                # Smooth interior vertex: project Laplacian delta onto tangent plane
                nrm = v.normal
                step = (raw - nrm * raw.dot(nrm)) * factor
            deltas.append((step.x, step.y, step.z))
        for v, (dx, dy, dz) in zip(bm.verts, deltas):
            v.co.x += dx; v.co.y += dy; v.co.z += dz

    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return len(ob.data.vertices)
```

---

## 6. Anatomical Face Sets, Pose hinges, and open-rim Multires Boundary cuffs `[GA 29:19–31:34, 41:41–43:40]`, `[VG 00:38]`

Two high-leverage structural rules appear visually in both Grant Abbitt's brush study and VFX Grace's wolf sculpt:

1. **Partition limbs/tentacles into `.sculpt_face_set` zones before posing `[GA 29:19–30:18]`, `[VG 00:38]`.** With `Rotation Origins = Topology` and `Pose IK Segments = 1`, `Pose` often guesses the wrong pivot on curved tentacles (`2` segments fixes tentacles `[GA 29:19]`). Painting a distinct **Face Set** (`Face Set Paint`, `152 px`) and setting `Rotation Origins = Face Sets` hinges cleanly right at the Face Set border `[GA 29:57]`.
2. **Never `Voxel Remesh` an open sleeve, skirt, or collar tube `[GA 30:22, 41:41–42:27]`.** `Boundary` (`Bend | Expand | Inflate | Grab | Twist | Smooth`) and `Bend/Twist Boundary Cloth` (`202 px`, `Strength 0.500`, `Boundary Falloff: Constant`) require **open border loops** (`e.is_boundary`); `Voxel Remesh` errors or seals open tubes `[GA 41:41]`. Subdivide open cloth shells with **`Multiresolution` (`Level 5`)** `[GA 42:07]` instead.

```python
# verified in 4.5.16 background: anatomical .sculpt_face_set partitioning + hinged Face-Set pose bend
import bpy, numpy as np
from mathutils import Matrix, Vector

def assign_anatomical_face_sets(ob, region_rules):
    """Write Blender's native '.sculpt_face_set' INT face attribute from [(face_set_id, predicate_world_xyz), ...]
    matching anatomical Face Set partitioning [GA 29:57, VG 00:38]. Unmatched faces get ID 1."""
    me = ob.data
    attr = me.attributes.get(".sculpt_face_set") or me.attributes.new(".sculpt_face_set", "INT", "FACE")
    mw = ob.matrix_world
    ids = np.ones(len(me.polygons), dtype=np.int32)
    for idx, poly in enumerate(me.polygons):
        cw = mw @ poly.center
        for fs_id, pred in region_rules:
            if pred(cw):
                ids[idx] = int(fs_id)
                break
    attr.data.foreach_set("value", ids)
    me.update()
    return {int(k): int((ids == k).sum()) for k in np.unique(ids)}

def face_set_pose_bend(ob, face_set_id, pivot_world, axis_world, angle_rad, blend_dist=0.08):
    """Mouse-free Pose brush (Rotation Origins = Face Sets) [GA 29:57-30:18]: rotate vertices belonging to
    face_set_id around (pivot_world, axis_world) with smooth distance blending across the Face Set border."""
    me = ob.data
    attr = me.attributes.get(".sculpt_face_set")
    if attr is None:
        raise ValueError("mesh has no .sculpt_face_set attribute")
    f_ids = np.empty(len(me.polygons), dtype=np.int32)
    attr.data.foreach_get("value", f_ids)

    in_set = np.zeros(len(me.vertices), dtype=bool)
    out_set = np.zeros(len(me.vertices), dtype=bool)
    for poly, fid in zip(me.polygons, f_ids):
        if fid == face_set_id:
            in_set[poly.vertices] = True
        else:
            out_set[poly.vertices] = True
    border_verts = np.where(in_set & out_set)[0]

    mw = ob.matrix_world
    inv = mw.inverted()
    w_co = np.array([tuple(mw @ v.co) for v in me.vertices], dtype=np.float64)
    if len(border_verts) and blend_dist > 0:
        b_pts = w_co[border_verts]
        dists = np.min(np.linalg.norm(w_co[in_set][:, None, :] - b_pts[None, :, :], axis=2), axis=1)
        weights = np.clip(dists / blend_dist, 0.0, 1.0)
        weights = weights * weights * (3.0 - 2.0 * weights)
    else:
        weights = np.ones(int(in_set.sum()), dtype=np.float64)

    piv = Vector(pivot_world)
    ax = Vector(axis_world).normalized()
    sel_indices = np.where(in_set)[0]
    for vi, w in zip(sel_indices, weights):
        if w <= 1e-6:
            continue
        rot = Matrix.Rotation(angle_rad * float(w), 4, ax)
        p_w = Vector(w_co[vi])
        p_new = piv + (rot @ (p_w - piv))
        me.vertices[int(vi)].co = inv @ p_new
    me.update()
    return int((weights > 1e-6).sum())
```

```python
# verified in 4.5.16 background: open-rim Multires cloth tube setup + Bend / Twist Boundary Cloth cuff deformation
import bpy, bmesh, math
from collections import deque
from mathutils import Matrix, Vector

def open_cuff_multires_setup(name="Sleeve_Cuff", radius=0.12, length=0.35, segs=24, rings=8, levels=3):
    """Build an open-ended quad tube (both boundary rims preserved, never Voxel Remeshed) and subdivide with
    Multiresolution so Boundary / Cloth sculpting retains clean open hems [GA 30:22, 41:41-42:27]."""
    bm = bmesh.new()
    loops = []
    for r_i in range(rings + 1):
        z = (r_i / rings) * length
        loops.append([
            bm.verts.new((math.cos(2 * math.pi * s / segs) * radius, math.sin(2 * math.pi * s / segs) * radius, z))
            for s in range(segs)
        ])
    for r_i in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((loops[r_i][s], loops[r_i][sn], loops[r_i + 1][sn], loops[r_i + 1][s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mr = ob.modifiers.new("Multires", "MULTIRES")
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        for _ in range(levels):
            bpy.ops.object.multires_subdivide(modifier=mr.name, mode="CATMULL_CLARK")
    mr.levels = levels; mr.sculpt_levels = levels; mr.render_levels = levels
    return ob

def boundary_cuff_deform(ob, rim="top", reach=0.18, amount=0.035, ripple_amp=0.006, mode="twist"):
    """Mouse-free Bend Boundary Cloth ('bend') and Twist Boundary Cloth ('twist') on an open rim [GA 42:33-43:36]:
    propagate geodesic edge-ring falloff from the open boundary and apply flare + horizontal ripples ('bend')
    or spiral cuff rotation + diagonal shear folds ('twist')."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    b_verts = [v for v in bm.verts if v.is_boundary]
    if not b_verts:
        bm.free()
        raise ValueError(f"{ob.name!r} has no open boundary vertices")
    z_mid = 0.5 * (min(v.co.z for v in b_verts) + max(v.co.z for v in b_verts))
    seed = [v for v in b_verts if (v.co.z >= z_mid if rim == "top" else v.co.z <= z_mid)]

    # Shortest path distance from selected open rim
    dist = {v.index: 0.0 for v in seed}
    q = deque(seed)
    while q:
        u = q.popleft()
        du = dist[u.index]
        for e in u.link_edges:
            w_v = e.other_vert(u)
            nd = du + e.calc_length()
            if nd <= reach and nd < dist.get(w_v.index, 1e9):
                dist[w_v.index] = nd
                q.append(w_v)

    bm.normal_update()
    center_xy = sum((Vector((v.co.x, v.co.y, 0.0)) for v in seed), Vector()) / len(seed)
    moved = 0
    for v in bm.verts:
        d = dist.get(v.index)
        if d is None:
            continue
        t = 1.0 - (d / reach)
        fall = t * t * (3.0 - 2.0 * t)
        ang = math.atan2(v.co.y - center_xy.y, v.co.x - center_xy.x)
        if mode == "bend":
            # Outward flare + tight horizontal compression ripples just below the rim [GA 42:37]
            radial = Vector((v.co.x - center_xy.x, v.co.y - center_xy.y, 0.0)).normalized()
            ripple = ripple_amp * math.sin(6.0 * math.pi * (d / reach)) * math.sin(math.pi * t)
            v.co += radial * (amount * fall + ripple)
        elif mode == "twist":
            # Rim rotation + diagonal spiral shear creases [GA 43:17]
            rot = Matrix.Rotation(amount * 8.0 * fall, 3, "Z")
            rel = v.co - Vector((center_xy.x, center_xy.y, v.co.z))
            spiral = ripple_amp * math.sin(8.0 * ang + 14.0 * (d / reach)) * math.sin(math.pi * t)
            v.co = Vector((center_xy.x, center_xy.y, v.co.z)) + (rot @ rel) + v.normal * spiral
        else:
            raise ValueError(f"unknown boundary mode {mode!r}")
        moved += 1

    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return moved
```

---

## 7. Cloth simulation brush counterparts (stage 05) `[GA 33:14–41:39]`

Grant Abbitt's chapters 38–48 show two key cloth-sculpting facts on screen:
- **Mesh resolution sets fold wavelength `[GA 36:05–37:47]`.** On a coarse `25,820`-face mesh, `Inflate Cloth` (`440 px`, `Strength 0.300`) forms bold, readable striped folds; on a `349,254`-face mesh the same stroke balloons smoothly `[GA 36:56–37:24]`. Sculpt primary garment folds at moderate density (`~15k–40k` faces) before subdividing further.
- **Every cloth brush produces one of three geometric signatures:**
  1. **Directional tension fan** (`Grab Cloth` `1.000`, `Limit 5.0` `[GA 35:14]`; `Drag Cloth` `0.600` `[GA 33:14]`): radial spoke ridges converging on a pull anchor.
  2. **Continuous gathered seam ridge** (`Pinch Folds Cloth` / `Pinch Perpendicular` `0.500` `[GA 40:32]`; `Grab Planar Cloth` `0.500` `[GA 39:09]`): flanking material drawn inward and lifted along a curve.
  3. **Puckered tuft + central button** (`Push Cloth` `0.849` brief press + `Blob` `0.500` dab `[GA 41:01–41:34]`): radial spoke puckers around a recessed dimple with a raised center stud.

```python
# verified in 4.5.16 background: Grab Cloth tension fan, Pinch Folds Cloth seam ridge, and Push Cloth + Blob upholstery tuft
import bpy, math, numpy as np
from mathutils import Vector

def cloth_tension_fan(ob, anchor_world, pull_world, radius=0.25, n_folds=5, fold_amp=0.006):
    """Grab Cloth equivalent [GA 35:14-35:37]: pull anchor_world by pull_world while raising n_folds radial
    tension spokes fanning behind the pull direction."""
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    vn = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get("vector", vn); vn = vn.reshape(n, 3).astype(np.float64)
    inv = np.array(ob.matrix_world.inverted(), dtype=np.float64)
    a_l = np.array(ob.matrix_world.inverted() @ Vector(anchor_world), dtype=np.float64)
    p_l = inv[:3, :3] @ np.asarray(pull_world, dtype=np.float64)
    r = radius / max(1e-8, max(ob.matrix_world.to_scale()))

    rel = co - a_l[None, :]
    d = np.linalg.norm(rel, axis=1)
    sel = (d < r) & (d > 1e-8)
    if not np.any(sel):
        return 0
    p_hat = p_l / max(1e-8, np.linalg.norm(p_l))
    n_mean = vn[sel].mean(0); n_mean /= max(1e-8, np.linalg.norm(n_mean))
    side_hat = np.cross(n_mean, p_hat); side_hat /= max(1e-8, np.linalg.norm(side_hat))

    u = -(rel[sel] @ p_hat)
    v = rel[sel] @ side_hat
    ang = np.arctan2(v, u)
    in_fan = np.abs(ang) < 0.85
    fall = (1.0 - (d[sel] / r) ** 2) ** 2
    spoke = np.where(in_fan, np.cos(n_folds * (ang / 0.85) * (math.pi * 0.5)) ** 2, 0.0)
    envelope = np.sin(math.pi * np.clip(d[sel] / r, 0.0, 1.0))

    co[sel] += fall[:, None] * p_l[None, :] + vn[sel] * (fold_amp * spoke * envelope)[:, None]
    me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update()
    return int(sel.sum())

def cloth_pinch_seam(ob, path_world, radius=0.06, pinch=0.35, ridge_height=0.008):
    """Pinch Folds Cloth (Pinch Perpendicular) equivalent [GA 40:32-40:41]: draw flanking cloth inward toward
    path_world while lifting a narrow central seam fold."""
    pts = np.asarray(path_world, dtype=np.float64)
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    vn = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get("vector", vn); vn = vn.reshape(n, 3).astype(np.float64)
    inv = np.array(ob.matrix_world.inverted(), dtype=np.float64)
    pts_l = pts @ inv[:3, :3].T + inv[:3, 3]
    r = radius / max(1e-8, max(ob.matrix_world.to_scale()))

    min_d = np.full(n, 1e9, dtype=np.float64)
    nearest = np.zeros_like(co)
    for a, b in zip(pts_l[:-1], pts_l[1:]):
        seg = b - a
        sl2 = float(seg @ seg)
        if sl2 < 1e-12:
            continue
        t = np.clip(((co - a[None, :]) @ seg) / sl2, 0.0, 1.0)
        cl = a[None, :] + t[:, None] * seg[None, :]
        d = np.linalg.norm(co - cl, axis=1)
        upd = d < min_d
        min_d[upd] = d[upd]; nearest[upd] = cl[upd]

    sel = min_d < r
    if not np.any(sel):
        return 0
    u = min_d[sel] / r
    pull_in = pinch * (1.0 - u) * np.sin(math.pi * u)
    ridge = ridge_height * np.exp(-((u / 0.32) ** 2))
    co[sel] += (nearest[sel] - co[sel]) * pull_in[:, None] + vn[sel] * ridge[:, None]
    me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update()
    return int(sel.sum())

def tufted_button_dimple(ob, center_world, radius=0.08, pit_depth=0.014, button_height=0.009, n_pleats=8):
    """Push Cloth + Blob button equivalent [GA 41:01-41:39]: puckered radial upholstery dimple with a central button."""
    me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(np.float64)
    vn = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get("vector", vn); vn = vn.reshape(n, 3).astype(np.float64)
    c = np.array(ob.matrix_world.inverted() @ Vector(center_world), dtype=np.float64)
    r = radius / max(1e-8, max(ob.matrix_world.to_scale()))

    rel = co - c[None, :]
    d = np.linalg.norm(rel, axis=1)
    sel = d < r
    if not np.any(sel):
        return 0
    n_hat = vn[sel].mean(0); n_hat /= max(1e-8, np.linalg.norm(n_hat))
    ref = np.array([1.0, 0.0, 0.0]) if abs(n_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    t1 = np.cross(n_hat, ref); t1 /= np.linalg.norm(t1)
    t2 = np.cross(n_hat, t1)

    u = d[sel] / r
    ang = np.arctan2(rel[sel] @ t2, rel[sel] @ t1)
    pit = -pit_depth * ((1.0 - u ** 2) ** 2)
    button = (pit_depth + button_height * 0.5) * np.exp(-((u / 0.22) ** 2))
    pucker = 0.25 * pit_depth * np.sin(math.pi * u) * np.cos(n_pleats * ang)
    co[sel] += vn[sel] * (pit + button + pucker)[:, None]
    me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update()
    return int(sel.sum())
```
