# Meta Dumplings — "Leviathan Test Rig" (`dumnJ78SicI`) visual study walkthrough

Source studied (all 6 sheets + 1080p 2×/3× UI crops watched):
- **Video (57 s, 60 fps, silent):** [Leviathan Test Rig](https://www.youtube.com/watch?v=dumnJ78SicI) (`[MD mm:ss]`)
- **Artist:** [Meta Dumplings](https://www.youtube.com/channel/UCWUkuFOX1jVrjoecpU98gFg)
- **Software read on screen:** **Blender 4.5.3** (`Layout` workspace, `Pose Mode`, `Front Orthographic`, `10 Centimeters` grid, Rigify header extension enabled, sculpting origin ZBrush per title tags).

## What is on screen (and why a transcript misses 100% of it)

The upload has no narration or captions. Every finding comes from reading the Blender 4.5.3 viewport, top-left transform readout, Outliner, bottom modal status bar, and right-hand Bone Constraints panel:

1. **Modular rigid/semi-rigid armor sub-meshes (`[MD 00:00–00:02]`):**
   - Outliner shows armature `LEVI` (`(1) LEVI | metarig : Bone`) above `15+` separate `Lev*` mesh objects (`Lev...`) inside `Collection`.
   - Keeping ZBrush-sculpted carapace plates, dorsal spines, lateral gill spikes, pectoral fins, and serrated tail flukes as separate sub-meshes bound to individual spine/fin bones lets overlapping armor plates articulate and fan apart cleanly through 180° hairpin turns (`[MD 00:22, 00:41]`) with zero rubbery stretching.
2. **Single-lead freehand steering + toggleable `Follow Path` constraint (`[MD 00:03–00:56]`):**
   - At `[MD 00:03]`, the artist selects the single anterior head/root control `Bone` at static **Frame `1`** and enters interactive `G` Grab (`Dx: -2.928 m, Dy: -0 m, Dz: -0.094257 m` at `[MD 00:08]`; `Dx: -1.469 m, Dy: 0 m, Dz: 0.3363 m` at `[MD 00:50]`).
   - In `Bone Constraints` on `Bone`, a **`Follow Path`** constraint (`Animate Path`, `Offset: 0.00`, `Up: Z`, `Fixed Position: off`, `Curve Radius: off`, `Follow Curve: off`) is present with its **viewport eye muted** during the freehand test so the same master head bone supports both manual lead steering and spline-locked swimming paths.
3. **Follow-the-leader serpentine spine & banking pectoral flippers (`[MD 00:05–00:56]`):**
   - As `Bone` sweeps in S-curves, figure-eights, and 180° hairpins, every trailing vertebral segment, dorsal plate, and tail fluke follows the historical trajectory of the head without twist lock, while both pectoral fins bank and flare passively into turns (`[INFERENCE]` on unselected trailing bones: stateful viewport follow-the-leader / damped-track distance chain; reproduced deterministically for headless/scripted `bpy` agents via arc-length path-trailing `serpentine_leviathan_rig` + `bake_serpentine_follow_leader` in `references/creature-paleoart-route.md`).
