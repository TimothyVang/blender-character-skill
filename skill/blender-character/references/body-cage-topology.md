# Body cage: low-poly cage, subdivide once (2AM)

Source: 2AM ([@2amgoodnight](https://www.youtube.com/@2amgoodnight)),
[Method Revealed! How to Make Beautiful 3D Bodies Like a Pro](https://www.youtube.com/watch?v=NO7a5AUef7U)
(27 min 28 s, narrated, uploaded 2025-10-10, Blender 4.x with the Auto Mirror and LoopTools add-ons). All 44
one-minute study sheets (0:00 to 27:28) were read, with extra frames pulled at every topology step; 112 labels are
in `annotations/NO7a5AUef7U/`. Timestamps `[2AM mm:ss]` are video time. Counts marked "read" come off the
viewport statistics overlay; the rest is the artist's narration or our inference, said where it applies.

The artist studied HoYoverse (Genshin Impact) gacha body meshes and rebuilt one from scratch. The body is the only
subject: head, hands and feet are separate videos.

**The method is not tied to the gacha style.** A gacha female body is the video's example, but every step works
for any character body: male or female, realistic or stylized, heroic or slim, human or humanoid creature. Only the
ring table (the proportions) and the optional breast step change; the cage, the apply-once rule, the topology rules
and the limb method stay the same. `body_cage` ships a `RINGS_FEMALE` and a `RINGS_MALE` table. For other
proportions (chibi, heroic, a creature torso), write the table from the references: ring heights from the side
picture, half widths from the front, front and back depths from the side.

## When to use it

Use it to build the **body of any character that will be rigged or animated**, when the mesh must bend well and
stay light. The video's body is about 5,200 vertices with placeholder hands and feet, before the head. Every loop
is placed by hand, so there is nothing to retopologize.

- **Any route, as the body base:** the cage gives a clean, all-round-loop body in minutes. Sculpt on top of it
  (Multires, or a copy that stage 06 shrinkwraps back onto it), or keep it as the final game mesh.
- **Sculpt route:** for a realistic or film body, start stage 02's torso and limbs from this cage instead of
  separate primitives. Stage 04's detail sculpt then goes on a subdivided copy, and this cage, after stage 4 below,
  is a ready retopology for the body in stage 06.
- **Anime / VRM route:** this replaces the Round Cube body start of `anime-vrm-route.md` section 1. Wulong's head,
  clothes, hair, paint and rig steps stay as they are.
- **Low-poly game route:** stop before the apply (stage 3) for a very light body, or apply once for a denser,
  smoother one than Nhij Quang's 9.4k-vertex whole character.

The skill's likeness and clay gates (`clay-first.md`, `likeness-1to1.md`) still apply whenever reference pictures
exist.

## The idea `[2AM 01:08-01:42]`

A very low-poly body with a few hundred faces, subdivided **once**, has about the density of a HoYoverse body. So
work in three phases:

1. Model a minimal mirrored cage.
2. Give it HoYo-like contours with `Grab` while an unapplied `Subdivision` previews the result.
3. Apply the subdivision, then hand-edit the topology and add the limbs at the new density.

Low to high is easier: "it's always easier to go from lower poly and add detail than start high and then subtract"
`[2AM 24:14]`.

### What the HoYo body does `[2AM 00:42-01:20]`

Shown on a Genshin body next to the artist's own:

- **Loops:** neat straight loops wherever possible.
- **Density:** higher in folds and other high-deformation areas, lower where little bends.
- **Legs:** very gentle contours that still mark the key anatomy.
- **Hips:** an **angled (diagonal) edge flow**, so the leg deforms well both forward and sideways.
- **Breasts:** **radial** flow that turns **square** where it meets the torso grid.
- **Pose:** a **relaxed A-pose**.

### The same rules on any body

These are deformation rules, so they hold for every body type. What changes per character:

| Body | What changes | What stays |
|---|---|---|
| Female, any style | `RINGS_FEMALE`, breast step on | everything |
| Male | `RINGS_MALE`, `breasts=False`. Shape the pecs with Grab, then use the stage 4 breast edits as pec edits: the sharp edge along the pec's lower border, the pec-to-armpit edge, armpit loops | gusset, sockets, apply once, limb rings |
| Realistic or muscular | One extra loop per muscle contour on the limbs (deltoid, biceps, forearm, quad, calf) and extra torso loop cuts after the cage; sculpt detail on a subdivided copy | loop counts round the body, triangles only where little bends |
| Chibi or super-deformed | Build at adult proportions, then select-and-scale whole loops (2AM scales the torso Z 0.938 the same way `[2AM 12:31]`) to shorten torso and limbs; fewer limb rings | the cage steps |
| Heavy or child | Your own ring widths and depths; more loops where flesh folds (belly, under the chest) | density in folds |
| Humanoid creature | Your own ring table; extra openings by deleting one vertex (tail, wings) and extruding the 8-loop | socket method, apply once |

A ring table always has 8 rows: the shoulder socket opens on row 7 and the breast on row 4. Add more torso loops
with loop cuts after the cage, not more rows. Crotch, shoulder-top and neck heights are fixed at adult fractions of
`H`; change body length afterwards by scaling whole loops. The pose is a relaxed A-pose for every body; stage 10
rigs it.

### Checkpoints read on screen

The video's numbers, and what `body_cage` below gives with the female table:

| Checkpoint | Video | `body_cage` |
|---|---|---|
| Pelvis cage, one half (edit mode) `[2AM 05:09, 05:18]` | 36 v / 25 f (24 quads + **1 tri**), then 44 v / 33 f with the thigh extruded | pelvis with 1 tri, 8-vert leg ring |
| Whole cage, one half, before apply `[2AM 13:09]` | 144 v / 125 f | 119 v / 100 f |
| Mirror + Subdivision 1, evaluated `[2AM 13:19]` | 1,031 v / 998 f | 831 v / 798 f |
| After apply + re-mirror, one half `[2AM 13:24]` | 539 v / 499 f, 47 seam verts | 439 v / 399 f |
| After topology edits, one half `[2AM 19:36]` | 637 v / 606 f | (manual step) |
| Open rings after apply `[2AM 19:56]` | arm **12**, leg **16** | arm **12**, leg **16**, neck 9 (half) |
| With arms, legs, placeholder hands and feet, evaluated `[2AM 24:15]` | 5,212 v / 5,308 f / 10,386 tris | 1,385 v with legs, arms and mitten hands (no feet), before contour loops are multiplied |

## Settings read on screen

| What | Setting |
|---|---|
| Auto Mirror | Axis X, Orientation Negative, Cut and Mirror on, Use Clip on, Apply Mirror off `[2AM 02:12]` |
| Mirror modifier | Axis X, Clipping on, Merge on at 0.001 m `[2AM 02:12]`. Clipping goes **off** while the breast is extruded from a loop that touches the centre ("unless you want a uni boob") and back on afterwards `[2AM 11:17-12:53]` |
| Subdivision Surface | Catmull-Clark, Levels Viewport **1**, Render **2**, Optimal Display, below Mirror, **not applied** until stage 4 `[2AM 06:51]` |
| Sculpt Grab | Strength **0.400**, radius 63 to 225 px. Use a small radius near the centre line or the mirror seam tears `[2AM 07:05]` |
| Loop Cut | `Ctrl+R`, Number of Cuts 4 for the torso `[2AM 08:00]`, otherwise 1. Smoothness 0, Falloff Inverse Square |
| Neck crease | `Shift+E` Edge Crease **0.480** on the neck transition `[2AM 08:44]` |
| LoopTools Circle | Best Fit, Flatten on, Regular on `[2AM 05:09, 09:48]` |
| LoopTools Relax | Cubic, Iterations 1, Regular on; repeated 10 to 18 times from Quick Favorites (`Q`) on an isolated region `[2AM 16:07, 21:56]` |
| Proportional editing | `O`, Falloff **Linear**, Connected Only on, size 0.29 to 0.62 m `[2AM 20:44, 25:03]` |
| Pelvic tilt fix | Rotate about **-3°** about X, Linear, size 0.29 to 0.35 m `[2AM 25:03]` |

Quick Favorites (`Q`) holds Relax, Bridge Edge Loops, Mark Seam, Extrude Faces Along Normals, Clear Sharp and Mark
Sharp `[2AM 21:56]`.

## Method

Each step gives the video's manual operation, then the `bmesh` / `bpy` equivalent. The helpers below do stages 1
to 3 and 5 as code. Stage 4's topology edits are judgement calls: do them by hand with the operations in the table
under stage 4, and read `topology_report` after every pass.

### Stage 1: low-poly pelvis `[2AM 01:50-06:00]`

The artist calls this the most technical part; the rest of the body is less procedurally specific `[2AM 05:24]`.

1. **Cube and mirror `[2AM 01:59-02:12]`.** Add a cube and scale it on X to about double its width in Edit Mode.
   Add Auto Mirror (cut on X, Use Clip).
2. **Loop cuts and deletes `[2AM 02:18-02:43]`.** One loop cut from the top in each direction, two across the middle.
   Delete the two top vertices (this opens the waist) and one bottom vertex.
3. **Hip contour `[2AM 02:43-03:03]`.** Select the side edges, scale them down on Y and move them in on X. Move one
   front edge in so front and back differ.
4. **Crotch `[2AM 03:08-05:00]`.**
   - Slide the bottom-centre vertex a third of the way, and loop cut the other side so the bottom edge has two middle
     vertices; lower them.
   - Rip two points with `V`, slide them into an open triangle, then bridge it with `F` + split edge + `F` twice. This
     gives **one quad and one triangle**.
   - Connect the front crotch point to the back one (`F`), cut that edge twice, and fill three faces with `F`. This is
     a **3-quad gusset along the centre line**, so the two legs never meet at a single edge.
5. **Leg opening `[2AM 05:09-05:18]`.** Make the 8-edge leg opening round with LoopTools Circle, then extrude it
   down for the top of the thigh. Equivalents: `circle_loop`, then `extrude_rings`.

### Stage 2: curves under a live Subdivision `[2AM 06:00-07:45]`

"Literally all we're doing is using the grab brush 99% of the time" `[2AM 06:08]`.

1. Bring the waist in.
2. Bend the loops that run through the middle of the leg into a **rainbow curve**, for deformation once rigged.
3. Keep the **diagonal loop around the hip**; it deforms when the leg moves sideways `[2AM 06:39]`.
4. Add `Subdivision` (1 / 2), unapplied. Push the butt out and bring the hips in.
5. Keep the faces evenly spaced. Straighten the back edges by scaling them flat on one axis (`S Y 0` style)
   `[2AM 07:14]`.

Agent equivalent: `sculpt_begin(object, symmetry="X")`, then `sculpt_strokes(brush="grab", strength=0.4, ...)` with
a radius of a quarter to a third of the pelvis width. Keep strokes off the seam. Then look from front and side with
`viewport_capture`.

### Stage 3: torso, neck, shoulders, breasts `[2AM 07:45-13:25]`

1. **Torso `[2AM 07:45-08:00]`.** Extrude the top loop up and add four loop cuts. Each half ring has **7
   vertices** (12 around).
2. **Shoulders and neck `[2AM 08:03-08:52]`.**
   - Extrude the top loop again, scale it down, and move it up and in.
   - Join two points with an edge, split it, and fill **two quads**. The open loop left is the **5-vertex neck half
     ring**.
   - Extrude the neck and crease the transition: Edge Crease 0.48, with no extra loop.
3. **Shoulder socket `[2AM 08:56-09:27]`.** **Delete one vertex** on the side under the shoulder. That opens an
   **8-vertex loop**. Squash it flat on X (Scale X 0.43, then `S X 0` after the extrude), extrude it outwards, and
   make it round with Circle.
4. **Belly and shading `[2AM 09:29-09:40]`.** Pinch the belly in. In Object Mode, apply Shade Smooth.
5. **Shoulder cap `[2AM 09:43-10:32]`.** Join two points of the socket ring across the top with an edge, split it,
   and fill **two faces on top**. The opening left (6 vertices) is tilted to about **45°**, the A-pose arm
   direction, so the top of the shoulder deforms naturally. Then extrude, flatten, angle, and Circle again.
6. **Posture from the side `[2AM 10:32-11:06]`.**
   - Curve the back in.
   - Move the neck and shoulders back.
   - Push the upper chest and collarbone area in.
   - Check sizes against the reference often. Proportions can be fixed at any stage.
7. **Breasts `[2AM 11:06-12:29]`.**
   - Delete the chest vertex under the shoulder. Its 8-loop touches the centre line, so turn **Mirror Clipping
     off** for this step.
   - Extrude, scale the end down, move it out, and squash it on Y.
   - Close the cap **radially**: an edge across, split, then fill. That is four quads around a centre vertex.
   - Add a loop cut, slide its middle inwards so the tip stands out, scale it, and add one more loop.
   - Sculpt it rounder with Grab, into a slight **teardrop**. Turn clipping back on.
8. **Quick big changes `[2AM 12:31-13:06]`.**
   - The torso was too long: scale it on Z (0.938) and move points up. With so few vertices, select-and-scale is
     the fastest tool here.
   - Add a loop on the thigh to close the thigh gap.
   - Check the hip angle before applying.
9. **Apply `[2AM 13:13-13:24]`.**
   - Apply the modifiers **top to bottom**: Mirror, then Subdivision.
   - Cut the mesh in half and add the mirror again. Auto Mirror does this; the video shows the counts but not the
     cut itself.

`body_cage` builds stages 1 to 3 in one call; `apply_stack_and_remirror` is step 9.

### Stage 4: topology edits at the new density `[2AM 13:25-19:42]`

Now the subdivided half mesh is edited to match the HoYo flow. In order:

1. **Hip pole `[2AM 13:33]`.** The front hip has a 5-quad pole. Cut through it so the diagonal hip flow continues.
2. **Butt and breasts `[2AM 13:37-14:06]`.** Add supporting loops under the butt. Raise density on the butt and the
   breasts, and **merge it down with triangles** as it rises into the torso.
3. **Knife cuts `[2AM 14:06-14:18]`.** Knife between points (`K`), make two cuts one edge lower, then `Delete >
   Dissolve Vertices`. The flow now matches the Genshin model.
4. **Back of the crotch `[2AM 14:28-15:31]`.**
   - Cut from the bottom of the crotch up to where the butt ends, and **end the cut in a triangle**. This differs
     from the Genshin model.
   - Move the centre back edge in. This separates the cheeks and supports the legs spreading apart.
   - Move an awkward pole one face sideways and cut a new edge to add density.
   - Knife a horizontal crease under the cheek and end it on the side of the hip.
   - Triangles go only where little bends: "there's not a lot of deformation going on in these termination points"
     `[2AM 15:29]`.
5. **Pre-shape the crease `[2AM 15:33]`.** Pull the new crease edge in by hand in Edit Mode, ready for sculpting.
6. **Relax in isolation `[2AM 15:52-16:49]`.**
   - Select the cheek faces except the centre crease and hide the rest (`Shift+H`).
   - LoopTools Relax the loops one by one, **horizontally and vertically**.
   - Add loop cuts where needed and spread them with Edge Slide. Relax again, then `Alt+H`.
7. **No n-gons `[2AM 16:49-17:04]`.** Every new edge ends in a triangle or merges into the side of the hip.
8. **Neck to back `[2AM 17:04-17:28]`.** Cut a loop that joins front and back, and merge pairs at the neck with
   `M > At Center`.
9. **Under the breast `[2AM 17:31-17:57]`.**
   - Keep the area under the breast all quads, and end it toward the belly with one triangle.
   - The poles above and below the breast are where the 8-loop touched the centre line. `topology_report` lists them
     as 6-poles on the seam.
10. **Breast edges `[2AM 17:45-18:23]`.**
    - **Mark Sharp** on the loop round the sides and bottom of the breast; it gives the base shading a separation
      later.
    - Pull that loop into the torso, and cut an edge so the pec flows into the outer armpit.
    - Add **one armpit loop** (one or two more for raising the arm above the shoulder).
11. **Relax the breast `[2AM 18:23-18:54]`.** Isolate it and add a couple of loops. Relax the outer edge first, then
    the radial loops, then vertical and horizontal, until it is smooth.
12. **Clean-up `[2AM 19:01-19:42]`.**
    - End the new back, bottom and side edges in the torso.
    - Cut the shoulder-socket poles the way the belly is routed on the reference.
    - Replace a two-triangle detour with one straight edge and dissolve both diagonals.
    - Move the terminations one face over and straighten the abdomen loops.

| Video operation | `bmesh` equivalent |
|---|---|
| Knife between two vertices of one face (`K`) | `bmesh.ops.connect_verts(bm, verts=[a, b])` |
| Delete > Dissolve Vertices | `bmesh.ops.dissolve_verts(bm, verts=[...])` |
| Dissolve Edges (the two diagonals) | `bmesh.ops.dissolve_edges(bm, edges=[...], use_verts=True)` |
| `M > At Center` | `bmesh.ops.pointmerge(bm, verts=[a, b], merge_co=(a.co + b.co) / 2)` |
| Loop cut + Edge Slide | `bmesh.ops.subdivide_edgering(bm, edges=ring_edges, cuts=1)`, then move the new loop |
| Mark Sharp | `edge.smooth = False` |
| Hide others + LoopTools Relax across and along | `relax_region(bm, verts)` (border pinned, snapped to the surface) |
| LoopTools Circle | `circle_loop(verts)` |

### Stage 5: arms and legs `[2AM 19:42-22:35]`

The limbs come after the torso so they are not in the way while it is edited `[2AM 19:42]`.

1. **Extrude `[2AM 19:50-19:56]`.** Extrude the 12-vertex arm ring and the 16-vertex leg ring, and scale the ends
   down (0.461 on the arm).
2. **Contours from a reference `[2AM 20:05-20:32]`.** The artist drew arrows on front and side references marking
   where each curve pushes in or out. Do not model legs without a reference.
   - **Front view:** the outer thigh steps in above the knee, the inner thigh curves, and the lower calf curves in.
     The hip crest runs diagonally, and three contour lines cross the thigh.
   - **Side view:** the glute pushes back, the gluteal fold steps in, the thigh back narrows above the knee, the calf
     swells back, and the shin is straight at the front.
3. **One loop per contour `[2AM 20:36-21:04]`.** Add one loop cut per contour, push it in or out, and move on.
   - Knees first. The **calf angles back slightly**, because the character usually wears heels.
   - Indent the knee from the outside.
   - The thigh bulges near the top and pushes in toward the knee. From the side it bulges slightly at the front.
4. **Tools for the shaping `[2AM 21:04-21:49]`.**
   - Use **proportional editing** (Linear, Connected) as well as the Grab brush. Grab from the side view keeps
     pushing the outer side and forgets the inner side.
   - The **Pose brush** bends the upper and lower leg.
   - Look from **top and bottom** too, to counter side-view bias.
5. **Relax each section `[2AM 21:49-22:02]`.** Isolate the knee (and each other section once it gets messy) and
   relax it horizontally and vertically.
6. **Arm `[2AM 22:02-22:15]`.** It is simpler than the leg. The defining contour is the **forearm swelling just below
   the elbow**.

`body_limbs` extrudes the rings along the leg and arm with the contour profiles `LEG` and `ARM`, as fractions of
height. Shape them further against your references with `sculpt_strokes` (`grab`) and `proportional_transform`.

### Stage 6: proportions, hands and feet `[2AM 22:17-23:24]`

1. **Placeholders `[2AM 22:17-22:43]`.** Add placeholder hands and feet: the proportions are hard to judge without
   them and the head.
2. **What was wrong here `[2AM 22:43-23:00]`.** In this video the shoulders were too broad for the style, the arms
   too long, and the lower half too narrow.
3. **Attach `[2AM 23:00-23:13]`.** Join (`Ctrl+J`) and **Bridge Edge Loops**. The ends must have **matching vertex
   counts**: two 12-vertex rings at the wrist. `bridge_matching_loops` refuses unequal rings;
   `placeholder_mitten` makes a stand-in hand.

### Stage 7: final touches `[2AM 23:24-25:50]`

1. **Knee `[2AM 23:24-23:56]`.** Add supporting loops at every fold.
   - At the knee, the Genshin model keeps them **dense at the front and merges them down at the back**
     (`M > At Center`). It also merges one down on the front of the calf.
   - The model's loops all go round, so extra loops can go in anywhere later: the armpit, the hip.
2. **Flatten wavy loops `[2AM 24:27-24:46]`.** Turn proportional off, `Alt`-click the loop, and scale it toward
   flat on its local Z. Do it on the thighs and the lower calf, where very little curve data is lost. Leave the knee
   and calf alone, since they bend naturally. Equivalent: `flatten_loop`.
3. **Posture `[2AM 24:58-25:34]`.** This model had an anterior pelvic tilt.
   - Select the whole upper half up to a full waist loop.
   - With proportional on (Linear), rotate about -3°, and set the falloff size with the scroll wheel.
   - Lean a leg forward or back the same way.
   - For large late changes, proportional editing keeps the topology clean. Equivalent: `proportional_transform`.

## Rules for an agent

- **Order:** build the cage, then Grab under a live Subdivision 1, then apply once. **Never apply twice.** A second
  subdivision quadruples the faces and loses the HoYo density.
- **Loop counts:** keep them round the body. Rings are 12 around the torso, 8 at the neck and 8 at the leg opening
  before the subdivision; 12 at the arm and 16 at the leg after it.
- **Openings:** make a socket by deleting **one vertex** and extruding the 8-loop it leaves. Close a dome radially,
  with four quads round a centre vertex.
- **Triangles:**
  - At most one in the cage, in the crotch fill.
  - After the subdivision, triangles only end loops in low-deformation places (side of the hip, lower belly, the
    back of the knee), each listed in `topology_report`'s `tri_z`.
  - No n-gons, ever.
- **Seam:** keep every centre vertex at x = 0. Turn clipping off only to extrude from a loop that touches the seam,
  and move the new ring off the seam right away.
- **Contours:** add one loop per contour and shape it. Then relax each isolated section horizontally and vertically,
  and flatten the straight sections of the limbs.
- **Large late changes:** proportional editing, Linear and Connected, not Grab from one view.

## Helpers

Pure `bpy` / `bmesh` / `numpy`, no add-ons (LoopTools and Auto Mirror are extensions in Blender 4.2 and later; do
not depend on them). Paste block 1 into the same `exec_python` call as block 2 or 3: they use `extrude_rings`,
`circle_loop` and `open_loops`. `scripts/body_cage_check.py` runs all three verbatim in headless Blender.

```python
# verified in 4.5.16 background: body cage (female and male tables), Mirror + Subdivision unapplied [2AM 01:59-13:19]
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def _half_ring(z, w, df, db, n=7, p=0.85):
    """Half of a 2(n-1)-vert torso ring, front seam (x=0, -Y) round the +X side to the back seam (x=0, +Y)."""
    pts = []
    for k in range(n):
        t = math.pi * k / (n - 1)
        s, c = math.sin(t), math.cos(t)
        x = 0.0 if k in (0, n - 1) else w * abs(s) ** p
        y = -df * abs(c) ** p if c > 1e-9 else db * abs(c) ** p
        pts.append((x, y, z))
    return pts


def circle_loop(verts, center=None, normal=None, radius=None):
    """LoopTools Circle (Best Fit, Flatten, Regular) on an ordered closed loop: evenly spaced on one circle,
    first vertex and travel direction kept. Returns the radius used."""
    co = np.array([v.co[:] for v in verts], float)
    c = co.mean(0) if center is None else np.array(center, float)
    n = np.linalg.svd(co - co.mean(0))[2][2] if normal is None else np.array(normal, float)
    n = n / np.linalg.norm(n)
    d = co - c
    d -= np.outer(d @ n, n)
    r = float(np.linalg.norm(d, axis=1).mean()) if radius is None else float(radius)
    u = d[0] / np.linalg.norm(d[0])
    w = np.cross(n, u)
    ang = np.arctan2(d @ w, d @ u)
    turn = np.angle(np.exp(1j * np.diff(np.append(ang, ang[0])))).sum()
    sign = 1.0 if turn >= 0 else -1.0
    for i, v in enumerate(verts):
        a = sign * 2.0 * math.pi * i / len(verts)
        v.co = Vector(c + r * (math.cos(a) * u + math.sin(a) * w))
    return r


def extrude_rings(bm, loop, origin, axis, rings, up=(0.0, 0.0, 1.0)):
    """Extrude an ordered closed loop into new rings along `axis` (E, then one Ctrl+R per contour, shaped at once).
    rings: [(distance, r_up, r_side, (dx, dy, dz))] in metres. Each ring keeps the loop's angular order."""
    a = Vector(axis).normalized()
    o = Vector(origin)
    upv = Vector(up)
    u = (upv - a * a.dot(upv)).normalized()
    w = a.cross(u)
    angles = [math.atan2((v.co - o).dot(w), (v.co - o).dot(u)) for v in loop]
    prev, out = list(loop), []
    for dist, ru, rs, off in rings:
        c = o + a * dist + Vector(off)
        new = [bm.verts.new(c + u * (ru * math.cos(t)) + w * (rs * math.sin(t))) for t in angles]
        n = len(prev)
        for i in range(n):
            bm.faces.new((prev[i], prev[(i + 1) % n], new[(i + 1) % n], new[i]))
        prev = new
        out.append(new)
    return out


RINGS_FEMALE = [  # (z, half width, front depth, back depth) of each 7-vert half ring, in fractions of H
    (0.515, 0.100, 0.060, 0.075),  # 0 hip (widest; back deeper for the butt)
    (0.565, 0.088, 0.055, 0.062),  # 1 pelvis top
    (0.610, 0.072, 0.048, 0.046),  # 2 waist
    (0.660, 0.078, 0.052, 0.050),  # 3 underbust
    (0.705, 0.088, 0.060, 0.052),  # 4 chest (breast opens here)
    (0.745, 0.092, 0.056, 0.052),  # 5 bust top
    (0.775, 0.098, 0.050, 0.052),  # 6 armpit
    (0.800, 0.100, 0.045, 0.050),  # 7 upper chest (shoulder socket opens here)
]
RINGS_MALE = [  # narrower pelvis, thicker waist, broad chest and shoulders; shape the pecs with Grab, no breast step
    (0.515, 0.090, 0.056, 0.064),
    (0.565, 0.084, 0.054, 0.056),
    (0.610, 0.082, 0.054, 0.050),
    (0.660, 0.090, 0.060, 0.054),
    (0.705, 0.100, 0.066, 0.058),
    (0.745, 0.108, 0.066, 0.060),
    (0.775, 0.114, 0.060, 0.060),
    (0.800, 0.116, 0.052, 0.058),
]


def body_cage(name="Body", H=1.7, rings=RINGS_FEMALE, breasts=True, neck_r=.031):
    """2AM's low-poly half body [2AM 01:59-13:19] for any character: pelvis with a 3-quad crotch gusset and one
    triangle, 7-vert torso half rings (`rings`, 8 rows, fractions of H), 5-vert neck ring from the two-quad shoulder
    fill, shoulder socket opened by deleting one vertex (8-vert loop), 45-degree A-pose shoulder cap with a 6-vert
    arm ring, optional breast (deleted vertex, radial cap), 8-vert thigh ring.
    Mirror (X, Clipping, Merge 0.001 m) + Subdivision (1 / 2), not applied."""
    bm = bmesh.new()
    V = lambda p: bm.verts.new(Vector(p) * H)
    sw, hw = rings[7][1] / 0.100, rings[0][1] / 0.100  # shoulder and hip width against the female table
    rows = [[V(p) for p in _half_ring(*s)] for s in rings]
    rows.append([V(p) for p in [(0, -.034, .835), (.025, -.025, .835), (.080 * sw, -.022, .818), (.110 * sw, 0, .815),
                                (.080 * sw, .028, .818), (.025, .024, .835), (0, .034, .835)]])  # 8 shoulder top

    def strip(a, b):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))

    for a, b in zip(rows, rows[1:]):
        strip(a, b)

    # Neck: edge between two shoulder points, split it, fill two faces -> 5-vert neck half ring [2AM 08:18]
    sh = rows[8]
    m = V((.036, .002, .838))
    bm.faces.new((sh[1], sh[2], sh[3], m))
    bm.faces.new((m, sh[3], sh[4], sh[5]))
    neck0 = [sh[0], sh[1], m, sh[5], sh[6]]
    neck1 = [V((neck_r * math.sin(t), -neck_r * math.cos(t) + .004, .880)) for t in np.linspace(0, math.pi, 5)]
    neck1[0].co.x = neck1[-1].co.x = 0.0
    strip(neck0, neck1)
    crease = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
    for a, b in zip(neck0, neck0[1:]):
        bm.edges.get((a, b))[crease] = 0.48  # Shift+E 0.480 on the neck transition [2AM 08:44]

    # Pelvis bottom: one triangle, 3-quad crotch gusset on the seam, 8-vert leg opening [2AM 03:31-05:09]
    h = rows[0]
    gF, gM1, gM2, gB = (V(p) for p in [(0, -.050, .475), (0, -.018, .455), (0, .018, .455), (0, .055, .478)])
    iF, i1, i2, iB = (V(p) for p in [(.018, -.048, .468), (.018, -.017, .450), (.018, .017, .450), (.025, .056, .470)])
    of, osf, osb, ob = (V((x * hw, y, z)) for x, y, z in [(.060, -.058, .480), (.090, -.030, .490), (.100, .005, .490),
                                                         (.085, .042, .485)])
    for f in [(h[0], h[1], iF, gF), (h[1], of, iF), (h[1], h[2], osf, of), (h[2], h[3], osb, osf),
              (h[3], h[4], ob, osb), (h[4], h[5], iB, ob), (h[5], h[6], gB, iB),
              (gF, gM1, i1, iF), (gM1, gM2, i2, i1), (gM2, gB, iB, i2)]:
        bm.faces.new(f)
    leg = [iF, i1, i2, iB, ob, osb, osf, of]
    hip_c = Vector((.056 * hw, 0, .468)) * H
    circle_loop(leg, center=hip_c, normal=(0.1, 0, 1), radius=.050 * H)  # LoopTools Circle [2AM 05:09]
    for v in (iF, i1, i2, iB):
        v.co.x = max(v.co.x, .008 * H)  # inner thigh stays off the seam
    extrude_rings(bm, leg, hip_c, (0.06, 0, -1), [(.038 * H, .052 * H, .052 * H, (0, 0, 0))], up=(0, -1, 0))

    # Shoulder socket: delete one side vertex -> 8-vert loop, flatten on X, circle, extrude [2AM 08:56-09:27]
    a_, u_ = rows[6], rows[7]
    bmesh.ops.delete(bm, geom=[u_[3]], context="VERTS")
    sock = [a_[2], a_[3], a_[4], u_[4], sh[4], sh[3], sh[2], u_[2]]
    c_sock = Vector((.100 * sw, .003, .795)) * H
    circle_loop(sock, center=c_sock, normal=(1, 0, 0), radius=.024 * H)
    ball = extrude_rings(bm, sock, c_sock, (1, 0, 0), [(.016 * H, .026 * H, .026 * H, (0, 0, -.003 * H))])[0]
    # Shoulder cap: edge, split, two faces on top; the opening left is the 6-vert arm ring, angled 45 deg [2AM 09:49]
    t = max(range(8), key=lambda i: ball[i].co.z)
    o = [ball[(t + k) % 8] for k in range(8)]
    m2 = bm.verts.new(o[0].co + Vector((.018, 0, -.004)) * H)
    bm.faces.new((o[6], o[7], o[0], m2))
    bm.faces.new((m2, o[0], o[1], o[2]))
    arm = [m2, o[2], o[3], o[4], o[5], o[6]]
    d = Vector((math.cos(math.radians(45)), 0, -math.sin(math.radians(45))))
    J = Vector((.100 * sw + .040, .003, .772)) * H
    circle_loop(arm, center=J, normal=d, radius=.028 * H)
    extrude_rings(bm, arm, J, d, [(.030 * H, .028 * H, .027 * H, (0, 0, 0))])

    # Breast: delete one chest vertex (Mirror Clipping off), extrude, one loop cut, radial cap [2AM 11:17-12:11]
    if breasts:
        ub, ch, bt = rows[3], rows[4], rows[5]
        bmesh.ops.delete(bm, geom=[ch[1]], context="VERTS")
        loop = [ub[0], ub[1], ub[2], ch[2], bt[2], bt[1], bt[0], ch[0]]
        cb = sum((v.co for v in loop), Vector()) / 8
        b1 = [bm.verts.new(cb + (v.co - cb) * 0.85 + Vector((.008, -.014, -.003)) * H) for v in loop]
        b2 = [bm.verts.new(cb + (v.co - cb) * 0.55 + Vector((.012, -.028, -.007)) * H) for v in loop]
        tip = bm.verts.new(cb + Vector((.014, -.038, -.010)) * H)
        for p, q in ((loop, b1), (b1, b2)):
            for i in range(8):
                bm.faces.new((p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]))
        for k in (0, 2, 4, 6):
            bm.faces.new((tip, b2[k], b2[k + 1], b2[(k + 2) % 8]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    mir = ob.modifiers.new("Mirror", "MIRROR")
    mir.use_clip, mir.use_mirror_merge, mir.merge_threshold = True, True, 0.001
    sub = ob.modifiers.new("Subdivision", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    return ob
```

All sizes are fractions of `H`, the full character height, measured from the floor at Z = 0. The body faces -Y,
runs from the ankle rings at 0.06 H (feet go below) to the neck top at 0.88 H (the head goes above). Before
applying, shape it with Grab under the live Subdivision (stage 2) and match your references. `RINGS_FEMALE`,
`RINGS_MALE`, the shoulder points and `LEG` / `ARM` below are starting proportions, not measurements of the
video's model. A male body: `body_cage(H=1.8, rings=RINGS_MALE, breasts=False, neck_r=.037)`, then
`body_limbs(ob, H=1.8, limb_scale=1.12)`.

```python
# verified in 4.5.16 background: apply once + re-mirror, 12/16-vert limb rings, matching-ring bridge [2AM 13:19-23:13]
def apply_stack_and_remirror(ob, merge=0.001):
    """Apply the modifiers top to bottom (Mirror, then Subdivision), keep the +X half, add Mirror back
    (Auto Mirror: Cut and Mirror, Use Clip) [2AM 13:19-13:24]."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -1e-5], context="VERTS")
    for v in bm.verts:
        if abs(v.co.x) <= 1e-5:
            v.co.x = 0.0
    bm.to_mesh(me)
    bm.free()
    mir = ob.modifiers.new("Mirror", "MIRROR")
    mir.use_clip, mir.use_mirror_merge, mir.merge_threshold = True, True, merge
    return ob


def open_loops(bm, eps=1e-6):
    """Ordered boundary loops of a half mesh, ignoring the mirror seam (edges with both ends at x = 0).
    Returns [(verts, closed)]: arm and leg ends are closed loops, the neck top is an open chain seam to seam."""
    seam = lambda v: abs(v.co.x) < eps
    edges = {e for e in bm.edges if e.is_boundary and not (seam(e.verts[0]) and seam(e.verts[1]))}
    out = []
    while edges:
        chain = list(edges.pop().verts)
        for at_end in (True, False):
            while chain[0] is not chain[-1]:
                tip = chain[-1] if at_end else chain[0]
                nxt = next((e for e in tip.link_edges if e in edges), None)
                if nxt is None:
                    break
                edges.discard(nxt)
                chain.insert(len(chain) if at_end else 0, nxt.other_vert(tip))
        closed = chain[0] is chain[-1]
        out.append((chain[:-1] if closed else chain, closed))
    return out


LEG = [  # (t along thigh->ankle, r front-back, r side, back offset), fractions of H [2AM 20:06-22:02 contour arrows]
    (0.10, .054, .054, -.002), (0.25, .049, .049, -.003),  # thigh bulges high and slightly forward
    (0.38, .040, .039, .000), (0.43, .035, .035, -.001), (0.48, .033, .034, .002),  # pushes in to the knee
    (0.58, .035, .037, .008), (0.70, .029, .030, .005),  # calf swells and sits back (heels)
    (0.84, .022, .023, .002), (1.00, .019, .020, .000)]  # ankle
ARM = [  # (t along stub->wrist, r up, r front-back, unused), fractions of H
    (0.15, .028, .027, 0), (0.35, .026, .025, 0), (0.52, .022, .022, 0),  # upper arm to elbow
    (0.60, .025, .024, 0), (0.75, .021, .019, 0), (0.90, .016, .014, 0), (1.00, .012, .015, 0)]  # forearm bulge, wrist


def body_limbs(ob, H=1.7, leg=LEG, arm=ARM, limb_scale=1.0, ankle=(.045, .004, .060), arm_len=.27, arm_deg=45.0):
    """After the subdivision is applied: extrude the 16-vert leg ring and the 12-vert arm ring and give every
    contour its own loop (one Ctrl+R per contour, pushed in or out) [2AM 19:50-22:17]. limb_scale thickens every
    ring (about 1.12 for RINGS_MALE); replace LEG / ARM with profiles read off your own references."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    loops = [l for l, closed in open_loops(bm) if closed]
    mid = lambda l: sum((v.co for v in l), Vector()) / len(l)
    leg_loop = min(loops, key=lambda l: mid(l).z)
    arm_loop = max(loops, key=lambda l: mid(l).z)
    k = H * limb_scale
    c = mid(leg_loop)
    axis = Vector(ankle) * H - c
    extrude_rings(bm, leg_loop, c, axis, [(t * axis.length, f * k, s * k, (0, o * H, 0)) for t, f, s, o in leg],
                  up=(0, -1, 0))
    c = mid(arm_loop)
    d = Vector((math.cos(math.radians(arm_deg)), 0, -math.sin(math.radians(arm_deg))))
    extrude_rings(bm, arm_loop, c, d, [(t * arm_len * H, u * k, s * k, (0, 0, 0)) for t, u, s, _ in arm])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def bridge_matching_loops(bm, loop_a, loop_b):
    """Ctrl+J then Bridge Edge Loops [2AM 23:00]: both open ends need the same vertex count (12 at the wrist)."""
    if len(loop_a) != len(loop_b):
        raise ValueError(f"loops differ ({len(loop_a)} vs {len(loop_b)} verts): add or dissolve loops until they match")
    edges = [bm.edges.get((l[i], l[(i + 1) % len(l)])) for l in (loop_a, loop_b) for i in range(len(l))]
    return bmesh.ops.bridge_loops(bm, edges=edges)["faces"]


def placeholder_mitten(bm, wrist, axis, H=1.7, length=.10):
    """A stand-in hand to judge proportions [2AM 22:17]: a separate 12-vert ring past the wrist, extruded to a
    flat mitten and closed with a fan, then bridged to the wrist. Replace it with a real hand later."""
    a = Vector(axis).normalized()
    c = sum((v.co for v in wrist), Vector()) / len(wrist)
    ring = [bm.verts.new(v.co + a * .012 * H) for v in wrist]
    for i in range(len(ring)):
        bm.edges.new((ring[i], ring[(i + 1) % len(ring)]))
    rings = extrude_rings(bm, ring, c + a * .012 * H, a,
                          [(length * H * t, .010 * H * s, .026 * H * s, (0, 0, 0)) for t, s in ((.35, 1.2), (.7, 1.1), (1.0, .6))])
    cap = bm.faces.new(rings[-1])
    bmesh.ops.poke(bm, faces=[cap])
    faces = bridge_matching_loops(bm, wrist, ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return faces
```

```python
# verified in 4.5.16 background: isolated relax, flatten loop, proportional transform, topology report [2AM 15:52-25:50]
def relax_region(bm, verts, iterations=10, factor=0.5, eps=1e-6):
    """Isolate the region (Shift+H) and LoopTools Relax it across and along [2AM 16:07, 18:41, 21:56]: Laplacian
    steps with the region's border pinned, each step snapped back onto the surface as it was before."""
    region = set(verts)
    tree = BVHTree.FromBMesh(bm)
    seam = {v for v in region if abs(v.co.x) < eps}
    pinned = {v for v in region if (v.is_boundary and v not in seam)
              or any(e.other_vert(v) not in region for e in v.link_edges)}
    movable = [v for v in region if v not in pinned]
    for _ in range(iterations):
        new = {}
        for v in movable:
            acc, wsum = Vector(), 0.0
            for e in v.link_edges:
                n = e.other_vert(v)
                w = 2.0 if v in seam and abs(n.co.x) > eps else 1.0  # count the mirrored neighbour too
                acc += n.co * w
                wsum += w
            new[v] = v.co.lerp(acc / wsum, factor)
        for v, co in new.items():
            hit = tree.find_nearest(co)[0]
            v.co = hit if hit is not None else co
            if v in seam:
                v.co.x = 0.0
    return len(movable)


def flatten_loop(verts, factor=1.0):
    """Proportional off, Alt+click the ring, S Z Z (local Z) toward 0 [2AM 24:35]: move a wavy loop onto its own
    best-fit plane. Returns the largest distance from that plane before flattening."""
    co = np.array([v.co[:] for v in verts], float)
    c = co.mean(0)
    n = np.linalg.svd(co - c)[2][2]
    dist = (co - c) @ n
    for v, dv in zip(verts, dist):
        v.co -= Vector(n * dv * factor)
    return float(np.abs(dist).max())


def proportional_transform(bm, selected, matrix, pivot, size, falloff="LINEAR", connected=True):
    """Proportional editing (O): selected verts get the whole transform, others within `size` a falloff share of
    it. connected=True measures along edges (Connected Only), so a hand near the thigh is not dragged along.
    Pelvic tilt [2AM 25:03]: upper half up to a full waist loop, Rotate -3 deg about X, Linear, size 0.29-0.35 m."""
    sel = set(selected)
    dist = {v: 0.0 for v in sel}
    if connected:
        import heapq
        heap = [(0.0, i, v) for i, v in enumerate(sel)]
        heapq.heapify(heap)
        k = len(heap)
        while heap:
            d, _, v = heapq.heappop(heap)
            if d > dist.get(v, math.inf):
                continue
            for e in v.link_edges:
                n = e.other_vert(v)
                nd = d + e.calc_length()
                if nd < size and nd < dist.get(n, math.inf):
                    dist[n] = nd
                    k += 1
                    heapq.heappush(heap, (nd, k, n))
    else:
        kd = KDTree(len(sel))
        for i, v in enumerate(sel):
            kd.insert(v.co, i)
        kd.balance()
        for v in bm.verts:
            if v not in sel:
                d = kd.find(v.co)[2]
                if d < size:
                    dist[v] = d
    shape = {"LINEAR": lambda t: t, "SMOOTH": lambda t: t * t * (3 - 2 * t), "SPHERE": lambda t: math.sqrt(t * (2 - t))}[falloff]
    p, full, eye = Vector(pivot), Matrix(matrix), Matrix.Identity(4)
    for v, d in dist.items():
        w = 1.0 if v in sel else shape(1.0 - d / size)
        v.co = eye.lerp(full, w) @ (v.co - p) + p  # a share w of the move, the rotation angle or the scale
    return len(dist) - len(sel)


def topology_report(ob):
    """Numbers to read after every topology pass, on the mirrored (evaluated) mesh: n-gons must be 0, triangles
    only where little bends (the z of each is listed), poles counted by valence, holes and non-manifold edges."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    inner = [v for v in bm.verts if not v.is_boundary]
    val = [len(v.link_edges) for v in inner]
    tri_z = sorted(round(f.calc_center_median().z, 3) for f in bm.faces if len(f.verts) == 3)
    rep = {"verts": len(bm.verts), "faces": len(bm.faces), "tris": len(tri_z), "tri_z": tri_z,
           "ngons": sum(len(f.verts) > 4 for f in bm.faces), "poles_3": val.count(3), "poles_5": val.count(5),
           "poles_6plus": [tuple(round(c, 3) for c in v.co) for v, n in zip(inner, val) if n >= 6],
           "boundary_edges": sum(e.is_boundary for e in bm.edges),
           "non_manifold": sum(not e.is_manifold and not e.is_boundary for e in bm.edges)}
    bm.free()
    ob.evaluated_get(dg).to_mesh_clear()
    return rep
```

### Running it through `blender-live`

Save a numbered `.blend` after each step.

1. **Cage.** `exec_python` with block 1, then `ob = body_cage(H=1.7)` (or the male call above, or your own ring
   table). Check that `topology_report(ob)`
   (block 3 pasted in the same call) shows `ngons 0`, `non_manifold 0` and `tris 0`. The cage's one triangle
   becomes quads under the Subdivision.
2. **Shape.** Shape the cage against the references (stage 2), with `sculpt_strokes` `grab` at strength 0.4 and
   small radii near the seam. Look with `turnaround_sheet` and measure with `outline_match` when reference pictures
   exist.
3. **Apply.** `apply_stack_and_remirror(ob)`. The evaluated vertex count must not change across the apply.
4. **Topology edits (stage 4).** Edit by hand with the `bmesh` table above, one region at a time. Read
   `topology_report` after each pass: `ngons` 0, `non_manifold` 0, every `tri_z` in a low-deformation place, and
   the seam 6-poles above and below the breast rerouted.
5. **Limbs.** `body_limbs(ob)`, then shape each contour: `sculpt_strokes`, `proportional_transform` with
   `connected=True`, and `relax_region` per section.
6. **Hands and feet.** `bridge_matching_loops` (or `placeholder_mitten`) for hands and feet with matching ring
   counts. Knee support loops dense in front, merged at the back.
7. **Final.** `flatten_loop` on the thigh and lower-calf loops. Posture with `proportional_transform`.

## Exit check

- `topology_report` on the evaluated mesh:
  - `ngons == 0` and `non_manifold == 0`.
  - Boundaries only where the head, hands and feet attach.
  - Every triangle's `tri_z` in a low-deformation place: side of the hip, lower belly, back of the knee. Not on the
    elbow, knee front, shoulder top or groin crease.
- Every seam vertex has x = 0. The 12 arm and 16 leg rings run all the way round.
- A test bend still deforms cleanly at hip, knee, shoulder and elbow (stage 10's test poses).
- With reference pictures: the clay gate in `clay-first.md` passes on the subdivided body before any UVs.

## What the video does not show, and our inferences

- **The video's exact cage is not reproduced.** `body_cage` follows the same steps, ring sizes and opening
  counts (7-vertex torso half rings, 5-vertex neck, 8-vertex sockets and leg, 6-vertex arm, 12 and 16 after
  apply). Its vertex positions are ours, so its counts differ from the video's (table above).
- **The cut after the apply** `[2AM 13:22]` is not visible. The counts (1,031 evaluated, 539 half, 47 seam verts)
  fit a bisect-and-delete of the -X half, which `apply_stack_and_remirror` does.
- **The "de-triangulate" step** `[2AM 13:45]`, whose artefacts the artist says to ignore, is not shown. Tris to
  Quads is a guess.
- **The Pose brush** is named but never set up on screen.
- **Final scale values** for flattening loops are not readable; "toward flat" is inferred from the narration.
- **Placeholder hands and feet** in the video are the artist's old meshes. `placeholder_mitten` is a stand-in only;
  use the hand and foot stages of `04-sculpt-body.md` or the low-poly route for real ones.
- **Sources:** the HoYoverse model was the artist's reference; the artist says downloading official models to
  study is "free and legal" `[2AM 00:00]`. That is their claim, not checked here. Study the topology; never ship
  someone else's mesh.
