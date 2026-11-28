"""Run every Python helper block in references/anime-vrm-route.md verbatim in headless Blender and check its output.

  blender --background --factory-startup --python skill/blender-character/scripts/anime_vrm_check.py -- .scratch/anime-vrm-check
"""
import json
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

REFS = Path(__file__).resolve().parent.parent / "references"
MD = REFS / "anime-vrm-route.md"


def block_with(needle: str) -> str:
    for code in re.findall(r"```python\n(.*?)```", MD.read_text(encoding="utf-8"), re.S):
        if needle in code:
            return code
    raise SystemExit(f"missing python block containing {needle!r} in {MD.name}")


def eval_health(ob) -> dict:
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    out = {
        "verts": len(bm.verts),
        "faces": len(bm.faces),
        "non_quads": sum(len(f.verts) != 4 for f in bm.faces),
        "non_manifold": sum(not e.is_manifold for e in bm.edges),
        "boundary": sum(e.is_boundary for e in bm.edges),
    }
    bm.free()
    ob.evaluated_get(dg).to_mesh_clear()
    return out


def main() -> None:
    out_dir = Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ".").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)

    ns: dict = {}
    for needle in (
        "def round_cube(",
        "def pleated_skirt_cage(",
        "def nurbs_ribbon_to_strip_mesh(",
        "def build_mask_layer_material(",
        "def flatten_mask_layers_to_image(",
        "def vrm_humanoid_armature(",
        "def ensure_arkit_keys(",
    ):
        exec(compile(block_with(needle), f"{MD.name}:{needle}", "exec"), ns)

    checks = {}

    # 1. Round Cube + lash cage
    head = ns["round_cube"]("WL_Head", radius=0.12, cuts=8, location=(0.0, 0.0, 1.56))
    h_head = eval_health(head)
    radii = [((v.co).length) for v in head.data.vertices]
    checks["round_cube_all_quad_manifold"] = (
        h_head["faces"] == 6 * 64
        and h_head["non_quads"] == 0
        and h_head["non_manifold"] == 0
        and max(radii) - min(radii) < 1e-6
    )

    lash = ns["lash_cage"](
        "WL_Lash",
        head,
        arch_pts=[(0.025, -0.11, 1.57), (0.040, -0.108, 1.578), (0.058, -0.100, 1.575), (0.070, -0.090, 1.568)],
    )
    h_lash = eval_health(lash)
    checks["lash_cage_mirrored_subdiv"] = h_lash["faces"] > 16 and len(lash.modifiers) == 2

    # 2. Knife-pleat skirt cage
    skirt = ns["pleated_skirt_cage"]("WL_Skirt", n_pleats=16)
    h_skirt = eval_health(skirt)
    checks["pleated_skirt_solid_manifold"] = h_skirt["faces"] > 500 and h_skirt["non_manifold"] == 0 and h_skirt["boundary"] == 0

    # 3. Bevelled NURBS ribbon -> mesh + Gridify rectangular UVs
    ribbon = ns["nurbs_ribbon_to_strip_mesh"](
        "WL_Bang",
        points=[(0.02, -0.10, 1.66), (0.03, -0.125, 1.61), (0.035, -0.122, 1.55), (0.032, -0.115, 1.50)],
        radii=[0.9, 1.0, 0.65, 0.08],
        tilts_deg=[0.0, -8.0, -15.0, -20.0],
    )
    me_r = ribbon.data
    uvs = np.array([lp.uv[:] for lp in me_r.uv_layers.active.data])
    u_unique = np.unique(np.round(uvs[:, 0], 5))
    v_unique = np.unique(np.round(uvs[:, 1], 5))
    checks["nurbs_ribbon_gridified_uvs"] = (
        len(me_r.polygons) > 12
        and all(len(p.vertices) == 4 for p in me_r.polygons)
        and len(u_unique) == 5  # 4-sided profile opened along 1 seam => 5 vertical grid lines
        and len(v_unique) >= 6
        and float(uvs.min()) >= 0.0
        and float(uvs.max()) <= 1.0
    )

    # 4. Mask-per-role cel material + Standard view transform
    mat = ns["build_mask_layer_material"](
        "Cloth",
        base_rgba=(0.12, 0.15, 0.28, 1.0),
        layers=[
            ("ShirtMainShadow", "MULTIPLY", (0.55, 0.58, 0.72, 1.0)),
            ("ShirtSecondShadow", "MULTIPLY", (0.38, 0.40, 0.58, 1.0)),
            ("ShoeHiLight", "MIX", (0.95, 0.97, 1.0, 1.0)),
        ],
        res=512,
    )
    skirt.data.materials.append(mat)
    sc = bpy.context.scene
    checks["mask_layer_material_standard"] = (
        sc.view_settings.view_transform == "Standard"
        and sc.view_settings.look == "None"
        and all(f"Mask_Cloth_{r}" in bpy.data.images for r in ("ShirtMainShadow", "ShirtSecondShadow", "ShoeHiLight"))
    )

    # 4b. Flatten mask stack to one exportable sRGB texture
    bpy.data.images["Mask_Cloth_ShirtMainShadow"].pixels = [1.0] * (512 * 512 * 4)
    flat_img = ns["flatten_mask_layers_to_image"](
        "Cloth_Baked",
        base_rgba=(0.12, 0.15, 0.28, 1.0),
        layers_with_masks=[
            ("ShirtMainShadow", "MULTIPLY", (0.5, 0.5, 0.5, 1.0), "Mask_Cloth_ShirtMainShadow"),
            ("ShoeHiLight", "MIX", (1.0, 1.0, 1.0, 1.0), "Mask_Cloth_ShoeHiLight"),
        ],
        res=512,
    )
    checks["flatten_masks_to_srgb_png"] = (
        flat_img.size[:] == (512, 512)
        and flat_img.colorspace_settings.name == "sRGB"
        and abs(flat_img.pixels[0] - 0.06) < 2e-3
    )

    # 5. VRM Humanoid skeleton + Skirt/Hair secondary chains + 4-bone weight cap
    arm_ob = ns["vrm_humanoid_armature"]("Armature", h=1.70)
    sk_chain = ns["add_secondary_chain"](
        arm_ob, "Skirt", "skirt_0", [(0.0, -0.13, 0.98), (0.0, -0.16, 0.89), (0.0, -0.19, 0.80), (0.0, -0.22, 0.72)], "hips"
    )
    hr_chain = ns["add_secondary_chain"](
        arm_ob, "Hair", "hair_bang", [(0.02, -0.10, 1.66), (0.03, -0.12, 1.58), (0.03, -0.115, 1.50)], "head"
    )
    # Assign 6 synthetic weights to every vertex of `head` to prove the 4-influence cap + 0.01 prune + normalize
    test_bones = ["head", "neck", "chest", "spine", "shoulder.L", "shoulder.R"]
    for bname in test_bones:
        vg = head.vertex_groups.new(name=bname)
        vg.add(list(range(len(head.data.vertices))), 0.005 if bname == "shoulder.R" else 0.3, "REPLACE")
    cleaned = ns["limit_and_normalize_weights"](head, deform_groups=set(test_bones), limit=4, min_weight=0.01)
    max_inf = max(len(v.groups) for v in head.data.vertices)
    weight_sums = [sum(g.weight for g in v.groups) for v in head.data.vertices]
    checks["vrm_rig_and_4weight_limit"] = (
        len(arm_ob.data.bones) == 54 + len(sk_chain) + len(hr_chain)
        and "Skirt" in arm_ob.data.collections
        and "Hair" in arm_ob.data.collections
        and cleaned == len(head.data.vertices)
        and max_inf == 4
        and all(abs(s - 1.0) < 1e-5 for s in weight_sums)
    )
    # 5b. Hair ribbon linear chain gradient + neck-seam exact weight copy
    n_grad = ns["weight_hair_ribbon_chain"](ribbon, "head", hr_chain)
    zs_r = np.array([(ribbon.matrix_world @ v.co).z for v in ribbon.data.vertices])
    top_vi = int(zs_r.argmax())
    bot_vi = int(zs_r.argmin())
    top_groups = {ribbon.vertex_groups[g.group].name: g.weight for g in ribbon.data.vertices[top_vi].groups}
    bot_groups = {ribbon.vertex_groups[g.group].name: g.weight for g in ribbon.data.vertices[bot_vi].groups}
    head_dup = head.copy()
    head_dup.data = head.data.copy()
    head_dup.vertex_groups.clear()
    bpy.context.scene.collection.objects.link(head_dup)
    matched_seam = ns["copy_seam_weights"](head, head_dup, tol=1e-4)
    checks["hair_gradient_and_seam_copy"] = (
        n_grad == len(ribbon.data.vertices)
        and abs(top_groups.get("head", 0.0) - 1.0) < 1e-5
        and abs(bot_groups.get(hr_chain[-1], 0.0) - 1.0) < 1e-5
        and matched_seam == len(head.data.vertices)
    )
    bpy.data.objects.remove(head_dup, do_unlink=True)


    # 6. ARKit 52 blendshapes + L->R mirror + stacked jawOpen/mouthClose corrective
    n_keys = ns["ensure_arkit_keys"](head)
    kb = head.data.shape_keys.key_blocks
    # Pull +X mouth-corner region on mouthSmileLeft
    basis_co = np.empty(len(head.data.vertices) * 3, np.float64)
    kb["Basis"].data.foreach_get("co", basis_co)
    basis_co = basis_co.reshape(-1, 3)
    smile_l = basis_co.copy()
    mask_l = (basis_co[:, 0] > 0.02) & (basis_co[:, 1] < -0.05) & (basis_co[:, 2] < 0.0)
    smile_l[mask_l] += np.array((0.006, 0.002, 0.008))
    kb["mouthSmileLeft"].data.foreach_set("co", smile_l.ravel())
    mirrored_count = ns["mirror_shape_key_from_mix"](head, "mouthSmileLeft", "mouthSmileRight")
    smile_r = np.empty_like(basis_co)
    kb["mouthSmileRight"].data.foreach_get("co", smile_r.ravel())
    mask_r = (basis_co[:, 0] < -0.02) & (basis_co[:, 1] < -0.05) & (basis_co[:, 2] < 0.0)

    # Drop lower jaw on jawOpen, then seal lip vertices back to Basis Z via mouthClose while jawOpen=1.0
    jaw_open = basis_co.copy()
    jaw_mask = basis_co[:, 2] < -0.02
    jaw_open[jaw_mask, 2] -= 0.025
    kb["jawOpen"].data.foreach_set("co", jaw_open.ravel())
    closed_target = jaw_open.copy()
    lip_mask = jaw_mask & (basis_co[:, 2] > -0.05) & (basis_co[:, 1] < -0.06)
    closed_target[lip_mask, 2] = basis_co[lip_mask, 2] - 0.005
    ns["add_stacked_corrective_key"](head, "jawOpen", "mouthClose", closed_target)

    kb["jawOpen"].value = 1.0
    kb["mouthClose"].value = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    eval_me = head.evaluated_get(dg).to_mesh()
    eval_co = np.empty(len(eval_me.vertices) * 3, np.float64)
    eval_me.vertices.foreach_get("co", eval_co)
    eval_co = eval_co.reshape(-1, 3)
    head.evaluated_get(dg).to_mesh_clear()
    max_corr_err = float(np.abs(eval_co - closed_target).max())

    checks["arkit_52_mirror_and_corrective"] = (
        n_keys == 52
        and len(kb) == 53  # Basis + 52 ARKit keys
        and mirrored_count == int(mask_l.sum())
        and int(mask_r.sum()) == int(mask_l.sum())
        and float(np.linalg.norm((smile_r - basis_co)[mask_r], axis=1).mean()) > 0.009
        and max_corr_err < 1e-5
    )

    # 7. Disconnected-island face join + 8 sliding-iris eyeLook keys + GLB morph/skin export
    bpy.ops.mesh.primitive_circle_add(vertices=8, radius=0.012, fill_type="TRIFAN", location=(0.04, -0.11, 1.57))
    iris_l = bpy.context.active_object
    iris_l.name = "WL_Iris_L"
    bpy.ops.mesh.primitive_circle_add(vertices=8, radius=0.012, fill_type="TRIFAN", location=(-0.04, -0.11, 1.57))
    iris_r = bpy.context.active_object
    iris_r.name = "WL_Iris_R"
    head.shape_key_clear()
    island_map = ns["join_face_islands"](head, [iris_l, iris_r], head_bone="head")
    n_look = ns["build_eye_look_keys"](head, island_map["WL_Iris_L"], island_map["WL_Iris_R"])
    head.parent = arm_ob
    arm_mod = head.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = arm_ob
    glb_path = out_dir / "avatar_check.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=False,
        export_skins=True,
        export_morph=True,
        export_yup=True,
    )
    glb_bytes = glb_path.read_bytes()
    checks["face_islands_eyelook_and_glb_export"] = (
        n_look == 8
        and len(island_map["WL_Iris_L"]) == 9
        and glb_path.exists()
        and len(glb_bytes) > 4096
        and b"jawOpen" in glb_bytes
        and b"eyeLookUpLeft" in glb_bytes
        and b"tongueOut" in glb_bytes
    )

    report = {
        "checks": checks,
        "all_passed": all(checks.values()),
        "counts": {
            "head_faces": h_head["faces"],
            "skirt_eval_faces": h_skirt["faces"],
            "ribbon_faces": len(me_r.polygons),
            "armature_bones": len(arm_ob.data.bones),
            "arkit_keys": n_keys,
            "max_mouth_close_err_m": max_corr_err,
        },
    }
    (out_dir / "anime_vrm_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ANIME_VRM_CHECK", json.dumps(report))
    sys.exit(0 if report["all_passed"] else 1)


if __name__ == "__main__":
    main()
