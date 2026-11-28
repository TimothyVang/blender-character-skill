Finish the Ghibli-style girl on her new body cage, from
.scratch/body-cage-live/ghibli_cage_04_grab.blend. Use the blender-character skill, the blender-live MCP tools and,
when mounted, the blender_scene relay. Read skill://blender-character first, then its
references/body-cage-topology.md, references/likeness-1to1.md and references/10-rigging-posing.md, before the first
change.

Blender: call blender_launch (blender-live bridge, port 9876) with the file, go to frame 1 (the rig's rest pose), and
set undo_steps 8 and undo_memory_limit 2048. Never touch another Blender the person has open.

What is in the file: `Body_cage` is the 1,159-vertex mirrored body built with body_cage + body_limbs. Its Mirror is
already applied, and it is fitted and grab-finished. `STANDIN_head_hands` is her old head and hands, cut from
`body_retopo`. Her clothes (`Shirt_retopo`, `Skirt_retopo`, `Boot.L_retopo`, `Boot.R_retopo`), hair (`Hair.Band`,
`Hair.Cap`, `Hair.Lock`, `hair_scalp`), `Eye.L`, `Eye.R` and `Mouth` are on the armature `rig`. `body_retopo` is the
old body: use it as a measuring source and weight donor only.

Pictures: .scratch/ghibli-character/refs/{front,left,right,back}_clean.png as FRONT, LEFT, RIGHT and BACK.
- Gated views: FRONT and LEFT.
- BACK and RIGHT disagree with those (reference_pairs 0.893 and 0.880): report them, do not gate them.
- TOP is a T-pose: report only.
- Outline set (`also` for outline_match and visual_match): STANDIN_head_hands (until it is joined in), Boot.L_retopo,
  Boot.R_retopo, Eye.L, Eye.R, Hair.Band, Hair.Cap, Hair.Lock, hair_scalp, Mouth, Shirt_retopo, Skirt_retopo.
- Paint settings for every paint and check: priority_views=["LEFT","FRONT"], palette_view="FRONT", power=14,
  priority_cos=0.15, warp=False, tex_size=2048, and fill_colours {"Body_cage": "#fdddc7", "hair_scalp": "#453026",
  "Hair.Band": "#453026", "Hair.Cap": "#453026", "Hair.Lock": "#453026"}.

Starting point (measured): outline_match FRONT 0.9807 passed, LEFT 0.9813 passed. topology_report: 0 n-gons,
0 non-manifold, 0 flipped. A 70-degree knee bend on automatic weights left 0 faces collapsed.

Done when all of this holds on a saved file that was reopened, at frame 1:
1. **Topology (body-cage-topology.md stage 4 and stage 7).** The hip's 5-pole is cut so the diagonal hip flow
   continues. The butt and knee have support loops: the knee dense in front and merged at the back. There is at
   least one armpit loop. The wavy thigh and lower-calf loops are flattened. topology_report on Body_cage shows:
   ngons 0, non_manifold 0, every tri_z in a low-deformation place (side of the hip, lower belly, back of the knee),
   and every 6-pole listed and explained.
2. **One body.** The head and hands from STANDIN_head_hands are joined into Body_cage with bridge_matching_loops:
   the neck and wrist rings retopologized to matching counts, with no gaps and no n-gons. STANDIN_head_hands is
   deleted, and the outline set no longer lists it.
3. **Outline.** After every geometry change, outline_match on FRONT and LEFT stays >= 0.98. To get it back, use
   fit_outline (snapshot and restore the clothes around every round) and the grab finish
   (scripts/outline_grab_plan.py).
4. **Rig.** Body_cage deforms with `rig`: Armature modifier, weights transferred from body_retopo (Data Transfer,
   nearest face interpolated), then limit 4 and normalize. Body_cage and the clothes are posed in every test pose
   of 10-rigging-posing.md.
   - No Body_cage face collapses below 25 % or stretches past 3x of its rest area.
   - Count the Body_cage vertices outside Shirt_retopo and Skirt_retopo in each pose, the way
     .scratch/body-cage-live/c_poke.py does. The count is no higher than body_retopo's in the same pose.
   - Then back to rest at frame 1.
5. **Paint.** Body_cage is UV-unwrapped with no overlap (07-uv.md) and painted with project_paint using the
   settings above. visual_match passes every gate on FRONT and LEFT: iou >= 0.98, ssim >= 0.78,
   interior_edge_f1 >= 0.60, delta_e_mean <= 10, clay_banding_ratio <= 1.60.
6. **Orbit.** orbit_check(object="CHARACTER" or the full set, 45-degree steps, elevations -30, 0 and 30) reports
   failed: 0. BACK, RIGHT and TOP are reported with their numbers and the reason they are not gated.
7. **Skill.** Every new finding is written into the skill: references/body-cage-topology.md, the stage files it
   touches, and new or changed helpers with a check.
   - scripts/body_cage_check.py passes in headless Blender 4.5.16 and `python -m pytest tests` passes.
   - The installed copies in ~/.omp/agent/skills/blender-character and ~/.claude/skills/blender-character are synced.
   - Each finished criterion is committed with the eval `commit` namespace, holding only your own lines.

Or stop when a criterion has stalled for two rounds and you can name the cause with a measurement.

Rules:
- Never lower a threshold or narrow a check to pass. Report a failing number as failed.
- fit_outline moves every `also` object. Snapshot their vertex coordinates before a round and restore them after it.
- Keep a geometry round only if the failing number moves the right way and every passing gate still passes.
  Otherwise restore the snapshot.
- One long call per message; report the numbers after each.
- Save each passing state as .scratch/body-cage-live/ghibli_cage_05_*.blend and up.
- Write only inside C:\Users\newbi\Desktop\blender-character-skill (plus the two installed skill copies).

Final report: a table of every gate per view, with its number, for outline, visual_match, orbit, poses and topology.
Add the saved file, the sheet paths, the commits, and what is still visible by eye.
