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
| Loop cut + Edge Slide | `bmesh.utils.edge_split(e, v, 0.5)` around the ring + `bmesh.ops.connect_verts` (`bmesh.ops.bisect_edges` invalidates held `BMVert` references across splits in 4.5); see `apply_body_topology_edits` |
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
- **Existing body:** when the character already has a body, sculpt or blockout, measure the ring table, the arm
  angle and the limb profiles off it (see "Fitting the cage to an existing character"), and report every
  interpolated height. The default tables are for a new character only.

## Helpers

Pure `bpy` / `bmesh` / `numpy`, no add-ons (LoopTools and Auto Mirror are extensions in Blender 4.2 and later; do
not depend on them). Paste block 1 into the same `exec_python` call as block 2 or 3: they use `extrude_rings`,
`circle_loop`, `world_mesh`, `section`, `own_contour` and `open_loops`. `scripts/body_cage_check.py` runs all three
verbatim in headless Blender. The measuring helpers were also run live on a real character (end of this file).

```python
# verified in 4.5.16 background and live: body cage (female, male or measured tables) + measuring helpers [2AM 01:59-13:19]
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


RING_SPAN = (0.0, 0.175, 0.333, 0.508, 0.667, 0.807, 0.912, 1.0)  # where the 8 rows sit between hip and top ring


def ring_heights(hip_z, top_z):
    """The 8 ring heights (fractions of H) for a body whose hip ring is at hip_z and top (upper chest) ring at
    top_z: hip_z ~ crotch + 0.06, top_z ~ shoulder top - 0.02. Spaced like the female table."""
    return [hip_z + (top_z - hip_z) * f for f in RING_SPAN]


def world_mesh(objects):
    """Evaluated vertices (world space, modifiers included) and edges of the objects, as numpy arrays (V, E)."""
    dg = bpy.context.evaluated_depsgraph_get()
    vs, es, n = [], [], 0
    for o in objects:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        ed = np.empty(len(me.edges) * 2, np.int64)
        me.edges.foreach_get("vertices", ed)
        mw = np.array(o.matrix_world)
        vs.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
        es.append(ed.reshape(-1, 2) + n)
        n += len(me.vertices)
        e.to_mesh_clear()
    return np.vstack(vs), np.vstack(es)


def world_points(objects):
    """Every evaluated vertex of the objects in world space, as an (n, 3) array."""
    return world_mesh(objects)[0]


def section(V, E, point, normal):
    """Exact cross-section: where every edge crosses the plane, plus vertices lying on it. Slicing vertices in a
    thin band misses rows on a retopologized mesh (its loops are centimetres apart); edges always cross."""
    s = (V - np.asarray(point, float)) @ np.asarray(normal, float)
    on = np.abs(s) < 1e-6
    s[on] = 0.0  # BMVert.co is float32 (~1.2e-7): clamp on-plane verts so adjacent edges never double-cross
    a, b = s[E[:, 0]], s[E[:, 1]]
    k = (a * b) < 0
    t = a[k] / (a[k] - b[k])
    return np.vstack([V[E[k, 0]] + (V[E[k, 1]] - V[E[k, 0]]) * t[:, None], V[on]])


def own_contour(pts, start, link):
    """The points of a cross-section connected to pts[start] through neighbours closer than `link` (metres), or
    1.5 x the section's typical point spacing on a low-poly mesh: one part's outline, not the arm or leg beside it."""
    dd = np.linalg.norm(pts[:, None] - pts[None], axis=2)
    dd[dd < 1e-4] = np.inf  # ignore coincident seam/on-plane duplicates so the median is real chord spacing
    step = dd.min(1)
    finite = step[np.isfinite(step)]
    reach = max(link, 1.5 * float(np.median(finite)) if len(finite) else 0.0)
    dd = np.linalg.norm(pts[:, None] - pts[None], axis=2)
    np.fill_diagonal(dd, np.inf)
    keep = np.zeros(len(pts), bool)
    keep[start] = True
    front = keep.copy()
    while front.any():
        near = dd[:, front].min(1) < reach
        front = near & ~keep
        keep |= near
    return pts[keep]


def ring_table_from_mesh(objects, H, zs, gap=0.012):
    """Measure a ring table off an existing body: a blockout, an old sculpt, a scan, a base mesh. At each height,
    the half width (largest |x|) and the front and back depth (from y = 0) of the torso's cross-section. Leave hair
    and cloth out of `objects`. Arms hanging beside the torso in the same mesh are left out when a gap wider than
    `gap` (fraction of H) separates them. Bodies under clothes are often culled: a height whose section is missing
    or does not cross the centre line in front and behind is filled in from the measured rings above and below.
    Returns (rows, filled_zs)."""
    V, E = world_mesh(objects)
    got = {}
    for z in zs:
        s = section(V, E, (0, 0, z * H), (0, 0, 1))
        if len(s) >= 8:
            s = own_contour(s, int(np.argmin(np.abs(s[:, 0]))), gap * H)
            near = s[np.abs(s[:, 0]) < 0.02 * H]  # the centre line must be crossed in front and behind
            if len(near) >= 2 and np.ptp(near[:, 1]) > 0.03 * H:
                got[z] = (float(np.abs(s[:, 0]).max()) / H, float(-s[:, 1].min()) / H, float(s[:, 1].max()) / H)
    if len(got) < 2:
        raise ValueError("fewer than two closed torso sections: list the parts that cover the torso")
    known = sorted(got)
    rows = [(z, *[float(np.interp(z, known, [got[k][i] for k in known])) for i in range(3)]) for z in zs]
    return rows, [z for z in zs if z not in got]


def body_cage(name="Body", H=1.7, rings=RINGS_FEMALE, breasts=True, neck_r=.031, neck_top=None, arm_deg=45.0,
              arm_root=None, arm_r=.028, thigh_r=.052, crotch_y=None, neck_y=None):
    """2AM's low-poly half body [2AM 01:59-13:19] for any character: pelvis with a 3-quad crotch gusset and one
    triangle, 7-vert torso half rings (`rings`, 8 rows, fractions of H), 5-vert neck ring from the two-quad shoulder
    fill, shoulder socket opened by deleting one vertex (8-vert loop), A-pose shoulder cap (`arm_deg` below
    horizontal) with a 6-vert arm ring, optional breast (deleted vertex, radial cap), 8-vert thigh ring.
    The crotch hangs below the first ring and the shoulders and neck sit on the last one, so the ring heights place
    them; neck_top, arm_root (x, z of the arm ring centre), arm_r (upper arm) and thigh_r (top of the thigh) are
    fractions of H: measure them on a slim or heavy character, the defaults are an average adult. crotch_y and
    neck_y (fractions of H) move the crotch and the shoulders / neck front or back to the character's own centre
    line; measure them from a real section, never guess them from filled-in rings. Mirror (X, Clipping, Merge
    0.001 m) + Subdivision (1 / 2), not applied."""
    bm = bmesh.new()
    dl, du = rings[0][0] - 0.515, rings[7][0] - 0.800  # shift of the pelvis bottom and of the shoulders / neck
    yl = 0.0 if crotch_y is None else crotch_y - 0.0025  # the default crotch gusset is centred at y = 0.0025 H
    yh = 0.0 if neck_y is None else neck_y - 0.0040  # the default neck is centred at y = 0.004 H
    V = lambda p: bm.verts.new(Vector(p) * H)
    Vlo = lambda p: V((p[0], p[1] + yl, p[2] + dl))
    Vhi = lambda p: V((p[0], p[1] + yh, p[2] + du))
    sw, hw = rings[7][1] / 0.100, rings[0][1] / 0.100  # shoulder and hip width against the female table
    rows = [[V(p) for p in _half_ring(*s)] for s in rings]
    rows.append([Vhi(p) for p in [(0, -.034, .835), (.025, -.025, .835), (.080 * sw, -.022, .818), (.110 * sw, 0, .815),
                                  (.080 * sw, .028, .818), (.025, .024, .835), (0, .034, .835)]])  # 8 shoulder top

    def strip(a, b):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))

    for a, b in zip(rows, rows[1:]):
        strip(a, b)

    # Neck: edge between two shoulder points, split it, fill two faces -> 5-vert neck half ring [2AM 08:18]
    sh = rows[8]
    m = Vhi((.036, .002, .838))
    bm.faces.new((sh[1], sh[2], sh[3], m))
    bm.faces.new((m, sh[3], sh[4], sh[5]))
    neck0 = [sh[0], sh[1], m, sh[5], sh[6]]
    nz = .880 + du if neck_top is None else neck_top
    neck1 = [V((neck_r * math.sin(t), -neck_r * math.cos(t) + .004 + yh, nz)) for t in np.linspace(0, math.pi, 5)]
    neck1[0].co.x = neck1[-1].co.x = 0.0
    strip(neck0, neck1)
    crease = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
    for a, b in zip(neck0, neck0[1:]):
        bm.edges.get((a, b))[crease] = 0.48  # Shift+E 0.480 on the neck transition [2AM 08:44]

    # Pelvis bottom: one triangle, 3-quad crotch gusset on the seam, 8-vert leg opening [2AM 03:31-05:09]
    h = rows[0]
    gF, gM1, gM2, gB = (Vlo(p) for p in [(0, -.050, .475), (0, -.018, .455), (0, .018, .455), (0, .055, .478)])
    iF, i1, i2, iB = (Vlo(p) for p in [(.018, -.048, .468), (.018, -.017, .450), (.018, .017, .450), (.025, .056, .470)])
    of, osf, osb, ob = (Vlo((x * hw, y, z)) for x, y, z in [(.060, -.058, .480), (.090, -.030, .490), (.100, .005, .490),
                                                           (.085, .042, .485)])
    for f in [(h[0], h[1], iF, gF), (h[1], of, iF), (h[1], h[2], osf, of), (h[2], h[3], osb, osf),
              (h[3], h[4], ob, osb), (h[4], h[5], iB, ob), (h[5], h[6], gB, iB),
              (gF, gM1, i1, iF), (gM1, gM2, i2, i1), (gM2, gB, iB, i2)]:
        bm.faces.new(f)
    leg = [iF, i1, i2, iB, ob, osb, osf, of]
    hip_c = Vector((.056 * hw, yl, .468 + dl)) * H
    circle_loop(leg, center=hip_c, normal=(0.1, 0, 1), radius=thigh_r * .96 * H)  # LoopTools Circle [2AM 05:09]
    for v in (iF, i1, i2, iB):
        v.co.x = max(v.co.x, .008 * H)  # inner thigh stays off the seam
    extrude_rings(bm, leg, hip_c, (0.06, 0, -1), [(.038 * H, thigh_r * H, thigh_r * H, (0, 0, 0))], up=(0, -1, 0))

    # Shoulder socket: delete one side vertex -> 8-vert loop, flatten on X, circle, extrude [2AM 08:56-09:27]
    a_, u_ = rows[6], rows[7]
    bmesh.ops.delete(bm, geom=[u_[3]], context="VERTS")
    sock = [a_[2], a_[3], a_[4], u_[4], sh[4], sh[3], sh[2], u_[2]]
    c_sock = Vector((.100 * sw, .003 + yh, .795 + du)) * H
    circle_loop(sock, center=c_sock, normal=(1, 0, 0), radius=arm_r * .86 * H)
    ball = extrude_rings(bm, sock, c_sock, (1, 0, 0), [(.016 * H, arm_r * .93 * H, arm_r * .93 * H, (0, 0, -.003 * H))])[0]
    # Shoulder cap: edge, split, two faces on top; the opening left is the 6-vert arm ring, angled for the A-pose
    # [2AM 09:49] (45 deg in the video; measure the character's own arm angle)
    t = max(range(8), key=lambda i: ball[i].co.z)
    o = [ball[(t + k) % 8] for k in range(8)]
    m2 = bm.verts.new(o[0].co + Vector((.018, 0, -.004)) * H)
    bm.faces.new((o[6], o[7], o[0], m2))
    bm.faces.new((m2, o[0], o[1], o[2]))
    arm = [m2, o[2], o[3], o[4], o[5], o[6]]
    d = Vector((math.cos(math.radians(arm_deg)), 0, -math.sin(math.radians(arm_deg))))
    J = Vector((.100 * sw + .040, .003 + yh, .772 + du) if arm_root is None else (arm_root[0], .003 + yh, arm_root[1])) * H
    circle_loop(arm, center=J, normal=d, radius=arm_r * H)
    extrude_rings(bm, arm, J, d, [(.030 * H, arm_r * H, arm_r * .96 * H, (0, 0, 0))])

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
    ob["arm_deg"] = float(arm_deg)  # body_limbs extrudes the arm on in the same direction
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
ARM = [  # (t along stub->wrist, r up, r front-back, front-back offset), fractions of H
    (0.15, .028, .027, 0), (0.35, .026, .025, 0), (0.52, .022, .022, 0),  # upper arm to elbow
    (0.60, .025, .024, 0), (0.75, .021, .019, 0), (0.90, .016, .014, 0), (1.00, .012, .015, 0)]  # forearm bulge, wrist


def limb_profile_from_mesh(objects, start, end, ts, H, up=(0, -1, 0), max_r=0.07, link=0.008):
    """Measure a LEG / ARM profile off an existing limb (blockout, sculpt, scan): cross-section the +X limb at each
    t along start -> end (world points) and read the two radii and the offset (dx, dy, dz) of the cut's centre from
    the straight line, which is where the elbow or knee bends.
    up=(0, -1, 0) for a leg (radii front-back, side), (0, 0, 1) for an arm (radii up, front-back). Section points
    further than max_r (fraction of H) from the axis are ignored, so the torso beside an arm or the other leg
    stays out. A section that is missing or does not go round the axis (culled under a sleeve) is filled in from
    its measured neighbours. Returns (rows, filled_ts)."""
    V, E = world_mesh(objects)
    s0, s1 = np.array(start, float), np.array(end, float)
    a = (s1 - s0) / np.linalg.norm(s1 - s0)
    u = np.array(up, float) - a * (a @ np.array(up, float))
    u /= np.linalg.norm(u)
    w = np.cross(a, u)
    got = {}
    for t in ts:
        c = s0 + (s1 - s0) * t
        cut = section(V, E, c, a) - c
        cut = cut[(np.linalg.norm(cut, axis=1) < max_r * H) & (cut[:, 0] + c[0] > 1e-4)]
        if len(cut) < 6:
            continue
        # keep only the contour round the axis, so an arm hanging close to the torso does not pick up its side
        cut = own_contour(cut, int(np.argmin(np.linalg.norm(cut, axis=1))), link * H)
        if len(cut) < 6:
            continue
        cu, cw = cut @ u, cut @ w
        if not (cu.min() < 0 < cu.max() and cw.min() < 0 < cw.max()):
            continue
        centre = u * (cu.max() + cu.min()) / 2 + w * (cw.max() + cw.min()) / 2  # off the straight axis: the bend
        got[t] = (float(cu.max() - cu.min()) / 2 / H, float(cw.max() - cw.min()) / 2 / H, *(centre / H).tolist())
    if not got:
        raise ValueError("no closed limb section: check start/end, list the limb's parts, or raise max_r")
    known = sorted(got)
    rows = [(t, *[float(np.interp(t, known, [got[k][i] for k in known])) for i in range(5)]) for t in ts]
    return rows, [t for t in ts if t not in got]


def body_limbs(ob, H=1.7, leg=LEG, arm=ARM, limb_scale=1.0, ankle=(.045, .004, .060), arm_len=.27, arm_deg=None):
    """After the subdivision is applied: extrude the 16-vert leg ring and the 12-vert arm ring and give every
    contour its own loop (one Ctrl+R per contour, pushed in or out) [2AM 19:50-22:17]. limb_scale thickens every
    ring (about 1.12 for RINGS_MALE). Replace LEG / ARM with profiles measured from your character
    (limb_profile_from_mesh) or read off its pictures. A row is (t, r1, r2, dy) or, measured, (t, r1, r2, dx, dy,
    dz): the ring centre's offset from the straight shoulder-wrist or hip-ankle line, so the elbow and knee bend
    where the character's do. The arm keeps the cage's own angle unless arm_deg is given."""
    arm_deg = ob.get("arm_deg", 45.0) if arm_deg is None else arm_deg
    off = lambda r: Vector(r[3:6]) * H if len(r) == 6 else Vector((0, r[3] * H, 0))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    loops = [l for l, closed in open_loops(bm) if closed]
    mid = lambda l: sum((v.co for v in l), Vector()) / len(l)
    leg_loop = min(loops, key=lambda l: mid(l).z)
    arm_loop = max(loops, key=lambda l: mid(l).z)
    k = H * limb_scale
    c = mid(leg_loop)
    axis = Vector(ankle) * H - c
    extrude_rings(bm, leg_loop, c, axis, [(r[0] * axis.length, r[1] * k, r[2] * k, off(r)) for r in leg], up=(0, -1, 0))
    c = mid(arm_loop)
    d = Vector((math.cos(math.radians(arm_deg)), 0, -math.sin(math.radians(arm_deg))))
    extrude_rings(bm, arm_loop, c, d, [(r[0] * arm_len * H, r[1] * k, r[2] * k, off(r)) for r in arm])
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



def _orient_ccw(loop, c, u, w):
    raw = np.array([math.atan2((v.co - c).dot(w), (v.co - c).dot(u)) for v in loop])
    steps = np.angle(np.exp(1j * np.diff(np.append(raw, raw[0]))))
    if steps.sum() < 0:
        loop = list(reversed(loop))
        raw = np.array([math.atan2((v.co - c).dot(w), (v.co - c).dot(u)) for v in loop])
    return list(loop), raw


def _loop_profile(loop, c, axis, u, w):
    pts = sorted(
        ((math.atan2((v.co - c).dot(w), (v.co - c).dot(u)), math.hypot((v.co - c).dot(u), (v.co - c).dot(w)), (v.co - c).dot(axis))
         for v in loop),
        key=lambda x: x[0],
    )
    ths, rs, das = (np.array([p[i] for p in pts]) for i in range(3))
    return np.concatenate([ths - 2 * math.pi, ths, ths + 2 * math.pi]), np.concatenate([rs, rs, rs]), np.concatenate([das, das, das])


def step_down_and_bridge(bm, dense_loop, cage_loop):
    """Retopologize an even-length dense boundary loop (e.g. 116-vert head neck or 58/60-vert hand wrist; any
    single-boundary all-quad island has even N = 4F - 2E_int) down to match `cage_loop` (16-vert neck, 12-vert
    wrist) using all-quad 3-to-1 diamond reducer collars separated by smoothed 1-to-1 buffer rings (0 triangles,
    0 n-gons, 0 new 6-poles), then sew closed with `bridge_matching_loops`. Re-query boundary loops after each
    call: `bmesh.ops.bridge_loops` invalidates held BMVert references on other loops."""
    n0, m_target = len(dense_loop), len(cage_loop)
    if (n0 - m_target) % 2 != 0 or n0 < m_target:
        raise ValueError(f"step_down_and_bridge needs even N - M >= 0, got {n0} -> {m_target}")
    c0 = sum((v.co for v in dense_loop), Vector()) / n0
    c1 = sum((v.co for v in cage_loop), Vector()) / m_target
    axis = (c1 - c0).normalized()
    up = Vector((0, -1, 0)) if abs(axis.z) > 0.8 else Vector((0, 0, 1))
    u = (up - axis * axis.dot(up)).normalized()
    w = axis.cross(u)
    cage_loop, raw1 = _orient_ccw(cage_loop, c1, u, w)
    dense_loop, raw0 = _orient_ccw(dense_loop, c0, u, w)
    s0 = int(np.argmin(np.abs(np.angle(np.exp(1j * (raw0 - raw1[0]))))))
    dense_loop = dense_loop[s0:] + dense_loop[:s0]
    p1 = _loop_profile(cage_loop, c1, axis, u, w)

    def cage_pt(co):
        d = co - c1
        th = math.atan2(d.dot(w), d.dot(u))
        return c1 + axis * float(np.interp(th, p1[0], p1[2])) + (u * math.cos(th) + w * math.sin(th)) * float(np.interp(th, p1[0], p1[1]))

    def smooth_ring_co(cos, passes=2):
        m = len(cos)
        for _ in range(passes):
            cos = [cos[i] * 0.5 + (cos[(i - 1) % m] + cos[(i + 1) % m]) * 0.25 for i in range(m)]
        return cos

    steps, cur_n = [], n0
    while cur_n > m_target:
        steps.append(("buffer", cur_n))
        nxt_n = m_target if cur_n <= 3 * m_target else ((cur_n + 2) // 3 + 1) // 2 * 2
        steps.append(("reduce", nxt_n))
        cur_n = nxt_n
    cur_ring, n_steps = list(dense_loop), len(steps)
    for idx, (kind, target_n) in enumerate(steps):
        t_prev = 0.0 if idx == 0 else 0.80 * idx / n_steps
        t = 0.80 * (idx + 1) / n_steps
        dt = (t - t_prev) / (1.0 - t_prev)
        nc = len(cur_ring)
        if kind == "buffer":
            cos = smooth_ring_co([v.co.lerp(cage_pt(v.co), dt) for v in cur_ring], passes=8 if idx == 0 else 2)
            nxt_ring = [bm.verts.new(co) for co in cos]
            for i in range(nc):
                bm.faces.new((cur_ring[i], cur_ring[(i + 1) % nc], nxt_ring[(i + 1) % nc], nxt_ring[i]))
        else:
            k = (nc - target_n) // 2
            span = [3 if ((g * k) // target_n) != (((g + 1) * k) // target_n) else 1 for g in range(target_n)]
            starts = [0]
            for sp in span[:-1]:
                starts.append(starts[-1] + sp)
            srcs = [(cur_ring[starts[g]].co + cur_ring[(starts[g] + 1) % nc].co) * 0.5 if span[g] == 3 else cur_ring[starts[g]].co
                    for g in range(target_n)]
            nxt_ring = [bm.verts.new(co) for co in smooth_ring_co([co.lerp(cage_pt(co), dt) for co in srcs], passes=1)]
            for g in range(target_n):
                s, g1 = starts[g], (g + 1) % target_n
                if span[g] == 1:
                    bm.faces.new((cur_ring[s], cur_ring[(s + 1) % nc], nxt_ring[g1], nxt_ring[g]))
                else:
                    s1 = (s + 1) % nc
                    cur_ring[s1].co = cur_ring[s1].co.lerp(cage_pt(cur_ring[s1].co), 0.45 * dt)
                    bm.faces.new((cur_ring[s], cur_ring[s1], cur_ring[(s + 2) % nc], nxt_ring[g]))
                    bm.faces.new((nxt_ring[g], cur_ring[(s + 2) % nc], cur_ring[(s + 3) % nc], nxt_ring[g1]))
        cur_ring = nxt_ring
    bridged = bridge_matching_loops(bm, cur_ring, cage_loop)
    return {"initial": n0, "final": len(cur_ring), "steps": steps, "bridged_faces": len(bridged)}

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
# verified in 4.5.16 background and live: isolated relax, flatten loop, proportional transform, stage 4/7 topology edits, topology report [2AM 13:33-25:50]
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


def walk_tube_rings(bm, loop):
    """Walk closed all-quad rings inward along a limb or neck tube from an ordered closed boundary loop. Stops
    before a cap or socket transition where the ring ceases to be a closed n-cycle."""
    ring = list(loop)
    n = len(ring)
    rings, used = [ring], set()
    while True:
        edges = [bm.edges.get((ring[i], ring[(i + 1) % n])) for i in range(n)]
        if any(e is None for e in edges):
            break
        faces = []
        for e in edges:
            cand = [f for f in e.link_faces if f not in used]
            if len(cand) != 1 or len(cand[0].verts) != 4:
                faces = None
                break
            faces.append(cand[0])
        if faces is None or len(set(faces)) != n:
            break
        used.update(faces)
        nxt = []
        for i, f in enumerate(faces):
            v0, v1 = ring[i], ring[(i + 1) % n]
            nb = [e.other_vert(v0) for e in v0.link_edges if f in e.link_faces and e.other_vert(v0) is not v1]
            if len(nb) != 1:
                nxt = None
                break
            nxt.append(nb[0])
        if nxt is None or len(set(nxt)) != n or any(bm.edges.get((nxt[i], nxt[(i + 1) % n])) is None for i in range(n)):
            break
        rings.append(nxt)
        ring = nxt
    return rings


def _closed_limb_loops(bm, eps=1e-6):
    seam = lambda v: abs(v.co.x) < eps
    has_seam_boundary = sum(1 for e in bm.edges if e.is_boundary and seam(e.verts[0]) and seam(e.verts[1])) > 6
    edges = {e for e in bm.edges if e.is_boundary and not (has_seam_boundary and seam(e.verts[0]) and seam(e.verts[1]))}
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
        if chain[0] is chain[-1] and len(chain) - 1 in (12, 16):
            out.append(chain[:-1])
    return out


def _subdivide_ring_strip(bm, ring_a, ring_b):
    n = len(ring_a)
    edges = [bm.edges.get((ring_a[i], ring_b[i])) for i in range(n)]
    mids = [bmesh.utils.edge_split(e, ring_a[i], 0.5)[1] for i, e in enumerate(edges)]
    for i in range(n):
        bmesh.ops.connect_verts(bm, verts=[mids[i], mids[(i + 1) % n]])
    return mids


def _add_knee_front_loop(bm, ring_bot, ring_top, anchor_to_bot=True, rear_keep=5):
    n = len(ring_bot)
    ym = np.array([(ring_bot[i].co.y + ring_top[i].co.y) * 0.5 for i in range(n)])
    best_s = max(range(n), key=lambda s: sum(ym[(s + k) % n] for k in range(rear_keep)))
    rear = {(best_s + k) % n for k in range(rear_keep)}
    front_idxs = [i for i in range(n) if i not in rear]
    edges = [bm.edges.get((ring_bot[i], ring_top[i])) for i in front_idxs]
    mids = {i: bmesh.utils.edge_split(e, ring_bot[i], 0.5)[1] for i, e in zip(front_idxs, edges)}
    for i in range(n):
        j = (i + 1) % n
        if i in mids and j in mids:
            bmesh.ops.connect_verts(bm, verts=[mids[i], mids[j]])
        elif (i in mids) != (j in mids):
            i_mid = i if i in mids else j
            i_rear = j if i in mids else i
            target = ring_bot[i_rear] if anchor_to_bot else ring_top[i_rear]
            bmesh.ops.connect_verts(bm, verts=[mids[i_mid], target])
    return list(mids.values())


def _cut_hip_poles(bm, H):
    cut_count = 0
    for sx in (+1.0, -1.0):
        cands = []
        for v in bm.verts:
            if v.is_boundary or len(v.link_edges) != 5:
                continue
            if not (0.015 * H < sx * v.co.x < 0.09 * H and v.co.y < -0.02 * H and 0.42 * H < v.co.z < 0.62 * H):
                continue
            tri_quads = [f for f in v.link_faces if len(f.verts) == 4
                         and any(len(u.link_edges) == 3 and not u.is_boundary for u in f.verts)]
            if len(tri_quads) == 1:
                cands.append((v, tri_quads[0]))
        if not cands:
            continue
        v_pole, fq = cands[0]
        fq_nbs = [e.other_vert(v_pole) for e in v_pole.link_edges if fq in e.link_faces]
        v_down_in = min(fq_nbs, key=lambda u: abs(u.co.x))
        f_in_low = next(f for f in v_pole.link_faces if f is not fq and v_down_in in f.verts)
        v_in = next(e.other_vert(v_pole) for e in v_pole.link_edges if f_in_low in e.link_faces and e.other_vert(v_pole) is not v_down_in)
        e_pole_in = bm.edges.get((v_pole, v_in))
        f_belly = next(f for f in e_pole_in.link_faces if f is not f_in_low)
        v_belly = next(u for u in f_belly.verts if u not in (v_pole, v_in) and bm.edges.get((u, v_in)) is not None)
        bmesh.ops.dissolve_edges(bm, edges=[e_pole_in], use_verts=False)
        bmesh.ops.connect_verts(bm, verts=[v_down_in, v_belly])
        cut_count += 1
    return cut_count


def _add_butt_support_loop(bm, H):
    butt5 = [v for v in bm.verts if not v.is_boundary and len(v.link_edges) == 5
             and 0.015 * H < v.co.x < 0.07 * H and v.co.y > -0.005 * H and 0.40 * H < v.co.z < 0.56 * H]
    if not butt5:
        return 0
    z_ref = butt5[0].co.z + 0.012 * H
    seam_edges = [e for e in bm.edges if abs(e.verts[0].co.x) < 1e-4 and abs(e.verts[1].co.x) < 1e-4
                  and (e.verts[0].co.y + e.verts[1].co.y) * 0.5 > 0.005 * H
                  and 0.42 * H < (e.verts[0].co.z + e.verts[1].co.z) * 0.5 < 0.58 * H]
    e_seam = min(seam_edges, key=lambda e: abs((e.verts[0].co.z + e.verts[1].co.z) * 0.5 - z_ref))

    def walk_side(sx):
        edges, used, cur = [e_seam], set(), e_seam
        for _ in range(5):
            cand = [f for f in cur.link_faces if f not in used and len(f.verts) == 4
                    and sx * f.calc_center_median().x > 0]
            if len(cand) != 1:
                break
            f = cand[0]
            used.add(f)
            opp = next(e for e in f.edges if not set(e.verts) & set(cur.verts))
            edges.append((f, opp))
            cur = opp
        return edges

    sides = [s for sx in (+1.0, -1.0) for s in [walk_side(sx)] if len(s) == 6]
    if not sides:
        return 0
    m0 = bmesh.utils.edge_split(e_seam, e_seam.verts[0], 0.5)[1]
    crease_verts = []
    for side in sides:
        prev_m = m0
        for step in range(4):
            _f, opp = side[step + 1]
            m = bmesh.utils.edge_split(opp, opp.verts[0], 0.5)[1]
            bmesh.ops.connect_verts(bm, verts=[prev_m, m])
            if step < 3:
                crease_verts.append(m)
            prev_m = m
        _f_hip, opp_hip = side[5]
        v_outer_top = max(opp_hip.verts, key=lambda u: u.co.z)
        bmesh.ops.connect_verts(bm, verts=[prev_m, v_outer_top])
    for v in crease_verts:
        v.co.y -= 0.0010 * H
    zc = m0.co.z
    for sx in (+1.0, -1.0):
        cheek = [v for v in bm.verts if sx * v.co.x > 0.004 * H and sx * v.co.x < 0.075 * H
                 and v.co.y > 0.008 * H and zc + 0.003 * H < v.co.z < zc + 0.055 * H]
        if len(cheek) >= 6:
            relax_region(bm, cheek, iterations=6, factor=0.4)
    return len(sides)


def apply_body_topology_edits(ob, H=None):
    """Run 2AM's Stage 4 & Stage 7 topology edits on a body cage (half-mesh with Mirror or full applied mesh):
    flatten lower-calf and thigh shaft loops [2AM 24:27], add armpit loop [2AM 18:19, 23:56], add knee loops dense
    in front and merged into back-of-knee triangles [2AM 23:24], cut the front-hip 5-poles so diagonal hip flow
    continues [2AM 13:33, 14:06], and add the under-buttock crease loop terminated in a hip-side triangle + cheek
    relax [2AM 14:28-16:49]. Leaves 0 n-gons and 0 6-poles."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    if H is None:
        H = max(v.co.z for v in bm.verts) / 0.85
    leg_tubes, arm_tubes = [], []
    for lp in _closed_limb_loops(bm):
        mz = sum(v.co.z for v in lp) / len(lp)
        mx = abs(sum(v.co.x for v in lp) / len(lp))
        if len(lp) == 16 and mz < 0.35 * H:
            leg_tubes.append(walk_tube_rings(bm, lp))
        elif len(lp) == 12 and mx > 0.08 * H:
            arm_tubes.append(walk_tube_rings(bm, lp))
    flattened = [round(flatten_loop(rings[i], factor=1.0), 5)
                 for rings in leg_tubes for i in (1, 2, 7, 8, 9) if i < len(rings) - 3]
    armpit_loops = sum(1 for rings in arm_tubes if len(rings) >= 3 and _subdivide_ring_strip(bm, rings[-2], rings[-1]))
    knee_loops = 0
    for rings in leg_tubes:
        if len(rings) >= 8:
            z0, z1 = sum(v.co.z for v in rings[0]) / 16, sum(v.co.z for v in rings[-1]) / 16
            zk = z0 + 0.48 * (z1 - z0)
            k = min(range(2, len(rings) - 2), key=lambda i: abs(sum(v.co.z for v in rings[i]) / 16 - zk))
            _add_knee_front_loop(bm, rings[k - 1], rings[k], anchor_to_bot=True)
            _add_knee_front_loop(bm, rings[k], rings[k + 1], anchor_to_bot=False)
            knee_loops += 2
    hip_cuts = _cut_hip_poles(bm, H)
    butt_sides = _add_butt_support_loop(bm, H)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return {"leg_tubes": len(leg_tubes), "arm_tubes": len(arm_tubes), "flattened_max_dev_m": flattened,
            "armpit_loops": armpit_loops, "knee_loops": knee_loops, "hip_cuts": hip_cuts, "butt_sides": butt_sides}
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

### Fitting the cage to an existing character (measured)

When the character already has a body (a blockout, an old sculpt, a scan, or the body under its clothes),
**measure** every number from it instead of using the default tables. Without measuring, the live test below
would have started from a 45° arm on a character whose arms hang at 75°, and from a 0.052 H thigh on a 0.026 H
leg. All measuring helpers cut exact cross-sections through the mesh's edges.

1. **Landmarks** (world, metres). Measure them off the old body:
   - `crotch`: the lowest centre-line vertex in the pelvis;
   - `shoulder_top`: the highest point just outside the neck;
   - the neck: the narrowest section above the shoulders, giving `neck_r` and `neck_z`, and `neck_y` from that
     section's front-back middle;
   - `crotch_y`: the middle of the centre-line points just above the crotch;
   - `wrist`: the far end of the forearm's principal axis;
   - `ankle`: the lowest leg point;
   - the shoulder joint: x = top ring half width + 0.035 H, z = `shoulder_top` - 0.035 H.
2. **Rings.** Run `zs = ring_heights(crotch / H + 0.06, shoulder_top / H - 0.02)`, then
   `rings, filled = ring_table_from_mesh([old_body], H, zs)`. Report every height in `filled`: it was culled under
   the clothes and is interpolated.
3. **Radii.** Read `arm_r` and `thigh_r` off `limb_profile_from_mesh` along shoulder joint -> wrist (use the
   largest *measured* section when the upper arm is culled) and crotch -> ankle.
4. **Cage.** `body_cage(..., rings=rings, neck_r=, neck_top=, arm_deg=, arm_root=, arm_r=, thigh_r=, crotch_y=,
   neck_y=)`, then `apply_stack_and_remirror`.
5. **Limbs.** Measure `limb_profile_from_mesh` again along the cage's own leg-ring centre -> ankle and arm-ring
   centre -> wrist. Measure the arm along the angle `body_limbs` will extrude in, so the (dx, dy, dz) offsets carry
   the elbow bend. Pass both profiles to `body_limbs`.
6. **Asymmetry.** Apply the Mirror only once the pictures are asymmetric. Then run rounds of `fit_outline` (FRONT,
   LEFT, alternating) with `outline_match` after each. **`fit_outline` moves every `also` object too.** Snapshot
   the head, hands, clothes and hair before the rounds and write their coordinates back after each round, or the
   clothes get warped with the body. Stop when a view is flat for two rounds. With the standard rings, strength 1.0
   and max_px 12 gained only 0.002 more (to 0.979). With denser rings (20 leg, 14 arm) the same settings made FRONT
   fall from 0.977 to 0.955.
7. **Finish with grab strokes.** When `fit_outline` is flat, plan grabs from the `outline_match` overlay with
   `scripts/outline_grab_plan.py`, which runs in the MCP client with no Blender needed. Its `geom_code(object, also)`
   is the `exec_python` code that returns the world box and the vertices.
   - First `vertex_grabs`: one grab per vertex on the outline, from the model's edge to the picture's in its pixel
     row, at gain 0.9, then 0.45.
   - Then `sliver_grabs`: one grab per 6 rows of each red or blue sliver, started between vertices, radius
     0.025 m, at gain 0.375. Gain 1.5 and 0.75 overshot: 0.974 and 0.979.
   - Snapshot the vertices before each round. Keep the round only if the view rises and every gated view still
     passes; otherwise restore and halve the gain.
   - The overlay's white "FRONT iou ..." label counts as model pixels and shifts the pixel-to-world frame. The
     planner masks it; do the same if you read the overlay yourself.

Never centre the crotch or neck from filled-in rings. Shifting them by the centre of the interpolated top rings
dropped the start to FRONT 0.948, and LEFT failed at 0.980. Measure them from a real section.

### Live test on a real character

The test used the Ghibli-style girl of this repository's 1:1 run (`ghibli_27f_holes.blend`, Midjourney FRONT and LEFT
pictures). It ran in a live GUI Blender 4.5.16 over the `blender-live` MCP server, with her clothes, hair, eyes and
boots, and her own head and hands as a cut-out stand-in. Her old body (`body_retopo`, 142,130 verts) was replaced by
a measured body cage:

| | Old body (`body_retopo`) | Body cage: 14 fit rounds + 4 kept grab rounds |
|---|---|---|
| Vertices (mirrored) | 142,130 | **1,159** (703 at the cage) |
| FRONT outline IoU (gate 0.98) | 0.9832 passed | **0.9807 passed** (0.9791 after the fit rounds) |
| LEFT outline IoU | 0.9837 passed | **0.9813 passed** |
| n-gons / non-manifold / flipped edges | n/a | 0 / 0 / 0 |
| Knee bent 70° on automatic weights | n/a | 0 faces collapsed below 25 %, 0 stretched past 3× |

- **The gap after `fit_outline`:** FRONT stalled at 0.9791, with 235 more error pixels than the old body. They were
  1-pixel slivers along the inner arms under the sleeves and the inner legs. The picture-plane warp averages a thin
  limb's two edges together, so it cannot move them apart.
- **The grab finish:**
  - `vertex_grabs` took FRONT from 0.9791 to 0.9798 (28 strokes) and later 0.9803 (15 strokes at gain 0.45).
  - `sliver_grabs` at gain 0.375 took it to 0.9801 and then 0.9807 (110 to 118 strokes).
  - LEFT stayed at 0.9813 throughout.
  - Saved as `ghibli_cage_04_grab.blend`, reopened, and measured again: FRONT 0.9807 and LEFT 0.9813, both passed.
    `topology_report` still clean, and the knee bend still clean.
- **The old body's state:** it was culled under the shirt and sleeves (no surface from z 1.23 to 1.30 m, no upper
  arm). Two torso rings and the upper-arm sections were interpolated.
- **What the test shows:** the method works on an existing character. Measuring and `fit_outline` get within 0.001
  of the gate, and edge-by-edge grab strokes close it.
- **Scripts:** the test is in `.scratch/body-cage-live/` (`b_build.py`, `f_final.py`, `grab_loop.py`,
  `mcpcall.py`; git-ignored).
- **Running it:** start Blender yourself with the bridge (`blender.exe -noaudio file.blend --python
  mcp/blender-live/bridge.py`, `BLENDER_LIVE_PORT` set) at its default window size. Do not shrink the window with
  `-p 40 40 800 600`: `silhouettes` captures the 3D Viewport OpenGL buffer, and a 4:3 small window shifted `LEFT`
  IoU from 0.9813 to 0.9757. A Blender started by `blender_launch` from a `uv run` client is killed when that
  client exits.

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
