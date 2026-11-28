# Anime / VRM avatar route (Wulong, *Arcana*)

Source: 乌龙 (Wulong, [@Wulong3D](https://www.youtube.com/@Wulong3D)),
[[Blender] Original Character Modeling Process [Arcana]](https://www.youtube.com/watch?v=duXdjShJlD4), Blender 4.4.0,
14 h 32 min 59 s across 55 sessions (5 fps played at 6×, ~87 hours of real work), silent. Read from all 898
one-minute 2×2 study sheets; 907 labels (789 seen, 118 inferred) and the full chronological walkthrough are in
`annotations/duXdjShJlD4/`. Timestamps `[WL h:mm:ss]` are video time.

Use this route when the job asks for an **animatable cel-shaded anime character, VTuber / VRM avatar, or stylized
game character (~50k–150k tris)** with layered outfit details, flowing ribbon hair, secondary skirt/hair bone chains,
or **ARKit 52 (`Perfect Sync`) facial blendshapes**:

| What differs | Sculpt route (default) | Low-poly route (`NQ`) | **Anime / VRM route (`WL`, this file)** |
|---|---|---|---|
| Base head & body | Sphere/quad-ball clay -> high-res sculpt -> full retopo | Box-modelled half-mesh (~9.4k verts total), no sculpt | **Round Cubes** shaped with Grab (0.4) -> ~2k-vert head & body retopo cages (`Mirror + Subdiv + Shrinkwrap`) |
| Eyes, lashes, brows | Eyeballs + sculpted wrapped lids + curve brows/lashes | Extruded eye socket/lash flap in face mesh | **Separate low-poly cages** (`Mirror` on head + `Subdivision` + `Edge Crease 1.0`), Mask-Extract sclera |
| Hair | Geometry Nodes curve hair on scalp meshes | Flat 1-face-wide polygon strips | **Bevelled NURBS paths** (`BezierCircle` profile, `Alt+S` radius, `Ctrl+T` tilt) -> mesh ribbons -> **Gridified vertical UV columns** |
| Tight layers vs structured clothes | All extracted/retopologized separate shells | Copied body faces, single-sided | **Tight layers (stockings, lingerie) traced into body retopo & painted on skin** (zero clipping); structured garments stay `Mirror + Subdiv + Solidify` cages with creased pleats |
| Texturing & lighting | Cycles/EEVEE PBR + baked normal/AO maps | One 1024 unlit atlas, islands slid onto colour blobs | **EEVEE `Standard` (`Look: None`)**, all light/AO/rim/tints painted into **2048 black image masks** over flat `Solid Color` layers (`Mix`/`Multiply`) + 2D lace/zipper round-trip |
| Rig & facial animation | Rigify 918-bone control rig + angle-driven limb correctives | Mixamo 65-bone auto-rig | **VRM Humanoid deform rig** (`<= 4` weights/vert, painted while bent) + `Skirt`/`Hair`/tie bone chains + **all 52 ARKit blendshapes** |

Every stage still obeys the skill's likeness and clay gates (`SKILL.md`, `clay-first.md`, `likeness-1to1.md`) when
reference pictures exist. Where Wulong uses third-party add-ons (`Extra Objects`, `Mio3 UV`, `Ucupaint`, `VRM`,
`Handy Weight Edit`), each section below gives both what appears on screen and **self-contained pure-`bpy` helpers**
verified in Blender 4.5.16 with factory settings (`scripts/anime_vrm_check.py`).

---

## 1. Blockout and sculpt (stages 02 to 04) `[WL 0:00:07 to 0:27:49]`

For the **body**, `body-cage-topology.md` (2AM) is the faster deformation-ready start: a low-poly mirrored cage,
subdivided once, with every loop placed. Use it in place of the Round Cube body below, and keep Wulong's head,
hands, tight layers traced into the body flow, and everything after.

1. **Round Cube primitives (`Corners`, `Arc 8`) `[WL 0:00:07, 0:13:17]`.** Head (`Roundcube`), torso, thighs, shins,
   feet, upper arms, forearms, and later breasts (`Roundcube.009`) all start as quad-only Round Cubes rather than UV
   spheres (no polar pinching). Off-centre parts carry a `Mirror` modifier with **`Mirror Object = head`**. Keep an
   A-pose skeleton or height guide visible early `[WL 0:14:01]`, and keep the **head separate from the body**.
2. **Sculpt with Grab first `[WL 0:00:07 to 0:03:06]`.** `Grab` at **strength 0.400** sets the skull, V-jaw, pointed
   chin, eye-socket hollows, and limb silhouettes in Front and Right Orthographic. Use `Clay Strips` (0.500) on lips,
   knees, glutes, and breast blend; `Draw Sharp` (0.500) for clavicles and sternum; `Crease Polish` (0.250–0.320) for
   ear folds, spine, navel, and linea alba; `Inflate` (0.500) on calves and for **flesh squeeze** just above tight
   garter/sock bands `[WL 1:19:45]`.
3. **Hands from Skin chains `[WL 0:16:16 to 0:21:58]`.** Build fingers as 4-vertex chains with `Skin` (`Branch
   Smoothing = 0`, `Symmetry X`) + `Subdivision` on a subdivided cube palm, fuse and voxel-remesh the hand, sculpt
   knuckle tendons, then join and voxel-remesh into the body (`Roundcube.001`).
4. **Four-part layered anime eye + smooth painted mouth, never clay trenches `[WL 0:00:52 to 0:12:47, 4:58:22, 5:01:19]`:**
   - **Sclera (`Mesh`):** `Mask Extract` (`geometry_extract_solidify`, Simple, Thickness `0.01 * S`, Offset `-1`, Rim
     Fill) curved behind the socket.
   - **Iris disc (`Circle`, 16 verts, radial UV grid):** separate mesh inside the socket (`Backface Culling`, `Render
     Method: Dithered`, `Transparent Shadows` `[WL 5:02:55]`).
   - **Floating `EyeShadow` strip (`Cube.015`, `Mirror X`):** separate thin strip between upper lid and sclera using an
     `Emission` material `[WL 5:02:33]` so the upper-eyeball anime cast shadow reads cleanly from every angle.
   - **Lashes and brows (`Cube`):** Edit-Mode cage with `Mirror` (`Axis X`, `Mirror Object = head`, Merge `0.001`) +
     `Subdivision` (`1/2`) and **Edge / Vertex Crease = `1.00`** on extruded spikes (no support loops).
   - **Closed mouth stays smooth in clay:** leave the rest-pose lip area smooth so clay shading never catches a groove,
     paint the closed mouth as a crisp line (`[WL 4:58:22]`), and extrude the hidden inner-mouth bag on `Basis` only
     when building `jawOpen` (`[WL 14:15:13]`).

```python
# verified in 4.5.16 background: quad-only Round Cube + creased anime lash cage (no add-ons required)
import bpy, bmesh, numpy as np
from mathutils import Vector

def round_cube(name, radius=0.12, cuts=8, location=(0.0, 0.0, 0.0)):
    """Pure-bmesh equivalent of Add Mesh: Extra Objects > Round Cube (Corners, Arc=cuts) [WL 0:13:17]:
    an all-quad sphere with 6 * cuts^2 faces and zero polar triangles."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts - 1, use_grid_fill=True)
    for v in bm.verts:
        p = v.co                                             # cube coordinates in [-1, 1]^3
        x2, y2, z2 = p.x * p.x, p.y * p.y, p.z * p.z         # analytical cube-to-sphere mapping (even quad spacing)
        v.co = Vector((
            p.x * np.sqrt(max(0.0, 1.0 - 0.5 * (y2 + z2) + y2 * z2 / 3.0)),
            p.y * np.sqrt(max(0.0, 1.0 - 0.5 * (z2 + x2) + z2 * x2 / 3.0)),
            p.z * np.sqrt(max(0.0, 1.0 - 0.5 * (x2 + y2) + x2 * y2 / 3.0)),
        )) * radius
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    ob = bpy.data.objects.new(name, me); ob.location = location
    bpy.context.scene.collection.objects.link(ob)
    return ob

def lash_cage(name, head_ob, arch_pts, width=0.004, spike_indices=(1, 3), spike_vec=(0.003, -0.002, 0.004)):
    """Low-poly upper lash band with extruded spikes, Edge Crease 1.0, Mirror on head_ob, and Subdiv 1/2 [WL 0:03:50-0:12:47]."""
    bm = bmesh.new()
    ec = bm.edges.layers.float.new("crease_edge")
    vc = bm.verts.layers.float.new("crease_vert")
    lower = [bm.verts.new(p) for p in arch_pts]
    upper = [bm.verts.new((p[0], p[1] - 0.35 * width, p[2] + width)) for p in arch_pts]
    for i in range(len(arch_pts) - 1):
        bm.faces.new((lower[i], lower[i + 1], upper[i + 1], upper[i]))
    for i in spike_indices:
        if 0 <= i < len(arch_pts) - 1:
            tip = bm.verts.new(0.5 * (upper[i].co + upper[i + 1].co) + Vector(spike_vec))
            tip[vc] = 1.0
            bm.faces.new((upper[i], upper[i + 1], tip))
    for e in bm.edges:
        if e.is_boundary: e[ec] = 1.0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("Mirror", 'MIRROR')
    m.use_axis[0] = True; m.mirror_object = head_ob; m.merge_threshold = 0.001
    s = ob.modifiers.new("Subdivision", 'SUBSURF')
    s.levels = 1; s.render_levels = 2
    return ob
```

---

## 2. Clothes and accessories (stage 05) `[WL 0:44:40 to 2:07:10]`

1. **One live modifier stack for structured cloth `[WL 0:47:02, 1:00:44]`.** Sailor top (`Circle.001`), collar
   (`Cube.001`), waistband (`Circle.003`), bows (`Cube.006`), and loafers (`Plane.001`–`.003`) stay low-poly cages
   under `Mirror X (Clipping, Merge 0.001 m)` -> `Subdivision (Catmull-Clark 1/2, Optimal Display)` -> `Solidify
   (Simple, Offset -1, Rim Fill, 1.5–3.5 % of head height)`. Hold crisp seams (moc-toe welt, collar corners, zipper
   window) with **Edge Crease (`0.85–1.0`)** instead of dense support loops `[WL 1:06:31, 1:48:32]`. Fit cages over
   the body with `sculpt_strokes(brush="grab", strength=0.4)` directly on the low-poly cage `[WL 0:49:30, 1:00:58]`.
2. **Knife-pleat skirt from a zigzag star ring `[WL 0:48:46 to 0:55:30]`.** Alternate inner and outer radii around a
   waist circle, extrude down to the hem, add one horizontal mid-loop, mark vertical fold edges with `Edge Crease =
   1.0`, add `Subdivision (1/2)` + `Solidify (Offset -1)`, and flare the hem with `grab`.
3. **Sculpt-first, cage-second for complex sleeve folds `[WL 1:26:19, 1:55:15 to 2:07:02]`.** When fold placement is
   hard to guess in low-poly (puff sleeves), sculpt the folds first on a `Multires 4` proxy (`Crease Polish` 0.25,
   `Clay Strips` 0.5), then trace a clean ~350-vert low-poly Subdivision sleeve cage (`Project Individual Elements`
   snap) over that sculpt and weld it into the jacket (`Bridge Edge Loops`, `Merge by Distance 0.0001 m`).
4. **Hardware, straps, and cord lattices `[WL 1:19:16 to 1:55:00]`.**
   - **Buckles, rings, hair-clip curls:** edge outlines with `Skin (Branch Smoothing 0)` + `Subdivision`. Model one
     shoe or buckle in place, then put `Mirror (Mirror Object = head)` **last** to populate the opposite limb `[WL 1:09:09, 1:24:05]`.
   - **Straps & sashes:** 3D NURBS paths bevelled by a flat `BezierCircle` profile, twisted flat against skin with
     per-point `tilt` `[WL 1:20:43]`.
   - **Braided cord net:** one interlocking 2-strip tile with `Array (Fit Type = Fit Curve, Merge 0.01)` + `Curve`
     modifier + `Mirror Y` + `Subdivision` `[WL 1:33:49 to 1:43:44]`. When strands cross in one mesh, isolate each
     strand with a Face Set (or separate mesh) before Grab fitting.
   - **Radial motifs (clover/flower clip):** 1 petal + `Empty` rotated `-120°` (`360° / N`) driving an Object-Offset
     `Array` `[WL 1:52:36]`.

```python
# verified in 4.5.16 background: knife-pleat zigzag skirt cage with creased folds + Subdiv + Solidify [WL 0:48:46-0:55:30]
import bpy, bmesh
from math import pi, cos, sin

def pleated_skirt_cage(name, n_pleats=16, r_waist=0.13, r_hem=0.22, z_top=0.98, z_bot=0.72, pleat_depth=0.014, thickness=0.004):
    """Zigzag star ring extruded to the hem with creased inner/outer fold edges, Keep-Corners Subdiv, and Solidify."""
    bm = bmesh.new()
    ec = bm.edges.layers.float.new("crease_edge")
    n = n_pleats * 2
    rings = []
    for t, r_base in ((0.0, r_waist), (0.45, r_waist + 0.40 * (r_hem - r_waist)), (1.0, r_hem)):
        z = z_top + t * (z_bot - z_top)
        depth = pleat_depth * (0.45 + 0.55 * t)
        row = []
        for i in range(n):
            ang = 2.0 * pi * i / n
            r = r_base + (depth if i % 2 == 0 else -depth)
            row.append(bm.verts.new((r * cos(ang), r * sin(ang), z)))
        rings.append(row)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            for e in f.edges:
                if e.verts[0] in (r0[i], r1[i]) and e.verts[1] in (r0[i], r1[i]):
                    e[ec] = 0.85                             # vertical pleat fold edge
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    sub = ob.modifiers.new("Subdivision", 'SUBSURF')
    sub.levels = 1; sub.render_levels = 2; sub.uv_smooth = 'PRESERVE_CORNERS'
    sol = ob.modifiers.new("Solidify", 'SOLIDIFY')
    sol.solidify_mode = 'EXTRUDE'; sol.thickness = thickness; sol.offset = -1.0; sol.use_rim = True
    return ob
```

---

## 3. Hair: bevelled NURBS ribbons to straight UV strips (stage 08) `[WL 0:27:56 to 0:44:40, 3:10:28 to 4:10:46]`

Wulong never uses particle/Geometry-Nodes strand hair on an anime avatar. Every lock starts as a **3D NURBS Path**
bevelled by a flattened `BezierCircle` (`Resolution Preview = 12`, `Twist = Minimum`, `Fill Caps = False`, `Taper
Radius = Override`), tapered per control point with `radius` (`Alt+S`, `0.0` at the tip) and oriented flat to the
skull with `tilt` (`Ctrl+T`) `[WL 0:28:11]`:
1. Build in 4 groups over a mirrored, subdivided `Sphere` scalp cap (creased zigzag nape `[WL 0:41:34]`): **front
   bangs** -> **crown/ahoge/face-framing locks** -> **thigh-length back locks** -> **sideburn feather spikes**.
2. Convert the curves to mesh (`bpy.ops.object.convert(target='MESH')`), dissolve redundant lengthwise loops, weld tip
   poles (`Merge At Center`), and keep `Subdivision (1/2, UV Smooth = Keep Corners)` `[WL 3:10:28 to 3:36:43]`.
3. **Why this pays off twice:** every ribbon unwraps into one **straight vertical UV column** (stage 07 `Gridify`
   below), so 3–6 px strand lines and horizontal "angel ring" highlights can be painted straight in 2D (stage 09), and
   `Select Linked (Delimit: Seam)` isolates individual locks cleanly when adding hair bone chains (stage 10).

```python
# verified in 4.5.16 background: bevelled 3D NURBS ribbon -> clean quad mesh + pure-bmesh UV Gridify [WL 0:28:11, 3:50:05]
import bpy, bmesh
from math import radians

def gridify_quad_strip(me, uv_bounds=(0.05, 0.95, 0.02, 0.98)):
    """Pure-bmesh equivalent of Mio3 UV > Gridify (Standard) [WL 3:50:05]: map an all-quad tube or open strip
    onto a regular rectangular UV grid (u0..u1 across width, v0..v1 along length) with zero slant."""
    bm = bmesh.new(); bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    bm.faces.ensure_lookup_table()
    if not bm.faces or any(len(f.verts) != 4 for f in bm.faces):
        bm.free(); raise ValueError("gridify_quad_strip requires a non-empty all-quad mesh")
    # Find a starting corner or seam/boundary edge to anchor (u=0, v=0)
    start_f = bm.faces[0]
    for f in bm.faces:
        if any(e.is_boundary or e.seam for e in f.edges):
            start_f = f; break
    coords = {}                                              # loop -> (iu, iv) integer grid coordinates
    l0 = start_f.loops[0]
    for l in start_f.loops:
        if l.edge.is_boundary or l.edge.seam: l0 = l; break
    queue = [(l0, (0, 0), (1, 0), (0, 1))]
    visited = {start_f.index}
    face_uv = {}
    while queue:
        lp, orig, du, dv = queue.pop(0)
        f = lp.face
        l1 = lp.link_loop_next; l2 = l1.link_loop_next; l3 = l2.link_loop_next
        pts = [orig, (orig[0] + du[0], orig[1] + du[1]),
               (orig[0] + du[0] + dv[0], orig[1] + du[1] + dv[1]),
               (orig[0] + dv[0], orig[1] + dv[1])]
        face_uv[f.index] = list(zip((lp, l1, l2, l3), pts))
        sides = [
            (lp, orig, du, (-dv[0], -dv[1])),
            (l1, (orig[0] + du[0], orig[1] + du[1]), dv, du),
            (l2, (orig[0] + du[0] + dv[0], orig[1] + du[1] + dv[1]), (-du[0], -du[1]), dv),
            (l3, (orig[0] + dv[0], orig[1] + dv[1]), (-dv[0], -dv[1]), (-du[0], -du[1])),
        ]
        for side_l, n_orig, step_along, step_out in sides:
            e = side_l.edge
            if e.is_boundary or e.seam or len(e.link_faces) != 2: continue
            other = side_l.link_loop_radial_next
            nf = other.face
            if nf.index in visited: continue
            visited.add(nf.index)
            # `other` runs from side_l.link_loop_next.vert -> side_l.vert, so start at other.link_loop_next?
            # Match `other` directly: other.vert == side_l.link_loop_next.vert = n_orig + step_along
            o_start = (n_orig[0] + step_along[0], n_orig[1] + step_along[1])
            queue.append((other, o_start, (-step_along[0], -step_along[1]), step_out))
    all_pts = [p for items in face_uv.values() for _, p in items]
    us = [p[0] for p in all_pts]; vs = [p[1] for p in all_pts]
    if (max(us) - min(us)) > (max(vs) - min(vs)):            # keep width on U and ribbon length on V (vertical column)
        face_uv = {fi: [(lp, (iv, iu)) for lp, (iu, iv) in items] for fi, items in face_uv.items()}
        us, vs = vs, us
    u_min, u_max = min(us), max(us); v_min, v_max = min(vs), max(vs)
    u0, u1, v0, v1 = uv_bounds
    du_span = max(1, u_max - u_min); dv_span = max(1, v_max - v_min)
    for items in face_uv.values():
        for lp, (iu, iv) in items:
            lp[uv_layer].uv = (u0 + (u1 - u0) * (iu - u_min) / du_span,
                               v0 + (v1 - v0) * (iv - v_min) / dv_span)
    bm.to_mesh(me); bm.free(); me.update()

def nurbs_ribbon_to_strip_mesh(name, points, radii, tilts_deg, width=0.028, thickness=0.006, res_u=8):
    """Build a flattened-profile 3D NURBS hair lock [WL 0:28:11], convert to a clean quad mesh, seam one side edge,
    and Gridify its UVs into a vertical column."""
    prof_cu = bpy.data.curves.new(f"{name}_prof", 'CURVE'); prof_cu.dimensions = '2D'; prof_cu.resolution_u = 2
    sp = prof_cu.splines.new('POLY'); sp.points.add(3); sp.use_cyclic_u = True
    for pt, (x, y) in zip(sp.points, ((-0.5 * width, 0.0), (0.0, 0.5 * thickness), (0.5 * width, 0.0), (0.0, -0.5 * thickness))):
        pt.co = (x, y, 0.0, 1.0)
    prof_ob = bpy.data.objects.new(f"{name}_prof", prof_cu)
    bpy.context.scene.collection.objects.link(prof_ob)

    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.resolution_u = res_u; cu.twist_mode = 'MINIMUM'
    cu.bevel_mode = 'OBJECT'; cu.bevel_object = prof_ob; cu.use_fill_caps = False
    s = cu.splines.new('NURBS'); s.points.add(len(points) - 1)
    s.use_endpoint_u = True; s.order_u = min(4, len(points))
    for pt, co, r, t in zip(s.points, points, radii, tilts_deg):
        pt.co = (co[0], co[1], co[2], 1.0); pt.radius = max(0.02, r); pt.tilt = radians(t)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)

    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.name = f"{name}_mesh"
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
    bpy.data.objects.remove(prof_ob, do_unlink=True); bpy.data.curves.remove(prof_cu)

    # Mark one lengthwise seam along the tube so Gridify opens the 4-sided ribbon cleanly
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    # Walk one longitudinal edge chain from a end boundary loop
    end_edges = [e for e in bm.edges if e.is_boundary]
    if end_edges:
        v_cur = end_edges[0].verts[0]
        seen_v = {v_cur.index}
        while True:
            nxt = [e for e in v_cur.link_edges if not e.is_boundary and e.other_vert(v_cur).index not in seen_v]
            if not nxt: break
            # Pick the longitudinal edge (not on an end ring; minimal cross-ring angle)
            best = max(nxt, key=lambda e: abs((e.other_vert(v_cur).co - v_cur.co).normalized().z))
            best.seam = True
            v_cur = best.other_vert(v_cur); seen_v.add(v_cur.index)
    bm.to_mesh(me); bm.free()
    gridify_quad_strip(me)
    mesh_ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(mesh_ob)
    return mesh_ob
```

---

## 4. Retopology with costume borders in the body flow (stage 06) `[WL 2:07:46 to 3:09:08]`

1. **Subdiv-baked Shrinkwrap head cage (`Cube.012`) `[WL 2:07:46 to 2:18:05]`.** Build a very coarse (~270-vert) cage
   under `Mirror X (Clipping) -> Subdivision (1/2) -> Shrinkwrap (Nearest Surface Point, On Surface, Target = head
   sculpt)` in loop order: eyes -> mouth -> nose bridge -> nasolabial/cheek -> jaw -> ear -> 32-vert neck ring ->
   cranium. **Apply the stack** so Subdiv 1 becomes real topology (~2,000 verts), relax spacing with `sculpt_strokes(
   "grab", strength=0.4)` or `sculpt_relax`, re-add `Shrinkwrap` and apply, then delete `-X` and re-add `Mirror X`.
   Mark eyelid border edges sharp (`Edge > Mark Sharp`) `[WL 2:16:51]`.
2. **Trace tight garments directly into the body retopology (`Cube.014`) `[WL 2:19:41 to 3:03:10]`.** Instead of
   keeping separate thin meshes for stockings, panties, or sheer bras that poke through skin when knees and hips bend,
   trace the **stocking-top band and underwear V directly as quad edge loops** inside `Cube.014` (`Bridge Edge Loops`
   along the thigh band `[WL 2:47:18]`, `Relax Slide` on shins `[WL 2:50:15]`, 4-sided finger rings, separate
   subdivided fingernail cards `Plane.020`–`.024` `[WL 3:04:10]`). Those clean loops mark exact UV seams for crisp
   painted fabric borders in stage 09.

---

## 5. UVs: Gridified columns + Minimum Stretch (stage 07) `[WL 3:38:35 to 4:52:05]`

1. **Subdivision UV rule `[WL 3:48:07, 4:36:29]`.** On every mesh that keeps `Subdivision`, set `uv_smooth =
   'PRESERVE_CORNERS'` (`Keep Corners`) so sharpened trim and strap corners never pull inward.
2. **Two unwrap methods only:**
   - **Ribbons, cuffs, collar borders, waistbands, straps, stockings:** seam into strips and run `gridify_quad_strip`
     (above; Wulong uses Mio3 UV `Gridify` / `Align UVs`) `[WL 3:50:05, 4:18:39, 4:31:35]`. Every strip becomes a
     pixel-aligned rectangle so straight 2D lines (`Line` stroke) and repeating lace/zipper tiles wrap cleanly around
     3D curves.
   - **Head, body, jacket panels, shoes:** mark construction seams (`Select Mirror` across X) and unwrap with
     **Minimum Stretch** (`iterations=10, correct_aspect=True, margin=0.0`) or `Conformal` `[WL 4:11:46, 4:27:31, 4:42:38]`.
3. **Checker + manual atlas packing `[WL 4:30:36 to 4:50:44]`.** Inspect stretch and arrow orientation with a 2048
   checker before packing related collections (`Cloth`, `Hair`, `Face`, `Body`, `Acc`) into shared 2048 squares. Flip
   upside-down hair columns `180°` so root-to-tip gradients run the same way on every strand `[WL 4:07:49]`.

---

## 6. Hand-painted cel textures: mask-per-role layers + 2D round-trip (stage 09) `[WL 4:52:05 to 13:03:52]`

Wulong spends 8+ hours of video (496 of 907 labels) here. **Nothing is lit by scene lamps:**

1. **Standard unshifted display `[WL 4:52:12]`.** Set `scene.view_settings.view_transform = 'Standard'` and `look =
   'None'`. Flat painted colours appear verbatim in EEVEE and viewport captures.
2. **One `Solid Color` + 2048 black `Image Mask` per lighting role `[WL 4:57:37, 6:20:00, 7:35:12, 10:16:51]`.**
   Never paint RGB directly onto one flat bitmap (one slip ruins neighbouring tones). Instead, stack flat colour
   layers (`Mix` for base fills, highlights, rims, stripes, and reflected environment tints like `ShoeBlueTint` /
   `ShoePurpleTint` / `GreenShadowTrans`; `Multiply` for cel shadows `MainShadow`, `SecondShadow`, `AO`), each gated
   by a 2048×2048 black mask painted in white (`0..1`):
   - **Hard cel edges & stripes:** hard falloff (`Paint Hard`, 1–100 px; `Line` stroke at 1–6 px down Gridified UV
     columns for strand lines, collar stripes, sock ribs, and strap borders).
   - **Soft gradients:** smooth falloff (`Paint Soft`, 50–500 px) for crown-to-tip hair washes, blush, and skin
     transitions.
   - **Flame/claw tapers:** `Smear` (`strength = 0.6`, `spacing = 5%`) drags the end of a hard shadow or shoe/hair
     highlight into sharp anime points `[WL 5:32:52, 7:58:40, 10:18:44]`.
   - **Hair signature touches `[WL 5:29:37 to 6:34:07]`:** dark-blue-to-lavender base wash -> crown "angel ring"
     highlight band with gaps cut out -> **skin-tone fade on bang tips over the eyes** `[WL 5:42:39]` -> Multiply head
     cast shadow -> 3–6 px dark strand lines.
   - **Cross-layer `Stencil Mask` `[WL 5:49:21, 7:21:23, 8:04:32, 12:36]`:** load another layer's mask (e.g. a strap or
     zipper-tape mask) as the brush `Stencil Mask` (`UVMap`) so skin/cloth shadows stop dead at strap borders.
3. **3D-helper -> 2D mask round-trip for lace and zippers `[WL 6:50:39, 8:52:46 to 9:28:14, 9:56:39]`:**
   - Model repeating graphic geometry flat in Top Ortho (`Cube.017` figure-8 zipper array; `Cube.023` 3-Array hex
     tulle net; `Circle.022` 3-lobe scalloped border; 5-petal floral motif kit), render or rasterize white-on-black at
     2048×2048 over the exported UV layout, and plug that PNG straight in as the layer's mask (`Subtract`/`Multiply`
     or `Mix`). An agent can generate those exact 2048 masks programmatically with `PIL.ImageDraw` / numpy over the
     mesh's UV polygons!
4. **Fit geometry *to* the painted texture (`Correct UVs = Off`) `[WL 7:00:58, 7:08:38]`:** when a straight 2D zipper
   or stripe needs to follow a 3D seam, slide the mesh's edge loops with **`Vertex Slide` (`Correct UVs = False`)** so
   the 3D edges move onto the painted pixels without dragging the texture; nudge UV strips (`0.0004–0.018` proportional
   radius) for the reverse. Fit cloth and body **both ways** (`Grab` pushing hidden body inward under tight hems
   `[WL 0:51:01]` while `Inflate` swells exposed skin at garter edges `[WL 1:19:45]`).

```python
# verified in 4.5.16 background: pure-Blender node equivalent of Wulong's Ucupaint Solid-Color + 2048 black-mask stack
import bpy

def build_mask_layer_material(mat_name, base_rgba=(0.14, 0.17, 0.28, 1.0), layers=(), res=2048):
    """Build an unlit Standard-ready anime material whose base colour is overridden by ordered (role_name, blend_type,
    rgba) layers, each controlled by its own black `res x res` Non-Color mask image (`Mask_<mat>_<role>`) [WL 4:57:37].
    blend_type: 'MIX' (highlights, rims, stripes, tints) or 'MULTIPLY' (MainShadow, SecondShadow, AO)."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'

    mat = bpy.data.materials.new(mat_name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; uv.location = (-900, 0)
    cur = nt.nodes.new("ShaderNodeRGB"); cur.outputs[0].default_value = base_rgba; cur.location = (-700, 200)
    prev_socket = cur.outputs[0]

    for idx, (role, blend_type, rgba) in enumerate(layers):
        x = -450 + idx * 240
        img_name = f"Mask_{mat_name}_{role}"
        img = bpy.data.images.get(img_name) or bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = f"Tex_{role}"; tex.label = role
        tex.image = img; tex.interpolation = 'Linear'; tex.location = (x, -180)
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])

        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
        mix.blend_type = blend_type                          # 'MIX' or 'MULTIPLY'
        mix.clamp_result = True; mix.label = role; mix.location = (x, 160)
        nt.links.new(tex.outputs["Color"], mix.inputs["Factor"])
        nt.links.new(prev_socket, mix.inputs[6])             # A (RGBA input 6 in Blender 4.x ShaderNodeMix)
        mix.inputs[7].default_value = rgba                   # B (RGBA input 7)
        prev_socket = mix.outputs[2]                         # Result (RGBA output 2)

    em = nt.nodes.new("ShaderNodeEmission"); em.location = (-450 + len(layers) * 240 + 60, 160)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (em.location.x + 220, 160)
    nt.links.new(prev_socket, em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat
```

```python
# verified in 4.5.16 background: flatten the non-destructive mask stack to a single sRGB PNG for VRM / GLB / FBX export
import bpy, numpy as np

def flatten_mask_layers_to_image(img_name, base_rgba, layers_with_masks, res=2048):
    """Composite `(role, blend_type, rgba, mask_img_name)` layers in numpy into one sRGB `bpy.data.images` texture so
    glTF / VRM / FBX exporters (which ignore ShaderNodeMix chains) get the exact painted cel look with zero bake noise."""
    rgb = np.broadcast_to(np.array(base_rgba[:3], np.float32), (res, res, 3)).copy()
    for _, blend_type, rgba, mask_name in layers_with_masks:
        m_img = bpy.data.images[mask_name]
        px = np.empty(res * res * 4, np.float32); m_img.pixels.foreach_get(px)
        m = px.reshape(res, res, 4)[:, :, :1]
        col = np.array(rgba[:3], np.float32)
        target = rgb * col if blend_type == 'MULTIPLY' else np.broadcast_to(col, rgb.shape)
        rgb = rgb * (1.0 - m) + target * m
    out = np.ones((res, res, 4), np.float32); out[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    img = bpy.data.images.get(img_name) or bpy.data.images.new(img_name, width=res, height=res, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(out.ravel()); img.update()
    return img
```

---

## 7. Skeleton, 4-bone weights, and hair/skirt chains (stage 10) `[WL 13:03:52 to 14:07:51]`

1. **VRM 1.0 Humanoid skeleton fitted from T-pose into A-pose `[WL 13:03:52 to 13:05:51, 14:07:43]`:**
   - Wulong runs `Add VRM Humanoid` (`Bone tall = 1.70`, `head_ratio = 8.00`, `head_width_ratio = 0.67`,
     `eye_depth = -0.03`, `shoulder_in_width = 0.05`, `shoulder_width = 0.08`, `finger_1_2/2_3 = 0.75`,
     `leg_length_ratio = 0.50`, `leg_size = 0.26` `[WL 13:03:59]`) producing 54 deform bones (`root -> hips -> spine ->
     chest -> neck -> head`, `breast.L/R`, limbs + 30 finger phalanges).
   - Because the template spawns in T-pose while the character is modelled in A-pose, fit bone heads/tails in
     **Armature Edit Mode** (never Pose Mode) with `Connected` Smooth Proportional Editing: place `toes` on `Z = 0` in
     Right Ortho, spine/neck/head inside the isolated torso, slope arms down to the mesh (`Roll = 38°` `[WL 13:05:37]`,
     `breast.L` `Roll = 94°` `[WL 13:05:51]`), and turn **`Axes` (`Position: Tail`)** on to align every finger joint's
     curl axis `[WL 13:04:55]`. Verify all Required and Optional slots in `VRM 1.0 > Humanoid` `[WL 14:07:43]`.
2. **Seamless two-object neck join + 4-influence cap + paint while bent `[WL 13:06:05 to 13:36:28]`:**
   - Keep `Armature` **last** (`Subdivision -> Mirror -> Armature`, `Preserve Volume = False`) `[WL 13:28:33]`.
   - **Two-mesh neck-seam lock `[WL 13:06:20 to 13:06:34]`:** because head (`Cube.012`) and body (`Cube.014`) stay
     separate objects, brush painting alone cracks their shared neck border. Weight `Cube.012` `1.0` to `head`, then on
     the matching neck-ring vertices use `N-panel > Item > Vertex Weights > Copy` (`copy_seam_weights` below: e.g.
     `neck 0.911`, `head 0.056`, `chest 0.008`) so coincident head/body seam vertices carry **identical** bone weights.
   - Cap every vertex at **`<= 4` influences** and prune `< 0.01` (`limit_and_normalize_weights`, matching Handy Weight
     Edit `[WL 13:08:26]`), rotating each joint in Local Z/X (`R Z Z`) after every pass. Transfer multi-layer jacket and
     open lace-cape gradients from smooth sculpted proxies (`dummy`, `cloak_dummy` `[WL 13:17:06, 13:32:12]`).
3. **How hair, skirt, tie, and hem chains are rigged `[WL 13:26:22, 13:36:28 to 14:07:51]`:**
   - **`Hair` bone collection (`hair_f_*`, `hair_l_*`, `hair_sr_*`, `hair_b_*`) `[WL 13:49:21 to 14:00:12]`:** draw one
     root-to-tip bone per lock parented to `head`, run **`Armature > Subdivide`** (`Number of Cuts = 2` -> 3 bones on
     front/side bangs; 5–8 bones along long rear locks), and curve joints to the strand in Front/Side/Back Ortho. To
     weight without cross-strand bleed: flood the whole hair mesh `1.0` to `head`, select **one single ribbon** in Edit
     Mode via **`Select Linked (Delimit: Seam)`** `[WL 13:52:43]` with `Auto Normalize` on, and sweep a smooth linear
     falloff down that strand's chain with the **Weight Paint `Gradient` (`Linear`) tool** `[WL 13:52:58]`
     (`weight_hair_ribbon_chain` below).
   - **`Skirt` (`skirt_<col>_<row>`, `24 × 5` grid) + ties & hems `[WL 13:26:22, 13:39:24 to 14:07:43]`:** duplicate
     radial pleat chains around the skirt, assign `1.0` to hem edge loops in Edit Mode, paint smooth custom-curve
     patches per bone, and fade the waistband into `spine`; add `chest_tie_0..2` on the tie and short `shirt_end_*_*`
     bones along the jacket hem and zipper corners `[WL 14:07:01]`.
```python
# verified in 4.5.16 background: VRM Humanoid skeleton + Skirt/Hair bone chains + 4-bone weight cap [WL 13:03:52-14:00:12]
import bpy, numpy as np
from mathutils import Vector

def vrm_humanoid_armature(name="Armature", h=1.70):
    """Create a clean VRM/Unity Humanoid deform skeleton scaled to height `h` [WL 13:03:52]."""
    arm = bpy.data.armatures.new(f"{name}_data"); arm.show_axes = True
    ob = bpy.data.objects.new(name, arm); ob.show_in_front = True
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    base_col = arm.collections.new("Bones")

    def add_b(bname, head, tail, parent=None, connect=False, col=base_col):
        b = eb.new(bname); b.head = Vector(head) * h; b.tail = Vector(tail) * h
        if parent: b.parent = eb[parent]; b.use_connect = connect
        col.assign(b); return b

    add_b("root", (0, 0, 0.00), (0, 0, 0.08))
    add_b("hips", (0, 0, 0.53), (0, 0, 0.60), "root")
    add_b("spine", (0, 0, 0.60), (0, 0, 0.71), "hips", True)
    add_b("chest", (0, 0, 0.71), (0, 0, 0.83), "spine", True)
    add_b("neck", (0, 0, 0.83), (0, 0, 0.88), "chest", True)
    add_b("head", (0, 0, 0.88), (0, 0, 1.00), "neck", True)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        add_b(f"breast.{side}", (0.055 * sx, -0.04, 0.76), (0.065 * sx, -0.09, 0.74), "chest")
        add_b(f"shoulder.{side}", (0.03 * sx, 0.0, 0.82), (0.095 * sx, 0.0, 0.82), "chest")
        add_b(f"upper_arm.{side}", (0.095 * sx, 0.0, 0.82), (0.22 * sx, 0.0, 0.69), f"shoulder.{side}", True)
        add_b(f"lower_arm.{side}", (0.22 * sx, 0.0, 0.69), (0.33 * sx, -0.01, 0.57), f"upper_arm.{side}", True)
        add_b(f"hand.{side}", (0.33 * sx, -0.01, 0.57), (0.37 * sx, -0.01, 0.53), f"lower_arm.{side}", True)
        for fi, fname in enumerate(("thumb", "index", "middle", "ring", "little")):
            y_off = -0.03 + fi * 0.011
            p0 = (0.37 * sx, y_off, 0.53)
            for seg_i, seg in enumerate(("proximal", "intermediate", "distal")):
                a = (p0[0] + 0.014 * seg_i * sx, p0[1], p0[2] - 0.012 * seg_i)
                b = (p0[0] + 0.014 * (seg_i + 1) * sx, p0[1], p0[2] - 0.012 * (seg_i + 1))
                par = f"hand.{side}" if seg_i == 0 else f"{fname}_{('proximal', 'intermediate')[seg_i - 1]}.{side}"
                add_b(f"{fname}_{seg}.{side}", a, b, par, seg_i > 0)
        add_b(f"upper_leg.{side}", (0.055 * sx, 0.0, 0.53), (0.060 * sx, 0.0, 0.29), "hips")
        add_b(f"lower_leg.{side}", (0.060 * sx, 0.0, 0.29), (0.060 * sx, 0.01, 0.05), f"upper_leg.{side}", True)
        add_b(f"foot.{side}", (0.060 * sx, 0.01, 0.05), (0.060 * sx, -0.06, 0.015), f"lower_leg.{side}", True)
        add_b(f"toes.{side}", (0.060 * sx, -0.06, 0.015), (0.060 * sx, -0.10, 0.01), f"foot.{side}", True)
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob

def add_secondary_chain(arm_ob, collection_name, prefix, world_points, parent_bone):
    """Add an articulated secondary chain (e.g. `skirt_0_0..3` in `Skirt` or `hair_bang_0..2` in `Hair`) [WL 13:39:24, 13:49:21]."""
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode='EDIT')
    arm = arm_ob.data; inv = arm_ob.matrix_world.inverted()
    bcol = arm.collections.get(collection_name) or arm.collections.new(collection_name)
    names = []
    for i in range(len(world_points) - 1):
        bname = f"{prefix}_{i}"
        b = arm.edit_bones.new(bname)
        b.head = inv @ Vector(world_points[i]); b.tail = inv @ Vector(world_points[i + 1])
        b.parent = arm.edit_bones[parent_bone if i == 0 else names[-1]]
        b.use_connect = (i > 0)
        bcol.assign(b); names.append(bname)
    bpy.ops.object.mode_set(mode='OBJECT')
    return names

def limit_and_normalize_weights(mesh_ob, deform_groups=None, limit=4, min_weight=0.01):
    """Pure-bpy equivalent of Handy Weight Edit (VertexGroup Limit=4, Remove Weight=0.01) [WL 13:08:26]."""
    vgs = mesh_ob.vertex_groups
    allowed = {vg.index for vg in vgs if deform_groups is None or vg.name in deform_groups}
    me = mesh_ob.data
    cleaned = 0
    for v in me.vertices:
        pairs = [(g.group, float(g.weight)) for g in v.groups if g.group in allowed and g.weight >= min_weight]
        pairs.sort(key=lambda x: x[1], reverse=True)
        keep = pairs[:limit]
        tot = sum(w for _, w in keep)
        # Remove old deform weights on this vertex and write normalized top-`limit`
        for g in list(v.groups):
            if g.group in allowed:
                vgs[g.group].remove([v.index])
        if tot > 0.0:
            for gi, w in keep:
                vgs[gi].add([v.index], w / tot, 'REPLACE')
            cleaned += 1
    return cleaned

def copy_seam_weights(src_ob, dst_ob, tol=2e-3):
    """Copy exact vertex weights across coincident boundary vertices (e.g. separate head `Cube.012` <-> body `Cube.014`
    neck seam) so separate meshes deform without cracking [WL 13:06:20-13:06:34]."""
    sw = np.array([src_ob.matrix_world @ v.co for v in src_ob.data.vertices], np.float64)
    dw = np.array([dst_ob.matrix_world @ v.co for v in dst_ob.data.vertices], np.float64)
    matched = 0
    for di, p in enumerate(dw):
        d2 = ((sw - p) ** 2).sum(axis=1)
        si = int(d2.argmin())
        if np.sqrt(d2[si]) > tol: continue
        for vg in dst_ob.vertex_groups: vg.remove([di])
        for g in src_ob.data.vertices[si].groups:
            gname = src_ob.vertex_groups[g.group].name
            dvg = dst_ob.vertex_groups.get(gname) or dst_ob.vertex_groups.new(name=gname)
            dvg.add([di], float(g.weight), 'REPLACE')
        matched += 1
    return matched

def weight_hair_ribbon_chain(hair_ob, root_bone, chain_bones, v_Indices=None):
    """Pure-bpy equivalent of Seam-isolated strand selection + Auto-Normalized Linear Gradient [WL 13:52:43-13:53:27]:
    keep `root_bone` (`head`) = 1.0 at the strand root (Z max) and blend linearly through `chain_bones` to the tip."""
    me = hair_ob.data
    idxs = list(range(len(me.vertices))) if v_Indices is None else list(v_Indices)
    zs = np.array([(hair_ob.matrix_world @ me.vertices[i].co).z for i in idxs], np.float64)
    z_hi, z_lo = float(zs.max()), float(zs.min())
    span = max(1e-6, z_hi - z_lo)
    all_bones = [root_bone, *chain_bones]
    vgs = [hair_ob.vertex_groups.get(b) or hair_ob.vertex_groups.new(name=b) for b in all_bones]
    m = len(all_bones) - 1
    for vi, z in zip(idxs, zs):
        t = np.clip((z_hi - z) / span, 0.0, 1.0) * m         # 0 at root (`head`), m at tip (last chain bone)
        lo = min(int(np.floor(t)), m - 1); frac = float(t - lo)
        for vg in vgs: vg.remove([vi])
        if 1.0 - frac >= 0.01: vgs[lo].add([vi], 1.0 - frac, 'REPLACE')
        if frac >= 0.01: vgs[lo + 1].add([vi], frac, 'REPLACE')
    return len(idxs)
```

---

## 8. Eye, lash, and ARKit 52 facial rigging (stage 10b) `[WL 14:07:51 to 14:32:59]`

1. **Join all face & eye parts as disconnected islands in one mesh (`Eye | Cube.012`) `[WL 14:07:57]`:**
   - Merge the retopo face skin (`Cube.012`), creased 3D upper/lower lashes & brows (`Cube`, `Edge Crease = 1.0`),
     radial polar-fan iris (`Circle`), curved sclera (`Mesh`), `EyeShadow` strip (`Cube.015`), and teeth/tongue
     (`Cube.013`) into **one object** (`3,643` verts, weighted `1.0` to `head`), **without welding vertices between
     parts**. Keeping each part a separate topological island lets `Connected` Smooth Proportional Editing (`L` /
     `Connected = True`) move or rotate a brow, lash spike, or iris cleanly without pulling adjacent skin `[WL 14:08:10, 14:14:46]`.
   - Add `Basis` plus a visual divider key `====arkit====` (muted, value `0`), then build each ARKit key at `Value =
     1.0` (`Relative To: Basis`).
2. **Flat-anime eye gaze via 2D-sliding radial iris keys (`eyeLookUp/Down/In/Out`) `[WL 14:08:50 to 14:09:03]`:**
   - Rotating a 3D sphere breaks flat anime profiles. Instead, gaze is driven by sliding (and slightly scaling) the
     flat/concave radial-fan iris island inside the sclera pocket across the 8 `eyeLook*Left/Right` shape keys—zero
     eyeball bone rotation needed, and the iris never pokes through the cheek.
3. **5-step 3D-lash blink (`eyeBlinkLeft/Right`) `[WL 14:09:42 to 14:12:59]`:**
   1. **Hide (`H`) the upper eyelash island** first `[WL 14:09:42]`.
   2. Pull the **upper-lid skin loop** straight down onto the lower-lid rim until the skin slit seals `[WL 14:09:55]`.
   3. **Unhide (`Alt+H`) the upper lash blade** `[WL 14:10:09]`, move it down onto the closed lid line, and `Select
      Linked` + `Rotate` (`+14.3°`) outer lash spikes to follow the closed arc `[WL 14:10:22–14:10:48]`.
   4. **Side-profile tuck `[WL 14:11:01]`:** switch to Side View and **rotate the lash blade inward (`-5.8°`)** so the
      3D blade lies flush against the closed lid and zero white sclera peeks out in profile.
   5. **Lower-lash tuck `[WL 14:11:41–14:12:07]`:** in wireframe, tuck the tiny creased lower-lash spikes just under
      the closed upper lash band.
4. **Oral cavity on `Basis`, stacked correctives, and `Left -> Right` mirroring `[WL 14:13:13 to 14:32:59]`:**
   - **Stacked keys (`eyeSquint*` & `mouthClose`):** test/sculpt `eyeSquintLeft` both standalone and **with
     `eyeBlinkLeft = 1.0`** for a clean `>_<` wince `[WL 14:13:13–14:13:26]`, and sculpt **`mouthClose` while
     `jawOpen = 1.0`** (`add_stacked_corrective_key` below) so it seals the lips over an open jaw `[WL 14:26:26]`.
   - **Inner mouth on `Basis` `[WL 14:15:13–14:17:10]`:** switch active key to `Basis` to extrude, UV-unwrap (`Angle
     Based`), and paint (`Paint Hard` 6 px dark red) the inner-mouth bag so all 52 keys inherit it; use Sculpt `Grab`
     (`0.4`) directly on `cheekPuff` for soft cheek volume `[WL 14:14:05]`.
   - **Build `*Left`, mirror to `*Right` `[WL 14:24:27, 14:27:55]`:** `New Shape From Mix + Mirror Shape Key`
     (`mirror_shape_key_from_mix` below).
```python
# verified in 4.5.16 background: complete ARKit 52 key set, L->R shape-key mirror, and jawOpen+mouthClose corrective [WL 14:07:57-14:32:51]
import bpy, bmesh, numpy as np

ARKIT_52 = (
    # Brows (5)
    "browInnerUp", "browDownLeft", "browDownRight", "browOuterUpLeft", "browOuterUpRight",
    # Eyes (14)
    "eyeLookUpLeft", "eyeLookUpRight", "eyeLookDownLeft", "eyeLookDownRight",
    "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight",
    "eyeBlinkLeft", "eyeBlinkRight", "eyeSquintLeft", "eyeSquintRight", "eyeWideLeft", "eyeWideRight",
    # Cheeks & nose (5)
    "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft", "noseSneerRight",
    # Jaw (4)
    "jawOpen", "jawForward", "jawLeft", "jawRight",
    # Mouth & tongue (24)
    "mouthFunnel", "mouthPucker", "mouthLeft", "mouthRight",
    "mouthRollUpper", "mouthRollLower", "mouthShrugUpper", "mouthShrugLower",
    "mouthClose",
    "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthUpperUpLeft", "mouthUpperUpRight",
    "mouthLowerDownLeft", "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight",
    "mouthStretchLeft", "mouthStretchRight", "tongueOut",
)

def ensure_arkit_keys(face_ob):
    """Ensure `Basis` + all 52 ARKit camelCase shape keys exist in canonical order (0..1 range, Relative to Basis)."""
    if not face_ob.data.shape_keys:
        face_ob.shape_key_add(name="Basis", from_mix=False)
    kb = face_ob.data.shape_keys.key_blocks
    for kname in ARKIT_52:
        k = kb.get(kname) or face_ob.shape_key_add(name=kname, from_mix=False)
        k.slider_min = 0.0; k.slider_max = 1.0; k.value = 0.0
    return len(ARKIT_52)

def mirror_shape_key_from_mix(face_ob, src_key, dst_key, tol=1e-4):
    """Pure-numpy equivalent of New Shape From Mix + Mirror Shape Key [WL 14:27:55]: copy `src_key`'s displacement
    mirrored across X=0 into `dst_key` on a symmetric mesh (no viewport context required)."""
    kb = face_ob.data.shape_keys.key_blocks
    n = len(face_ob.data.vertices)
    basis = np.empty(n * 3, np.float64); kb["Basis"].data.foreach_get("co", basis); basis = basis.reshape(n, 3)
    src = np.empty(n * 3, np.float64); kb[src_key].data.foreach_get("co", src); src = src.reshape(n, 3)
    delta = src - basis

    # Match each vertex i at (x, y, z) to its mirror partner j at (-x, y, z)
    flipped = basis * np.array((-1.0, 1.0, 1.0))
    d2 = ((basis[:, None, :] - flipped[None, :, :]) ** 2).sum(axis=2)
    partner = d2.argmin(axis=1)
    if np.sqrt(d2[np.arange(n), partner].max()) > tol:
        raise ValueError("mesh is not X-symmetric within tol; symmetrize Basis before mirroring shape keys")
    mirrored_delta = delta[partner] * np.array((-1.0, 1.0, 1.0))
    dst = kb.get(dst_key) or face_ob.shape_key_add(name=dst_key, from_mix=False)
    dst.data.foreach_set("co", (basis + mirrored_delta).ravel())
    face_ob.data.update()
    return int((np.linalg.norm(mirrored_delta, axis=1) > 1e-7).sum())

def add_stacked_corrective_key(face_ob, active_key, corrective_key, target_local_co):
    """Write `corrective_key` (e.g. `mouthClose`) so that `Basis + active_key(1.0) + corrective_key(1.0) == target_local_co`
    [WL 14:26:26]: lets `mouthClose` seal the lips cleanly while `jawOpen = 1.0`."""
    kb = face_ob.data.shape_keys.key_blocks
    n = len(face_ob.data.vertices)
    basis = np.empty(n * 3, np.float64); kb["Basis"].data.foreach_get("co", basis); basis = basis.reshape(n, 3)
    act = np.empty(n * 3, np.float64); kb[active_key].data.foreach_get("co", act); act = act.reshape(n, 3)
    corr = kb.get(corrective_key) or face_ob.shape_key_add(name=corrective_key, from_mix=False)
    # Basis + (act - Basis) + (corr - Basis) == target  =>  corr = target - act + Basis
    corr_co = np.asarray(target_local_co, np.float64).reshape(n, 3) - act + basis
    corr.data.foreach_set("co", corr_co.ravel())
    face_ob.data.update()
    return corr

def join_face_islands(face_ob, part_obs, head_bone="head"):
    """Close the ch.52->53 off-camera cut: merge `part_obs` (lashes, brows, radial iris, sclera, teeth) into `face_ob`
    as disconnected topological islands (preserving materials and UVs), weight 1.0 to `head_bone`, and return
    `{part_name: list_of_vertex_indices}` so Connected edits address each island cleanly."""
    bm = bmesh.new(); bm.from_mesh(face_ob.data)
    bm.loops.layers.uv.verify()
    ranges = {face_ob.name: list(range(len(bm.verts)))}
    inv_face = face_ob.matrix_world.inverted()
    for pob in part_obs:
        start = len(bm.verts)
        mat_map = {}
        for si, slot in enumerate(pob.material_slots):
            if slot.material:
                existing = [i for i, m in enumerate(face_ob.data.materials) if m == slot.material]
                if existing:
                    mat_map[si] = existing[0]
                else:
                    face_ob.data.materials.append(slot.material)
                    mat_map[si] = len(face_ob.data.materials) - 1
        me_tmp = pob.data.copy()
        me_tmp.transform(inv_face @ pob.matrix_world)
        bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        if mat_map:
            for f in bm.faces:
                if all(v.index >= start for v in f.verts) and f.material_index in mat_map:
                    f.material_index = mat_map[f.material_index]
        ranges[pob.name] = list(range(start, len(bm.verts)))
        bpy.data.objects.remove(pob, do_unlink=True)
    bm.to_mesh(face_ob.data); bm.free(); face_ob.data.update()
    vg = face_ob.vertex_groups.get(head_bone) or face_ob.vertex_groups.new(name=head_bone)
    vg.add(list(range(len(face_ob.data.vertices))), 1.0, 'REPLACE')
    return ranges

def build_eye_look_keys(face_ob, iris_verts_l, iris_verts_r, dx=0.0035, dz=0.0028):
    """Close the ch.52->53 off-camera cut [WL 14:08:50-14:09:03]: populate the 8 flat-anime ARKit gaze keys by sliding
    each radial-fan iris island inside its socket (+X = character Left, +Z = Up; In moves toward X=0)."""
    ensure_arkit_keys(face_ob)
    kb = face_ob.data.shape_keys.key_blocks
    n = len(face_ob.data.vertices)
    basis = np.empty(n * 3, np.float64); kb["Basis"].data.foreach_get("co", basis); basis = basis.reshape(n, 3)
    moves = (
        ("eyeLookInLeft", iris_verts_l, (-dx, 0.0, 0.0)),
        ("eyeLookOutLeft", iris_verts_l, (dx, 0.0, 0.0)),
        ("eyeLookUpLeft", iris_verts_l, (0.0, 0.0, dz)),
        ("eyeLookDownLeft", iris_verts_l, (0.0, 0.0, -dz)),
        ("eyeLookInRight", iris_verts_r, (dx, 0.0, 0.0)),
        ("eyeLookOutRight", iris_verts_r, (-dx, 0.0, 0.0)),
        ("eyeLookUpRight", iris_verts_r, (0.0, 0.0, dz)),
        ("eyeLookDownRight", iris_verts_r, (0.0, 0.0, -dz)),
    )
    for kname, v_idxs, shift in moves:
        co = basis.copy()
        co[np.asarray(v_idxs, int)] += np.array(shift, np.float64)
        kb[kname].data.foreach_set("co", co.ravel())
    face_ob.data.update()
    return len(moves)
```

---

## Verified in Blender 4.5.16

`scripts/anime_vrm_check.py` extracts all seven Python blocks above verbatim from this file and runs them in
`blender --background --factory-startup` (10 of 10 checks passing):
- `round_cube` + `lash_cage`: 384 all-quad manifold faces + mirrored subdivided creased lash cage;
- `nurbs_ribbon_to_strip_mesh` + `gridify_quad_strip`: all-quad hair ribbon mesh with UVs on an exact rectangular grid;
- `pleated_skirt_cage`: evaluated `Subdivision + Solidify` skirt shell with creased pleats and `non_manifold == 0`;
- `build_mask_layer_material` + `flatten_mask_layers_to_image`: `Standard` mask-layer shader tree + lossless numpy bake
  to one sRGB export texture;
- `vrm_humanoid_armature` + `add_secondary_chain` + `limit_and_normalize_weights` + `weight_hair_ribbon_chain` +
  `copy_seam_weights`: 54 humanoid bones + `Skirt`/`Hair` chains, `<= 4` normalized weights per vertex, linear root-to-tip
  ribbon gradient, and identical neck-seam weights;
- `join_face_islands` + `build_eye_look_keys` + `ensure_arkit_keys` + `mirror_shape_key_from_mix` +
  `add_stacked_corrective_key` + `.glb` export: disconnected multi-island face join, 8 sliding-iris gaze keys, all 52
  ARKit keys in canonical order, `+X -> -X` mirroring, `jawOpen + mouthClose` lip seal, and verified `.glb` skin + morph
  export.

---

## Gaps: video cuts vs. skill limits

1. **Closed in code here (off-camera in Wulong's video):**
   - Joining face/lash/iris/teeth as disconnected islands (`join_face_islands`) and building the 8 sliding-iris
     `eyeLook*` keys (`build_eye_look_keys`), which happened between ch. 52 (`[WL 14:07:43]`) and ch. 53
     (`[WL 14:07:57]`).
   - Flattening the multi-mask layer stack to a single sRGB PNG (`flatten_mask_layers_to_image`) and exporting `.glb` /
     `.fbx` with deform bones + 52 ARKit morph targets after `[WL 14:32:59]`.
2. **Remaining limits an agent still faces (honest skill boundaries):**
   - **Hand-painted brush strokes & Krita freehand motifs:** the node/mask architecture and UV `Gridify` are scripted,
     but painting expressive anime shadow wedges, `Smear` (`0.6`) flame tapers, and Krita floral motifs still relies on
     `project_paint` from 2D concept art or programmatic PIL/numpy UV-space rasterization rather than a live pen tablet.
   - **Engine-side SpringBone / KawaiiPhysics tuning:** Blender exports the weighted `Skirt` (`skirt_<col>_<row>`),
     `Hair` (`hair_f/l/sr/b_*`), and `chest_tie_*` bone chains cleanly in `.glb`/`.fbx`, while `.vrm` export and
     SpringBone stiffness/collider values require either the VRM add-on installed in Blender or setup in Unity / Unreal /
     Warudo / VSeeFace.
