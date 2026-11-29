"""Headless Blender 4.5 verification harness for scripts/art_lint.py.

Run:
  blender --background --factory-startup --python skill/blender-character/scripts/art_lint_check.py -- .scratch/art-lint-check

Verifies:
  1. Clean rigged, UV-unwrapped, PBR-shaded humanoid passes every G1-G6 rule (0 blockers, 0 warnings) + pose survival.
  2. Deliberate AI-slop defects (cardboard depth, negative scale, floating debris, non-manifold, n-gon, inside-out
     normals, self-intersection, overlapping/inverted/OOB UVs, sRGB Normal map, pure-black PBR albedo, unweighted
     verts, >4 bone influences, unnormalized weights, and crushed pose deformation) are EVERY ONE caught cleanly.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))
import art_lint  # noqa: E402


def _clear_scene() -> None:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me, do_unlink=True)
    for arm in list(bpy.data.armatures):
        bpy.data.armatures.remove(arm, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img, do_unlink=True)


def _make_clean_character() -> tuple[bpy.types.Object, bpy.types.Object, bpy.types.Object]:
    """Build a clean, manifold, all-quad, grounded 1.7m character with clean UVs, PBR textures, and 2-bone rig."""
    _clear_scene()
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    root = bpy.data.objects.new("CHARACTER", None)
    sc.collection.objects.link(root)
    # All-quad evenly proportioned box 0.42m wide x 0.28m deep x 1.70m tall standing on Z=0
    # Use vertical cuts proportional to height so every quad stays near 1:1-2:1 aspect ratio
    me = bpy.data.meshes.new("body_retopo_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # Cut vertical edges (Z-aligned) into 10 segments; horizontal edges into 2 segments
    z_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5]
    bmesh.ops.subdivide_edges(bm, edges=z_edges, cuts=9, use_grid_fill=True)
    xy_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 0.1]
    bmesh.ops.subdivide_edges(bm, edges=xy_edges, cuts=2, use_grid_fill=True)
    for v in bm.verts:
        v.co.x *= 0.42
        v.co.y *= 0.28
        v.co.z = (v.co.z + 0.5) * 1.70
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

    bm.to_mesh(me)
    bm.free()

    body = bpy.data.objects.new("body_retopo", me)
    sc.collection.objects.link(body)
    body.parent = root

    # Real Blender Smart UV Project (non-overlapping, proportional texel density, >60% coverage)
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    body.select_set(False)
    # Clean PBR material with sRGB BaseColor (mid-grey 0.55) and Non-Color Normal map (256x256 POT)
    mat = bpy.data.materials.new("body_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    albedo = bpy.data.images.new("body_albedo", width=256, height=256)
    albedo.colorspace_settings.name = "sRGB"
    albedo.pixels.foreach_set([0.55, 0.48, 0.44, 1.0] * (256 * 256))
    albedo.pack()

    nrm = bpy.data.images.new("body_normal", width=256, height=256)
    nrm.colorspace_settings.name = "Non-Color"
    nrm.pixels.foreach_set([0.5, 0.5, 1.0, 1.0] * (256 * 256))
    nrm.pack()

    tex_a = nt.nodes.new("ShaderNodeTexImage")
    tex_a.image = albedo
    nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = nrm
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    body.data.materials.append(mat)

    # Clean single-root armature with symmetric L/R child bones
    arm_data = bpy.data.armatures.new("rig_data")
    arm = bpy.data.objects.new("rig", arm_data)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    b_root = eb.new("root")
    b_root.head = (0.0, 0.0, 0.0)
    b_root.tail = (0.0, 0.0, 0.85)
    b_root.use_deform = True

    b_top = eb.new("spine")
    b_top.head = (0.0, 0.0, 0.85)
    b_top.tail = (0.0, 0.0, 1.70)
    b_top.parent = b_root
    b_top.use_deform = True

    b_l = eb.new("arm.L")
    b_l.head = (0.10, 0.0, 1.30)
    b_l.tail = (0.25, 0.0, 1.30)
    b_l.parent = b_top
    b_l.use_deform = True

    b_r = eb.new("arm.R")
    b_r.head = (-0.10, 0.0, 1.30)
    b_r.tail = (-0.25, 0.0, 1.30)
    b_r.parent = b_top
    b_r.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")

    vg_root = body.vertex_groups.new(name="root")
    vg_top = body.vertex_groups.new(name="spine")
    for v in body.data.vertices:
        t = min(1.0, max(0.0, (v.co.z - 0.6) / 0.5))
        if t < 1.0:
            vg_root.add([v.index], 1.0 - t, "REPLACE")
        if t > 0.0:
            vg_top.add([v.index], t, "REPLACE")

    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return root, body, arm


def main() -> None:
    out_dir = Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ".").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    checks: dict[str, bool] = {}
    details: dict[str, object] = {}

    # 1. Clean character must PASS all G1-G6 checks with 0 blockers
    _, body, arm = _make_clean_character()
    rep_clean = art_lint.lint_scene(stage="all", route="lowpoly", root="CHARACTER", target_height=1.7)
    checks["clean_character_zero_blockers"] = rep_clean["counts"]["blockers"] == 0 and rep_clean["verdict"] == "PASS"
    details["clean"] = {"verdict": rep_clean["verdict"], "counts": rep_clean["counts"], "blockers": rep_clean["blockers"], "warnings": rep_clean["warnings"]}

    # Mild pose (15 deg bend) must pass pose deformation
    arm.pose.bones["spine"].rotation_mode = "XYZ"
    arm.pose.bones["spine"].rotation_euler = Euler((math.radians(15), 0, 0), "XYZ")
    pose_ok = art_lint.lint_pose_deformation("rig", ["body_retopo"])
    checks["clean_pose_passes"] = pose_ok["verdict"] == "PASS"
    details["pose_ok"] = pose_ok

    # Extreme collapse pose (scale bone to 0.05 -> crushes faces) must FAIL pose deformation
    arm.pose.bones["spine"].scale = (0.05, 0.05, 0.05)
    pose_bad = art_lint.lint_pose_deformation("rig", ["body_retopo"])
    checks["crushed_pose_fails"] = pose_bad["verdict"] == "FAIL" and pose_bad["meshes"]["body_retopo"]["collapsed_faces"] > 0
    details["pose_bad"] = pose_bad

    # 2. Sabotage geometry: cardboard depth, negative scale, non-manifold edge, n-gon, inside-out, self-intersection, debris
    _, bad_body, _ = _make_clean_character()
    bad_body.scale = (-1.0, 0.05, 1.0)  # negative scale + flat cardboard Y depth
    bm = bmesh.new()
    bm.from_mesh(bad_body.data)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    # Flip all normals inside-out
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    # Create an n-gon (5-sided face) + non-manifold edge + self-intersecting stabbing quad + tiny floating debris tri
    e0 = bm.edges[0]
    v_extra = bm.verts.new((0.0, 0.0, 0.85))
    bm.faces.new([e0.verts[0], e0.verts[1], v_extra])  # 3rd face on e0 -> non-manifold
    # 5-gon stabbing right through center of mesh -> n-gon + self-intersection
    p0 = bm.verts.new((-0.5, 0.0, 0.5))
    p1 = bm.verts.new((0.5, 0.0, 0.5))
    p2 = bm.verts.new((0.5, 0.0, 1.2))
    p3 = bm.verts.new((0.0, 0.0, 1.3))
    p4 = bm.verts.new((-0.5, 0.0, 1.2))
    bm.faces.new([p0, p1, p2, p3, p4])
    # Tiny floating debris triangle kept in Y=0 plane so cardboard Y flatness stays < 0.12
    d0 = bm.verts.new((0.4, 0.0, 0.9))
    d1 = bm.verts.new((0.41, 0.0, 0.9))
    d2 = bm.verts.new((0.4, 0.005, 0.91))
    bm.faces.new([d0, d1, d2])
    bm.to_mesh(bad_body.data)
    bm.free()

    rep_geo = art_lint.lint_scene(stage="retopo", route="sculpt", root="CHARACTER", target_height=1.7)
    geo_ids = {f["rule_id"] for f in rep_geo["blockers"]}
    checks["catches_geo_slop"] = {
        "scene.no_negative_scale",
        "scene.depth_to_width_ratio",
        "mesh.no_nonmanifold_edges",
        "mesh.no_ngons",
        "mesh.no_floating_debris",
        "mesh.self_intersections",
    }.issubset(geo_ids)
    details["geo_slop_blockers"] = sorted(geo_ids)

    # 2b. Inside-out closed shell must trigger mesh.consistent_normals BLOCKER
    _, flipped_body, _ = _make_clean_character()
    bm = bmesh.new()
    bm.from_mesh(flipped_body.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(flipped_body.data)
    bm.free()
    rep_flip = art_lint.lint_scene(stage="retopo", route="sculpt", root="CHARACTER", target_height=1.7)
    checks["catches_inside_out_normals"] = any(f["rule_id"] == "mesh.consistent_normals" for f in rep_flip["blockers"])

    # 3. Sabotage UVs, PBR material color space & albedo, and Rig skin weights
    _, bad_uv_mat, bad_arm = _make_clean_character()
    bm = bmesh.new()
    bm.from_mesh(bad_uv_mat.data)
    uv_layer = bm.loops.layers.uv.active
    for f in bm.faces:
        # Clockwise (inverted) + stacked identical square + OOB > 1.2
        for lp, uv in zip(f.loops, [(0.8, 0.8), (0.8, 1.3), (1.3, 1.3), (1.3, 0.8)]):
            lp[uv_layer].uv = uv
    bm.to_mesh(bad_uv_mat.data)
    bm.free()

    # Material sabotage: set normal map to sRGB + set albedo to pure black soot
    bpy.data.images["body_normal"].colorspace_settings.name = "sRGB"
    bpy.data.images["body_albedo"].pixels.foreach_set([0.01, 0.01, 0.01, 1.0] * (256 * 256))

    # Rig sabotage: add 3 more deform bones so vertex 0 has 5 influences, clear vertex 1 weights (unweighted), unnormalize vertex 2
    bpy.context.view_layer.objects.active = bad_arm
    bpy.ops.object.mode_set(mode="EDIT")
    for k in range(3):
        b = bad_arm.data.edit_bones.new(f"extra_{k}")
        b.head = (0.0, 0.0, 0.2 + 0.1 * k)
        b.tail = (0.0, 0.0, 0.3 + 0.1 * k)
        b.parent = bad_arm.data.edit_bones["root"]
        b.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    for k in range(3):
        vg = bad_uv_mat.vertex_groups.new(name=f"extra_{k}")
        vg.add([0], 0.2, "REPLACE")
    bad_uv_mat.vertex_groups["root"].add([0], 0.2, "REPLACE")
    bad_uv_mat.vertex_groups["spine"].add([0], 0.2, "REPLACE")
    for vg in bad_uv_mat.vertex_groups:
        vg.remove([1])  # vertex 1 unweighted
    bad_uv_mat.vertex_groups["root"].add([2], 0.25, "REPLACE")
    bad_uv_mat.vertex_groups["spine"].remove([2])  # vertex 2 sum = 0.25 (unnormalized)

    rep_all = art_lint.lint_scene(stage="export", route="sculpt", root="CHARACTER", target_height=1.7)
    all_fail_ids = {f["rule_id"] for f in rep_all["blockers"] + rep_all["warnings"]}
    checks["catches_uv_mat_rig_slop"] = {
        "uv.in_bounds_01",
        "uv.no_inverted_faces",
        "uv.no_overlaps",
        "mat.colorspace_correct",
        "mat.pbr_albedo_range",
        "rig.no_unweighted_verts",
        "rig.max_influences",
        "rig.weights_normalized",
    }.issubset(all_fail_ids)
    details["uv_mat_rig_fails"] = sorted(all_fail_ids)

    summary = {"checks": checks, "all_passed": all(checks.values()), "details": details}
    (out_dir / "art_lint_check.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("ART_LINT_CHECK " + json.dumps({"checks": checks, "all_passed": summary["all_passed"]}))
    sys.exit(0 if summary["all_passed"] else 1)


if __name__ == "__main__":
    main()
