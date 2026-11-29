# VFX Grace — "Blender Creature Effects: The Complete Workflow (Wolf)" (`VRjQHAowu6o`) visual study walkthrough

Source studied (all 8 sheets + 1080p zoomed UI panel composites watched):
- **Video (60 s, music only — caption track contains `[Music]` only):** [Blender Creature Effects: The Complete Workflow - Tutorial Trailer](https://www.youtube.com/watch?v=VRjQHAowu6o) (`[VG mm:ss]`)
- **Studio:** [VFX Grace](https://www.youtube.com/channel/UCi1gfzh-ZIQjphg2Xkj_OLA)

## Visual pipeline extracted from the Blender UI frames

Because the audio track is music-only, every technical detail below was read directly from the Blender editors visible in the frames:

1. **Anatomical Face Sets + `Multires` Level 5 rhinarium sculpting (`[VG 00:15–00:18, 00:38–00:40]`):**
   - Starting from a clean quadruped cage (`[VG 00:15]`), the body is partitioned into **per-region Sculpt Mode Face Sets** (head/muzzle, neck, chest/scapula, ribcage, upper/lower foreleg, thigh, lower hindleg `[VG 00:38]`) and shaped with `Grab` (`Radius 168 px`, `Strength 0.400`, `Symmetry X`, `Grab Silhouette` option in Brush Settings) beside a multi-angle wolf photo reference board.
   - Snarl compression wrinkles, upper-lip curl, heterodont canines/carnassials, ridged palate, and wet eyelid rims are sculpted at `[VG 00:17]`; cobblestone nose-pad (`rhinarium`) papillae, median philtrum groove, and comma nostril slits are sculpted non-destructively on **`Multires` (`Level Viewport 5, Sculpt 5, Render 5`)** (`[VG 00:40]`).
2. **Grease Pencil flow guides + multi-zone Particle Hair coat partitioning (`[VG 00:19–00:25, 00:41–00:42, 00:47]`):**
   - Cross-contour blue fur-flow lines are sketched directly over the neck and shoulder (`[VG 00:41]`) before grooming.
   - Instead of one body-wide groom, `Wolf_Body` splits the coat into **named anatomical Particle Systems** (`Hair_Head_A..G`, `Hair_Leg_A..D`, `Hair_Neck_A`, `Hair_Neck_A.1..A.3`, `Hair_Neck_B`, flank coat, hindleg feathering, plumed tail `[VG 00:19–00:25, 00:42]`), combed in `Particle Edit` with `Comb` (`Radius 115 px`, `Strength 0.436`, **`Deflect Emitter` on, `Distance 0.1 m`**) and shaded per zone in Cycles (`Hair_Head_E` `Principled Hair BSDF` root-to-tip variation `[VG 00:47]`).
3. **Digitigrade skeleton + internal muscle bellies, fascia skin-slide bridges & 2D facial picker (`[VG 00:27–00:36, 00:44–00:46]`):**
   - Edit bones (`DEF_spine_01...`, `Roll 141°`, `Length 0.0558 m` `[VG 00:44]`) align to true quadruped osteology including the accessory carpal/dewclaw and ground-plane paw-pad roll pivots (`[VG 00:45]`).
   - An X-ray stride cutaway (`[VG 00:30]`) and close-up (`[VG 00:45]`) show **internal `Stretch To` muscle deformers** along the thigh/hamstring plus **transverse fascia/webbing bridge controls** spanning foreleg-to-chest (axilla) and thigh-to-flank (stifle/groin) so skin slides smoothly across limb junctions during a gallop (`[VG 00:34]`).
   - A 2D viewport **facial GUI picker** (`eyebrow.L/R`, `eyelid.L/R`, `ear.L/R`, `nose`, `lip_U.L/R`, `lip.L/R`, `lip_D.L/R`, `mouth` `[VG 00:27]`) drives dense muzzle/lip micro-controls and 3-ring ear cones for snarls and howls (`[VG 00:06–00:12]`).
