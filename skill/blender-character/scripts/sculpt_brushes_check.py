"""Run every Python helper block in references/sculpt-brushes-guide.md verbatim in headless Blender and check its output.

  blender --background --factory-startup --python skill/blender-character/scripts/sculpt_brushes_check.py -- .scratch/sculpt-brushes-check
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
MD = REFS / "sculpt-brushes-guide.md"


def block_with(needle: str) -> str:
    for code in re.findall(r"```python\n(.*?)```", MD.read_text(encoding="utf-8"), re.S):
        if needle in code:
            return code
    raise SystemExit(f"missing python block containing {needle!r} in {MD.name}")


def main() -> None:
    out_dir = Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ".").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)

    ns: dict = {}
    for needle in (
        "def silhouette_grab(",
        "def planar_scrape_fill(",
        "def tangential_slide_relax(",
        "def assign_anatomical_face_sets(",
        "def open_cuff_multires_setup(",
        "def cloth_tension_fan(",
    ):
        exec(compile(block_with(needle), f"{MD.name}:{needle}", "exec"), ns)

    checks: dict = {}
    counts: dict = {}

    # 1. Silhouette Grab vs Grab 2D on a sphere
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(0.0, 0.0, 1.0))
    sph = bpy.context.active_object
    sph.name = "SculptSphere"
    front_v = min(range(len(sph.data.vertices)), key=lambda i: sph.data.vertices[i].co.y)
    rim_v = max(range(len(sph.data.vertices)), key=lambda i: sph.data.vertices[i].co.x)
    x_front_before = sph.data.vertices[front_v].co.x
    x_rim_before = sph.data.vertices[rim_v].co.x
    moved_sil = ns["silhouette_grab"](sph, center_world=(0.65, -0.65, 1.0), delta_world=(0.15, 0.0, 0.0), radius=0.95)
    rim_gain = sph.data.vertices[rim_v].co.x - x_rim_before
    front_drift = abs(sph.data.vertices[front_v].co.x - x_front_before)

    back_v = max(range(len(sph.data.vertices)), key=lambda i: sph.data.vertices[i].co.y)
    z_front0, z_back0 = sph.data.vertices[front_v].co.z, sph.data.vertices[back_v].co.z
    moved_2d = ns["ortho_slab_grab"](sph, center_world=(0.0, 0.0, 1.0), delta_world=(0.0, 0.0, 0.12), radius=0.35, view="FRONT")
    dz_front = sph.data.vertices[front_v].co.z - z_front0
    dz_back = sph.data.vertices[back_v].co.z - z_back0
    checks["silhouette_and_ortho_slab_grab"] = (
        moved_sil > 20 and rim_gain > 0.02 and front_drift < 0.002 and moved_2d > 20 and abs(dz_front - dz_back) < 1e-4 and dz_front > 0.10
    )
    counts["silhouette_moved"] = moved_sil

    # 2. Planar Scrape/Fill/Plateau + Scrape Multiplane
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(3.0, 0.0, 1.0))
    sph2 = bpy.context.active_object
    r_before = max(v.co.length for v in sph2.data.vertices)
    n_scrape = ns["planar_scrape_fill"](sph2, center_world=(3.0, -1.0, 1.0), radius=0.45, strength=0.85, mode="scrape")
    front_y_after = min(v.co.y for v in sph2.data.vertices)
    n_plat = ns["planar_scrape_fill"](sph2, center_world=(3.0, 1.0, 1.0), radius=0.35, strength=0.8, mode="plateau", plane_offset=0.06)
    back_y_after = max(v.co.y for v in sph2.data.vertices)
    n_mp = ns["multiplane_scrape"](sph2, path_world=[(2.7, 0.0, 1.95), (3.0, 0.0, 2.0), (3.3, 0.0, 1.95)], radius=0.35, strength=0.7)
    checks["planar_and_multiplane_scrape"] = (
        n_scrape > 15 and front_y_after > -0.995 and n_plat > 10 and back_y_after > r_before + 0.02 and n_mp > 10
    )

    # 3. Ridge-preserving tangential slide relax
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=16, y_segments=16, size=0.5)
    for v in bm.verts:
        # Sharp roof ridge at x=0 with bunched uneven y spacing on interior
        v.co.z = 0.35 - 0.7 * abs(v.co.x)
        if abs(v.co.y) < 0.45 and abs(v.co.x) > 1e-4:
            v.co.y *= 0.65
    me_roof = bpy.data.meshes.new("RoofRidge")
    bm.to_mesh(me_roof); bm.free()
    roof = bpy.data.objects.new("RoofRidge", me_roof)
    bpy.context.scene.collection.objects.link(roof)
    crest_idx = [i for i, v in enumerate(roof.data.vertices) if abs(v.co.x) < 1e-5]
    crest_z0 = float(np.mean([roof.data.vertices[i].co.z for i in crest_idx]))
    ns["tangential_slide_relax"](roof, iterations=6, factor=0.5, crease_angle_deg=25.0)
    crest_z1 = float(np.mean([roof.data.vertices[i].co.z for i in crest_idx]))
    checks["tangential_relax_preserves_ridge"] = abs(crest_z1 - crest_z0) < 1e-4
    counts["ridge_drift_m"] = round(abs(crest_z1 - crest_z0), 7)

    # 4. Anatomical Face Sets + Pose bend
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.1, depth=1.0, location=(-3.0, 0.0, 0.5))
    tent = bpy.context.active_object
    # Add loop cuts via subdivide
    bm = bmesh.new(); bm.from_mesh(tent.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1], cuts=8, use_grid_fill=True)
    bm.to_mesh(tent.data); bm.free()
    fs_counts = ns["assign_anatomical_face_sets"](tent, [(2, lambda p: p.z > 0.55)])
    moved_pose = ns["face_set_pose_bend"](tent, face_set_id=2, pivot_world=(-3.0, 0.0, 0.55), axis_world=(0.0, 1.0, 0.0), angle_rad=0.55)
    top_x = max((tent.matrix_world @ v.co).x for v in tent.data.vertices if v.co.z > 0.4)
    base_x_max = max(abs((tent.matrix_world @ v.co).x + 3.0) for v in tent.data.vertices if v.co.z < -0.2)
    checks["face_sets_and_pose_bend"] = 2 in fs_counts and moved_pose > 15 and (top_x + 3.0) > 0.18 and base_x_max < 0.105

    # 5. Open-rim Multires cuff + Boundary bend & twist
    cuff = ns["open_cuff_multires_setup"]("TestCuff", radius=0.12, length=0.36, segs=24, rings=10, levels=2)
    bm_c = bmesh.new(); bm_c.from_mesh(cuff.data)
    open_rim_edges = sum(e.is_boundary for e in bm_c.edges)
    bm_c.free()
    moved_bend = ns["boundary_cuff_deform"](cuff, rim="top", reach=0.16, amount=0.03, mode="bend")
    moved_twist = ns["boundary_cuff_deform"](cuff, rim="bottom", reach=0.16, amount=0.04, mode="twist")
    dg = bpy.context.evaluated_depsgraph_get()
    eval_cuff = cuff.evaluated_get(dg).to_mesh()
    eval_faces = len(eval_cuff.polygons)
    cuff.evaluated_get(dg).to_mesh_clear()
    checks["open_cuff_multires_and_boundary"] = open_rim_edges == 48 and moved_bend > 24 and moved_twist > 24 and eval_faces == 24 * 10 * (4 ** 2)
    counts["cuff_multires_faces"] = eval_faces

    # 6. Cloth tension fan, pinch seam, and tufted button dimple
    bm_cl = bmesh.new()
    bmesh.ops.create_grid(bm_cl, x_segments=48, y_segments=48, size=0.5)
    me_cl = bpy.data.meshes.new("ClothPanel"); bm_cl.to_mesh(me_cl); bm_cl.free()
    panel = bpy.data.objects.new("ClothPanel", me_cl)
    bpy.context.scene.collection.objects.link(panel)
    n_fan = ns["cloth_tension_fan"](panel, anchor_world=(-0.2, 0.0, 0.0), pull_world=(0.04, 0.0, 0.0), radius=0.22)
    n_seam = ns["cloth_pinch_seam"](panel, path_world=[(0.05, -0.3, 0.0), (0.08, 0.0, 0.0), (0.05, 0.3, 0.0)], radius=0.07)
    n_tuft = ns["tufted_button_dimple"](panel, center_world=(0.28, 0.0, 0.0), radius=0.12)
    zs = np.array([v.co.z for v in panel.data.vertices])
    checks["cloth_fan_seam_and_tuft"] = n_fan > 20 and n_seam > 20 and n_tuft > 20 and float(zs.max()) > 0.004 and float(zs.min()) < -0.002

    report = {"checks": checks, "all_passed": all(checks.values()), "counts": counts}
    (out_dir / "sculpt_brushes_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("SCULPT_BRUSHES_CHECK", json.dumps(report))
    sys.exit(0 if report["all_passed"] else 1)


if __name__ == "__main__":
    main()
