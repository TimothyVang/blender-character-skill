"""Run every Python helper block in references/creature-paleoart-route.md verbatim in headless Blender and check its output.

  blender --background --factory-startup --python skill/blender-character/scripts/creature_route_check.py -- .scratch/creature-route-check
"""
import json
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

REFS = Path(__file__).resolve().parent.parent / "references"
MD = REFS / "creature-paleoart-route.md"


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


def make_test_creature_body(name: str = "Rex_Body") -> bpy.types.Object:
    """Build an elongated 12.5 m snout-to-tail quad body proxy (-4.8 m snout to +7.7 m tail) with 4 seam-split UV segments."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_seg, n_rings = 16, 24
    rings = []
    for r_i in range(n_rings + 1):
        t = r_i / n_rings
        y = -4.8 + 12.5 * t
        rad = max(0.10, 0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.15)) * (1.0 - 0.55 * t))
        z_center = 3.55 - 0.45 * t
        ring = [
            bm.verts.new((math.cos(2 * math.pi * s / n_seg) * rad, y, z_center + math.sin(2 * math.pi * s / n_seg) * rad))
            for s in range(n_seg)
        ]
        rings.append(ring)
    for r_i in range(n_rings):
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            f = bm.faces.new((rings[r_i][s], rings[r_i][sn], rings[r_i + 1][sn], rings[r_i + 1][s]))
            uvs4 = ((s / n_seg, r_i / n_rings), ((s + 1) / n_seg, r_i / n_rings), ((s + 1) / n_seg, (r_i + 1) / n_rings), (s / n_seg, (r_i + 1) / n_rings))
            for lp, uv in zip(f.loops, uvs4):
                lp[uv_layer].uv = uv
    bm.edges.ensure_lookup_table()
    for r_cut in (6, 12, 18):
        ring_set = set(rings[r_cut])
        for e in bm.edges:
            if e.verts[0] in ring_set and e.verts[1] in ring_set:
                e.seam = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def check_refs_teeth_and_folds(ns: dict, checks: dict, counts: dict) -> None:
    refs = ns["skeletal_ref_planes"](length_m=12.5, height_m=4.1)
    sockets = [
        ((0.24, -4.55 + 0.14 * i, 3.45), (0.08, 0.0, 0.0), (0.018, 0.028, 0.13 - 0.01 * abs(i - 2)))
        for i in range(6)
    ]
    teeth = ns["uv_tooth_arcade"]("Rex_Teeth", sockets, mirror_x=True)
    h_teeth = eval_health(teeth)
    t_uvs = np.array([lp.uv[:] for lp in teeth.data.uv_layers.active.data])
    checks["skeletal_refs_and_uv_teeth"] = (
        set(refs) == {"REF_RIGHT", "REF_TOP"}
        and abs(refs["REF_RIGHT"].empty_display_size - 12.5) < 1e-6
        and h_teeth["non_quads"] == 0
        and h_teeth["non_manifold"] == 0
        and h_teeth["boundary"] == 0
        and float(t_uvs.min()) >= 0.0
        and float(t_uvs.max()) <= 1.0
    )
    counts["teeth_eval_faces"] = h_teeth["faces"]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1.0, location=(0.0, 0.0, 3.0))
    sculpt_ob = bpy.context.active_object
    sculpt_ob.name = "Rex_SculptPatch"
    r0 = np.array([v.co.length for v in sculpt_ob.data.vertices])
    moved = ns["crease_and_bolster_folds"](
        sculpt_ob,
        fold_paths=[[(0.35, -0.85, 3.2), (0.55, -0.75, 2.9), (0.45, -0.80, 2.6)]],
        groove_width=0.08,
        depth=0.03,
        bolster_ratio=0.5,
        mirror_x=True,
    )
    dr = np.array([v.co.length for v in sculpt_ob.data.vertices]) - r0
    checks["crease_and_bolster_both_signs"] = moved > 40 and float(dr.min()) < -0.012 and float(dr.max()) > 0.005
    counts["fold_moved_verts"] = moved


def check_eye_udims_and_fuzz(ns: dict, body_ob, checks: dict, counts: dict) -> None:
    eye_parts = ns["reptile_eye_assembly"](body_ob, socket_center=(0.42, -4.05, 3.72), radius=0.05, side="L")
    wet = eye_parts["eye_wet"]
    nict = eye_parts["nict_mem"]
    pupil = eye_parts["pupil"]
    checks["reptile_5part_eye_and_meniscus"] = (
        set(eye_parts) == {"eye", "pupil", "cornea", "nict_mem", "eye_wet"}
        and [m.type for m in wet.modifiers] == ["SUBSURF", "SHRINKWRAP", "SHRINKWRAP", "SOLIDIFY"]
        and wet.modifiers[1].target == body_ob
        and wet.modifiers[1].vertex_group == "WrapBody"
        and wet.modifiers[2].target == eye_parts["cornea"]
        and wet.modifiers[2].vertex_group == "WrapEye"
        and nict.modifiers[0].wrap_mode == "OUTSIDE_SURFACE"
        and {"Basis", "Contract_L", "Expand_L"} <= set(pupil.data.shape_keys.key_blocks.keys())
    )

    used_tiles = ns["assign_longitudinal_udims"](body_ob, n_tiles=4)
    b_uvs = np.array([lp.uv[:] for lp in body_ob.data.uv_layers.active.data])
    mat_body = ns["build_creature_udim_sss_material"]("Mat_Rex_Body", tile_numbers=(1001, 1002, 1003, 1004), res=128, sss_scale=0.1)
    body_ob.data.materials.append(mat_body)
    bsdf_body = next(n for n in mat_body.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col_img = bpy.data.images["Mat_Rex_Body_BaseColor"]
    checks["four_udims_and_random_walk_sss"] = (
        used_tiles == [1001, 1002, 1003, 1004]
        and float(b_uvs[:, 0].min()) >= 0.0
        and float(b_uvs[:, 0].max()) <= 4.0
        and [t.number for t in col_img.tiles] == [1001, 1002, 1003, 1004]
        and bsdf_body.subsurface_method == "RANDOM_WALK"
        and abs(bsdf_body.inputs["Subsurface Scale"].default_value - 0.1) < 1e-6
    )
    counts["udim_tiles"] = used_tiles

    fur_ob = ns["attach_creature_fuzz"](body_ob, col_img, filament_len=0.08, points_per_curve=5)
    fur_mat = fur_ob.data.materials[0]
    hbsdf = next(n for n in fur_mat.node_tree.nodes if n.type == "BSDF_HAIR_PRINCIPLED")
    has_surface_deform_gn = any(m.type == "NODES" and "Surface" in m.name for m in fur_ob.modifiers)
    checks["dorsal_fuzz_curves_and_hair_bsdf"] = (
        "Fuzz" in body_ob.vertex_groups
        and len(fur_ob.data.curves) > 20
        and len(fur_ob.data.points) == len(fur_ob.data.curves) * 5
        and fur_ob.data.surface == body_ob
        and has_surface_deform_gn
        and "surface_uv_coordinate" in fur_ob.data.attributes
        and hbsdf.parametrization == "COLOR"
        and getattr(hbsdf, "model", "CHIANG") == "CHIANG"
        and bpy.context.scene.cycles_curves.shape == "RIBBONS"
    )
    counts["fuzz_curves"] = len(fur_ob.data.curves)


def check_theropod_rig(ns: dict, checks: dict, counts: dict) -> bpy.types.Object:
    rig = ns["theropod_creature_rig"]("Rex_Armature")
    pb = rig.pose.bones
    dg = bpy.context.evaluated_depsgraph_get()
    rig_eval = rig.evaluated_get(dg)
    rest_tail_tip = (rig_eval.matrix_world @ rig_eval.pose.bones["Tail_05"].tail).copy()
    rest_ankle = (rig_eval.matrix_world @ rig_eval.pose.bones["Metatarsus_L"].head).copy()
    rest_toe_tip = (rig_eval.matrix_world @ rig_eval.pose.bones["MidToe_2_L"].tail).copy()
    rest_muscle_scale_x = rig_eval.pose.bones["ShoulderMuscle_L"].matrix.to_scale().x

    pb["Tail_Ctrl_0"].rotation_mode = "XYZ"
    pb["Tail_Ctrl_0"].rotation_euler = (0.0, 0.0, 0.6)
    pb["LegIk_L"].location = (0.0, -0.25, 0.35)
    pb["Shoulder_L"].rotation_mode = "XYZ"
    pb["Shoulder_L"].rotation_euler = (0.45, 0.0, 0.0)
    bpy.context.view_layer.update()

    dg = bpy.context.evaluated_depsgraph_get()
    rig_eval = rig.evaluated_get(dg)
    posed_tail_tip = (rig_eval.matrix_world @ rig_eval.pose.bones["Tail_05"].tail).copy()
    posed_ankle = (rig_eval.matrix_world @ rig_eval.pose.bones["Metatarsus_L"].head).copy()
    posed_muscle_scale_x = rig_eval.pose.bones["ShoulderMuscle_L"].matrix.to_scale().x

    pb["LegIk_L"].location = (0.0, 0.0, 0.0)
    pb["MidToe_Ctrl_L"].scale = (1.0, 0.5, 1.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    curled_toe_tip = (rig.evaluated_get(dg).matrix_world @ rig.evaluated_get(dg).pose.bones["MidToe_2_L"].tail).copy()

    pb["MidToe_Ctrl_L"].scale = (1.0, 1.5, 1.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    splayed_toe_tip = (rig.evaluated_get(dg).matrix_world @ rig.evaluated_get(dg).pose.bones["MidToe_2_L"].tail).copy()
    curl_splay_span = (splayed_toe_tip - curled_toe_tip).length

    checks["theropod_ik_and_muscle_stretch"] = (
        (posed_ankle - rest_ankle).length > 0.10
        and abs(posed_muscle_scale_x - rest_muscle_scale_x) > 0.02
        and {"LegIKSwitch", "DigitsCtrls", "WiggleBones"} <= set(rig.data.collections.keys())
        and pb["Big_Ctrl"]["LegIKSwitch_L"] == 1
    )
    checks["additive_tail_curl_and_action_toes"] = (
        abs(posed_tail_tip.x - rest_tail_tip.x) > 0.50
        and (curled_toe_tip - rest_toe_tip).length > 0.02
        and (splayed_toe_tip - rest_toe_tip).length > 0.01
        and curl_splay_span > 0.25
    )
    counts["tail_swing_m"] = round(abs(posed_tail_tip.x - rest_tail_tip.x), 4)
    counts["toe_curl_splay_span_m"] = round(curl_splay_span, 4)
    return rig


def check_general_monster_extensions(ns: dict, rig, checks: dict, counts: dict) -> None:
    # 7a. Spline-IK S-wave tentacle
    tent = ns["spline_ik_tentacle_rig"](
        rig, "Tentacle_L", [(0.4, -3.5, 2.5), (1.1, -4.1, 2.3), (1.8, -4.7, 2.1), (2.5, -5.3, 1.9)], parent_bone="Spine_2", n_bones=8
    )
    pb = rig.pose.bones
    pb["Tentacle_L_Ctrl_1"].location = (0.0, 0.55, 0.35)
    pb["Tentacle_L_Ctrl_2"].location = (0.0, -0.55, -0.35)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    re_rig = rig.evaluated_get(dg)
    mid_z_1 = re_rig.pose.bones["Tentacle_L_02"].tail.z
    mid_z_2 = re_rig.pose.bones["Tentacle_L_06"].tail.z
    checks["monster_spline_ik_tentacle_swave"] = len(tent["chain"]) == 8 and abs(mid_z_1 - mid_z_2) > 0.25

    # 7b. Folding dragon/bat patagium wing
    wing = ns["wing_patagium_rig"](rig, side="L", parent_bone="Spine_2", shoulder=(0.45, -2.0, 3.25), span=3.0, n_fingers=4)
    dg = bpy.context.evaluated_depsgraph_get()
    rest_f3 = (rig.evaluated_get(dg).matrix_world @ rig.evaluated_get(dg).pose.bones["WingFinger_3_L"].tail).copy()
    pb[wing["fold_ctrl"]].rotation_mode = "XYZ"
    pb[wing["fold_ctrl"]].rotation_euler = (0.0, 0.0, -0.65)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    folded_f3 = (rig.evaluated_get(dg).matrix_world @ rig.evaluated_get(dg).pose.bones["WingFinger_3_L"].tail).copy()
    checks["monster_wing_fold_and_patagium"] = (folded_f3 - rest_f3).length > 0.40 and len(wing["membranes"]) == 4

    # 7c. Parameterized quadruped/arachnid IK limb + rigid dorsal spike osteoderm (zero strain under bend)
    quad_leg = ns["add_monster_limb_ik"](
        rig, "FrontLeg_L", [(0.55, -2.2, 2.8), (0.65, -1.8, 1.8), (0.60, -2.3, 0.8), (0.60, -2.6, 0.1), (0.60, -2.9, 0.05)], parent_bone="Spine_2"
    )
    dg = bpy.context.evaluated_depsgraph_get()
    rest_ankle_q = rig.evaluated_get(dg).pose.bones["FrontLeg_L_Seg_2"].head.copy()
    rig.pose.bones["FrontLeg_L_IK"].location = (0.0, -0.25, 0.30)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.12, depth=0.45, location=(0.0, 2.5, 3.55))
    spike = bpy.context.active_object
    spike.name = "Rex_OsteodermSpike"
    rest_edge_len = (spike.data.vertices[0].co - spike.data.vertices[4].co).length
    ns["bind_rigid_osteoderms"](rig, [(spike, "Tail_02")])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    posed_ankle_q = rig.evaluated_get(dg).pose.bones["FrontLeg_L_Seg_2"].head.copy()
    eval_spike = spike.evaluated_get(dg).to_mesh()
    posed_edge_len = (eval_spike.vertices[0].co - eval_spike.vertices[4].co).length
    spike.evaluated_get(dg).to_mesh_clear()

    checks["monster_multi_limb_and_rigid_armor"] = (
        quad_leg["chain_count"] == 3
        and (posed_ankle_q - rest_ankle_q).length > 0.15
        and abs(posed_edge_len - rest_edge_len) < 1e-5
    )
    counts["rig_bones"] = len(rig.data.bones)



def check_breakdown_leviathan_and_wolf_modules(ns: dict, rig, body_ob, checks: dict, counts: dict) -> None:
    # 8.1 + 8.2 Bulky head support bones + stretchy/S-buckling Tongue IK & lateral CheekFlap IK [DN]
    supp = ns["add_volume_support_bones"](rig, main_chain=["Neck_0", "Head"], radial_offsets=[(0.28, 0.18), (0.0, 0.32), (0.0, -0.22)])
    oral = ns["add_stretchy_tongue_and_flap_ik"](rig, head_bone="Head", jaw_bone="Jaw")
    pb = rig.pose.bones
    pb["Tongue_IK"].location = (0.0, -0.25, 0.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ext_tip_y = (rig.evaluated_get(dg).matrix_world @ rig.evaluated_get(dg).pose.bones["Tongue_3"].tail).y
    pb["Tongue_IK"].location = (0.0, 0.28, 0.06)
    pb["CheekFlap_IK_L"].location = (0.14, 0.0, 0.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    re_rig = rig.evaluated_get(dg)
    ret_tip_y = (re_rig.matrix_world @ re_rig.pose.bones["Tongue_3"].tail).y
    mid_buckle_z = abs(re_rig.pose.bones["Tongue_1"].tail.z - re_rig.pose.bones["Tongue_2"].tail.z)
    flap_x = (re_rig.matrix_world @ re_rig.pose.bones["CheekFlap_1_L"].tail).x
    checks["support_bones_and_oral_ik"] = (
        len(supp) == 8
        and rig.data.display_type == "STICK"
        and ext_tip_y < ret_tip_y - 0.25
        and mid_buckle_z > 0.01
        and flap_x > 0.38
    )
    counts["support_bones_added"] = len(supp)

    # 8.3 Hooked 2x2x2 saliva Lattice + 2D breath Noise shape keys + hidden Spit emitter [DN]
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.015, depth=0.22, location=(0.0, -4.15, 3.38))
    saliva = bpy.context.active_object
    saliva.name = "Monster_Saliva"
    sal_rig = ns["build_hooked_saliva_rig"](rig, saliva, upper_bone="Head", lower_bone="Jaw", roar_range=(20, 45), add_spit_emitter=True)
    bpy.context.scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ev_sal0 = saliva.evaluated_get(dg).to_mesh()
    h0 = max(v.co.z for v in ev_sal0.vertices) - min(v.co.z for v in ev_sal0.vertices)
    saliva.evaluated_get(dg).to_mesh_clear()

    pb["Jaw"].rotation_mode = "XYZ"
    pb["Jaw"].rotation_euler = (0.55, 0.0, 0.0)
    if (rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones["Jaw"].tail.z) > 3.25:
        pb["Jaw"].rotation_euler = (-0.55, 0.0, 0.0)
    bpy.context.scene.frame_set(30)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev_sal1 = saliva.evaluated_get(dg).to_mesh()
    h1 = max((saliva.matrix_world @ v.co).z for v in ev_sal1.vertices) - min((saliva.matrix_world @ v.co).z for v in ev_sal1.vertices)
    y_bow_span = abs(float(np.mean([v.co.y for v in ev_sal1.vertices])))
    saliva.evaluated_get(dg).to_mesh_clear()
    pb["Jaw"].rotation_euler = (0.0, 0.0, 0.0)
    checks["hooked_saliva_stretch_and_spit"] = (
        h1 > h0 + 0.08
        and y_bow_span > 1e-4
        and sal_rig["spit_emitter"] is not None
        and sal_rig["spit_emitter"].show_instancer_for_render is False
    )

    # 8.4 Leviathan serpentine follow-the-leader + banking pectoral fins [MD]
    levi = ns["serpentine_leviathan_rig"](
        name="LEVI",
        n_segments=8,
        seg_len=0.45,
        path_points=[(0.0, 0.0, 0.0), (-1.5, -1.5, 0.6), (1.5, -3.0, -0.5), (0.0, -4.8, 0.2)],
    )
    levi_ob = levi["rig"]
    for fr, loc in ((1, (0.0, 0.0, 0.0)), (10, (-1.8, -1.6, 0.5)), (20, (1.6, -3.2, -0.4))):
        bpy.context.scene.frame_set(fr)
        levi_ob.pose.bones["Bone"].location = loc
        levi_ob.pose.bones["Bone"].keyframe_insert("location", frame=fr)
    baked_segs = ns["bake_serpentine_follow_leader"](levi_ob, frame_start=1, frame_end=20, seg_len=0.45)
    bpy.context.scene.frame_set(20)
    dg = bpy.context.evaluated_depsgraph_get()
    ev_levi = levi_ob.evaluated_get(dg)
    seg_spread_x = max(ev_levi.pose.bones[s].head.x for s in levi["segments"]) - min(ev_levi.pose.bones[s].head.x for s in levi["segments"])
    fin_bank = abs(ev_levi.pose.bones["PecFin_L"].rotation_euler.y)
    checks["leviathan_serpentine_follow_leader"] = (
        baked_segs == 8
        and levi_ob.pose.bones["Bone"].constraints["Follow Path"].mute is True
        and seg_spread_x > 0.60
        and fin_bank > 0.01
    )

    # 8.5 Quadruped fascia bridges + multi-zone Hair Curves coat [VG]
    vg_res = ns["add_fascia_web_and_zone_groom"](
        body_ob,
        rig,
        fascia_specs=[("Fascia_Axilla_L", "FrontLeg_L_Seg_0", 0.5, "Spine_1"), ("Fascia_Stifle_L", "Femur_L", 0.6, "Spine_0")],
        coat_zones=[
            ("Hair_Head_A", lambda p: p.y < -3.2 and p.z > 3.3, 0.04, 0.0012, 0.35),
            ("Hair_Neck_Ruff", lambda p: -3.2 <= p.y < -1.2 and p.z > 3.1, 0.16, 0.0018, 0.20),
            ("Hair_Body_Coat", lambda p: -1.2 <= p.y <= 3.0 and p.z > 3.0, 0.09, 0.0015, 0.55),
        ],
    )
    checks["wolf_fascia_and_multizone_groom"] = (
        len(vg_res["fascia_bridges"]) == 2
        and set(vg_res["groom_zones"].keys()) == {"Hair_Head_A", "Hair_Neck_Ruff", "Hair_Body_Coat"}
        and all(len(ob.data.curves) > 5 for ob in vg_res["groom_zones"].values())
    )

    # 8.6 Two-tier idle/roar F-Curve Noise + frame-offset neck shake + saccadic eye leads + Light Linking [DN]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.05, location=(0.42, -4.05, 3.72))
    eye_ob = bpy.context.active_object
    eye_ob.name = "alien_eye_L"
    anim_res = ns["layer_creature_life_and_shake"](
        rig,
        neck_chain=["Spine_2", "Neck_0", "Head"],
        jaw_bone="Jaw",
        ik_targets=["Tongue_IK", "CheekFlap_IK_L"],
        eye_ob=eye_ob,
        roar_range=(20, 45),
        shake_start=55,
        shake_frames=40,
        frame_lag=6,
        gaze_beats=[(18, 0.35), (48, -0.30)],
        eye_lead_frames=4,
    )
    bpy.context.scene.frame_set(14)
    eye_yaw_after_lead = eye_ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).rotation_euler.z
    checks["layered_noise_shake_and_eye_lead"] = (
        anim_res["noise_modifiers"] >= 24
        and anim_res["eye_light"] is not None
        and anim_res["eye_light"].light_linking.receiver_collection is not None
        and abs(eye_yaw_after_lead - 0.35) < 0.02
    )

def main() -> None:
    out_dir = Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ".").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)

    ns: dict = {}
    for needle in (
        "def skeletal_ref_planes(",
        "def crease_and_bolster_folds(",
        "def reptile_eye_assembly(",
        "def assign_longitudinal_udims(",
        "def theropod_creature_rig(",
        "def attach_creature_fuzz(",
        "def spline_ik_tentacle_rig(",
        "def add_volume_support_bones(",
        "def build_hooked_saliva_rig(",
        "def serpentine_leviathan_rig(",
        "def add_fascia_web_and_zone_groom(",
        "def layer_creature_life_and_shake(",
    ):
        exec(compile(block_with(needle), f"{MD.name}:{needle}", "exec"), ns)

    checks: dict = {}
    counts: dict = {}
    check_refs_teeth_and_folds(ns, checks, counts)
    body_ob = make_test_creature_body("Rex_Body")
    check_eye_udims_and_fuzz(ns, body_ob, checks, counts)
    rig = check_theropod_rig(ns, checks, counts)
    check_general_monster_extensions(ns, rig, checks, counts)
    check_breakdown_leviathan_and_wolf_modules(ns, rig, body_ob, checks, counts)
    report = {"checks": checks, "all_passed": all(checks.values()), "counts": counts}
    (out_dir / "creature_route_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("CREATURE_ROUTE_CHECK", json.dumps(report))
    sys.exit(0 if report["all_passed"] else 1)


if __name__ == "__main__":
    main()
