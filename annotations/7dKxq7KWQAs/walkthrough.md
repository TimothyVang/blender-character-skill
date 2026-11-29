# DemNikoArt — "How I animated a Monster - A Blender Breakdown" (`7dKxq7KWQAs`) visual study walkthrough

Source studied (all 26 study sheets across 8 chapters watched):
- **Video (6 min 34 s, 60 fps, Blender 4.5.3 LTS):** [How I animated a Monster - A Blender Breakdown](https://www.youtube.com/watch?v=7dKxq7KWQAs) (`[DN mm:ss]`)
- **Collaborators:** Rigging & animation by Niko ([DemNikoArt](https://www.youtube.com/@DemNikoArt)); ZBrush sculpting & Mari texturing by Marlon Nunez ([@mrnunez3D](https://www.youtube.com/@mrnunez3D)); Blender EEVEE lighting & compositing by Gleb Alexandrov ([@GlebAlexandrov](https://www.youtube.com/@GlebAlexandrov)).

## Key lessons visible in the Blender 4.5.3 UI (including un-narrated screen values)

1. **Hull-proximity child support bones fix `Automatic Weights` on bulky heads (`[DN 00:23–01:05]`):**
   - A 6-bone centerline chain inside a `141,350`-vertex bulbous alien dome (`alien_head`, total scene `163,223` verts) leaves the tall dorsal crest and wide lateral cheeks far from any bone, so `Automatic Weights` heat diffusion overlaps and shears badly at `-76.88°` Z rotation (`[DN 00:31–00:36]`).
   - Adding dorsal, `3D Cursor`-mirrored lateral, and ventral child chains just inside the hull and parenting each (`Keep Offset`) to its matching `MAIN` centerline bone (`21` head bones total, `Display As: Stick` `[DN 00:39–00:58]`) partitions heat diffusion into crisp local islands (`Bone.016` at `[DN 01:03]`) with zero manual weight painting.
2. **Short `IK` chains beat spring add-ons (`Wiggle 2`) at 60 fps (`[DN 01:12–02:16]`):**
   - Testing `Wiggle 2` at **60 fps** (`Mass 1.0`, `Stiff 600 -> 300 -> 100`, `Damp 1.0`, `Quality 12 -> 2` `[DN 01:15–01:29]`) droops and twitches during fast head snaps and cannot deliberately flare appendages outward during a roar.
   - Replacing them with 3-bone chin/cheek feeler `IK` chains (`90` bones total across `Bones`, `MAIN`, `Mouth` collections `[DN 01:33–01:45]`), a **4-bone Tongue `IK`** that both stretches straight forward and buckles into an intra-oral **S-wave** when pushed back (`Dy/Dz +8.425 cm` `[DN 01:52–01:55]`), and **2-bone lateral toothed cheek-flap `IK`s** (`[DN 01:58–02:12]`, auto-captioned `"IS"` in the transcript) gives one-control precision.
3. **Simulation-free stretchy saliva (`2×2×2` hooked `Lattice` + dual phase-offset `Shape Key` `Noise` + throat `Spit emitter`, `[DN 02:29–03:25]`):**
   - One `2×2×2` `Lattice` (`Lattice.004`) wraps all sculpted saliva strands; `Empty top.004` (`Hook` on upper 4 points) is Bone-parented to upper skull `Bone.001` and `Empty bottom.004` (`Hook` on lower 4 points) is Bone-parented to jaw `Bone.004` (`[DN 02:31–02:50]`).
   - Un-narrated Graph Editor settings (`[DN 03:02–03:16]`): two outward-bowed shape keys (`Key 1`, `Key 2`) carry independent **restricted-range `Noise` modifiers** (`Key 1`: `Scale 4.000`, `Strength 0.707`, `Offset 0.000`; `Key 2`: `Scale 4.745`, `Strength 1.333`, `Offset -24.473`; `Start 294.000`, `End 373.000`, `Blend Out 20.000`) for 2D breath-blown flutter during the roar, paired with an unrendered throat `Spit emitter` strip (`Render As: Object`, `Icosphere`, `Scale 0.152–0.197`, `Scale Randomness 1.000`, `Show Emitter` off `[DN 03:21–03:25]`).
4. **Two-tier F-Curve `Noise`, frame-offset damped neck shake & saccadic eye leads (`[DN 03:35–05:25]`):**
   - Continuous living idle on `MAIN` Quaternion rotations: **`Scale 50.000, Strength 0.050`** (`[DN 04:20]`).
   - Stacked roar strain tremor (`Noise.001` on `Bone.004` and appendage IK target XYZ locations): **`Scale 5.000, Strength 0.050, Offset 4.760, Start 299.344, End 408.504, Blend In 5.000, Out 33.248`** (`[DN 04:31–04:46]`).
   - Post-roar exhaustion shake (`[DN 04:47–04:57]`): 8-extrema decaying Y-Quaternion oscillation (`frames 465–590`) copied down the 3 neck/head `MAIN` bones and **offset ~6–10 frames per bone** for a traveling whip wave.
   - Eyeball (`alien_head.467`) uses sharp saccadic step holds **leading** head turns (`[DN 05:01–05:10]`) plus dedicated EEVEE `Light Linking` (`light_eyes_*`) under Gleb Alexandrov's volumetric rim rig (`[DN 05:01, 05:25]`).
