"""Run every Python helper block in references/body-cage-topology.md verbatim in headless Blender and check its output.

  blender --background --factory-startup --python skill/blender-character/scripts/body_cage_check.py -- .scratch/body-cage-check

Builds the female table end to end and the male table through the apply and limbs. Writes body_cage_check.json,
body_cage.blend and front/side Workbench renders of both bodies into the output folder.
"""
import json
import math
import random
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

MD = Path(__file__).resolve().parent.parent / "references" / "body-cage-topology.md"


def block_with(needle: str) -> str:
    for code in re.findall(r"```python\n(.*?)```", MD.read_text(encoding="utf-8"), re.S):
        if needle in code:
            return code
    raise SystemExit(f"missing python block containing {needle!r} in {MD.name}")


def render(out_dir: Path, name: str, rot, center=(0.0, 0.0, 0.9), width=2.0) -> None:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.render.resolution_x, sc.render.resolution_y = int(450 * width), 900
    cam = bpy.data.objects.get("CheckCam") or bpy.data.objects.new("CheckCam", bpy.data.cameras.new("CheckCam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", max(width, 2.0)
    cam.rotation_euler = rot
    cam.location = Vector(center) + (cam.rotation_euler.to_matrix() @ Vector((0, 0, 1))) * 5
    sc.camera = cam
    sc.render.filepath = str(out_dir / name)
    bpy.ops.render.render(write_still=True)


def main() -> None:
    out_dir = Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ".").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)

    ns: dict = {}
    for needle in ("def body_cage(", "def body_limbs(", "def relax_region("):
        exec(compile(block_with(needle), f"{MD.name}:{needle}", "exec"), ns)

    H = 1.7
    checks, counts = {}, {}
    rng = random.Random(7)

    # 0. Male table, no breast step: same cage rules, apply once, 12/16 rings, thicker limbs, no seam 6-poles
    male = ns["body_cage"](name="BodyMale", H=1.8, rings=ns["RINGS_MALE"], breasts=False, neck_r=.037)
    m_tris = sum(len(p.vertices) == 3 for p in male.data.polygons)
    rep_m = ns["topology_report"](male)
    ns["apply_stack_and_remirror"](male)
    bm = bmesh.new()
    bm.from_mesh(male.data)
    m_loops = [l for l, c in ns["open_loops"](bm) if c]
    m_rings = sorted(len(l) for l in m_loops)
    leg_c = min((np.array(sum((v.co for v in l), Vector()) / len(l)) for l in m_loops), key=lambda c: c[2])
    bm.free()
    ns["body_limbs"](male, H=1.8, limb_scale=1.12)
    rep_ml = ns["topology_report"](male)
    counts["male"] = {"cage_evaluated_verts": rep_m["verts"], "limbs_evaluated_verts": rep_ml["verts"],
                      "bounds_x_m": round(max(v.co.x for v in male.data.vertices), 3)}
    checks["male_table_same_rules"] = (
        m_tris == 1 and rep_m["ngons"] == 0 and rep_m["non_manifold"] == 0 and rep_m["poles_6plus"] == []
        and m_rings == [12, 16] and rep_ml["ngons"] == 0 and rep_ml["non_manifold"] == 0 and rep_ml["tris"] == 0
    )
    # 0b. Measuring an existing body: a known cage read back exactly, a culled band filled in, a limb profile
    probe = ns["body_cage"](name="Probe", H=1.8, rings=ns["RINGS_MALE"], breasts=False, neck_r=.037)
    probe.modifiers.remove(probe.modifiers["Subdivision"])
    zs = [r[0] for r in ns["RINGS_MALE"]]
    rows, filled = ns["ring_table_from_mesh"]([probe], 1.8, zs[:5])  # row 5 meets the arm stub's ring
    ring_err = max(abs(a - b) for r, s in zip(rows, ns["RINGS_MALE"][:5]) for a, b in zip(r[1:], s[1:]))
    bm = bmesh.new()
    bm.from_mesh(probe.data)
    lo, hi = zs[2] * 1.8, zs[3] * 1.8
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(lo - 1e-6 <= v.co.z <= hi + 1e-6 for v in f.verts)],
                     context="FACES")
    bm.to_mesh(probe.data)
    bm.free()
    zmid = (zs[2] + zs[3]) / 2
    rows2, filled2 = ns["ring_table_from_mesh"]([probe], 1.8, [zs[2], zmid, zs[3]])
    bpy.data.objects.remove(probe, do_unlink=True)
    ankle = np.array([.045, .004, .060]) * 1.8
    prof, pfill = ns["limb_profile_from_mesh"]([male], leg_c, ankle, [t for t, *_ in ns["LEG"]], 1.8)
    want = [(r[1] + r[2]) / 2 * 1.12 for r in ns["LEG"]]
    prof_err = max(abs((p[1] + p[2]) / 2 - w) / w for p, w in zip(prof, want))
    counts["measure"] = {"ring_err_H": ring_err, "first_filled": filled, "filled": filled2, "leg_filled": pfill,
                         "interp_err": abs(rows2[1][1] - (rows2[0][1] + rows2[2][1]) / 2),
                         "leg_radius_rel_err": round(prof_err, 4)}
    checks["measure_existing_body"] = (
        ring_err < 1e-3 and filled == [] and filled2 == [zmid]
        and abs(rows2[1][1] - (rows2[0][1] + rows2[2][1]) / 2) < 1e-6
        and pfill == [] and prof_err < 0.12
    )
    # 0a. Stage 4 & 7 topology edits on the male half-mesh (with Mirror): hip 5-pole cut, butt + knee + armpit loops
    ed_m = ns["apply_body_topology_edits"](male, H=1.8)
    rep_mt = ns["topology_report"](male)
    counts["male_topo_edits"] = {"summary": ed_m, "verts": rep_mt["verts"], "tris": rep_mt["tris"], "tri_z": rep_mt["tri_z"]}
    checks["stage4_7_topology_edits"] = (
        ed_m["armpit_loops"] == 1 and ed_m["knee_loops"] == 2 and ed_m["hip_cuts"] == 1 and ed_m["butt_sides"] == 1
        and rep_mt["ngons"] == 0 and rep_mt["non_manifold"] == 0 and rep_mt["poles_6plus"] == []
        and rep_mt["tris"] == 10 and all(0.20 * 1.8 < z < 0.60 * 1.8 for z in rep_mt["tri_z"])
    )
    # 0c. Step-down all-quad collar + bridge_matching_loops (48-vert dense hand cuff -> 12-vert male wrist)
    bm = bmesh.new()
    bm.from_mesh(male.data)
    m_wrist = max((l for l, c in ns["open_loops"](bm) if c), key=lambda l: sum(v.co.z for v in l))
    wc = sum((v.co for v in m_wrist), Vector()) / len(m_wrist)
    a_dir = Vector((math.cos(math.radians(45)), 0, -math.sin(math.radians(45))))
    u_dir = (Vector((0, 0, 1)) - a_dir * a_dir.z).normalized()
    w_dir = a_dir.cross(u_dir)
    cuff0 = [bm.verts.new(wc + a_dir * 0.032 + (u_dir * math.cos(2 * math.pi * i / 48) + w_dir * math.sin(2 * math.pi * i / 48)) * 0.022)
             for i in range(48)]
    cuff1 = [bm.verts.new(v.co + a_dir * 0.015) for v in cuff0]
    for i in range(48):
        bm.faces.new((cuff0[i], cuff0[(i + 1) % 48], cuff1[(i + 1) % 48], cuff1[i]))
    sd_info = ns["step_down_and_bridge"](bm, cuff0, m_wrist)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(male.data)
    bm.free()
    rep_msd = ns["topology_report"](male)
    counts["male_step_down"] = {"info": sd_info, "verts": rep_msd["verts"], "tris": rep_msd["tris"]}
    checks["step_down_and_bridge_collar"] = (
        sd_info["initial"] == 48 and sd_info["final"] == 12 and sd_info["bridged_faces"] == 12
        and rep_msd["ngons"] == 0 and rep_msd["non_manifold"] == 0 and rep_msd["poles_6plus"] == []
        and rep_msd["tris"] == rep_mt["tris"]  # 0 triangles added by the 48->12 collar
    )

    male.location.x = 1.4  # beside the female body in the front render

    # 1. Cage: one half, quads + the one crotch triangle, unapplied Mirror (clip) + Subdivision 1/2
    ob = ns["body_cage"](H=H)
    half = ob.data
    n_tri = sum(len(p.vertices) == 3 for p in half.polygons)
    rep_cage = ns["topology_report"](ob)
    mods = [(m.type, getattr(m, "use_clip", None), getattr(m, "levels", None)) for m in ob.modifiers]
    counts["cage_half"] = {"verts": len(half.vertices), "faces": len(half.polygons), "tris": n_tri}
    counts["cage_evaluated"] = {k: rep_cage[k] for k in ("verts", "faces")}
    checks["cage_quads_one_tri_mirror_subdiv"] = (
        n_tri == 1
        and all(len(p.vertices) in (3, 4) for p in half.polygons)
        and min(v.co.x for v in half.vertices) > -1e-9
        and mods == [("MIRROR", True, None), ("SUBSURF", None, 1)]
        and rep_cage["ngons"] == 0 and rep_cage["non_manifold"] == 0 and rep_cage["tris"] == 0
    )

    # 2. Apply once + re-mirror: evaluated mesh unchanged, half mesh with open rings arm 12 / leg 16 / neck chain
    ns["apply_stack_and_remirror"](ob)
    rep_app = ns["topology_report"](ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    loops = ns["open_loops"](bm)
    ring_sizes = sorted(len(l) for l, closed in loops if closed)
    open_chains = [len(l) for l, closed in loops if not closed]
    bm.free()
    counts["applied_evaluated"] = {k: rep_app[k] for k in ("verts", "faces")}
    counts["applied_half_verts"] = len(ob.data.vertices)
    counts["open_rings"] = {"closed": ring_sizes, "open_chains": open_chains}
    checks["apply_once_keeps_mesh_and_rings_12_16"] = (
        rep_app["verts"] == rep_cage["verts"] and rep_app["faces"] == rep_cage["faces"]
        and [m.type for m in ob.modifiers] == ["MIRROR"]
        and ring_sizes == [12, 16] and open_chains == [9]
    )

    # 3. Limbs: one ring per contour on the 16-vert leg and the 12-vert arm
    ns["body_limbs"](ob, H=H)
    rep_limbs = ns["topology_report"](ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    loops = ns["open_loops"](bm)
    closed = sorted((l for l, c in loops if c), key=lambda l: sum(v.co.z for v in l))
    ankle, wrist = closed[0], closed[-1]
    counts["limbs_evaluated"] = {k: rep_limbs[k] for k in ("verts", "faces")}
    checks["limbs_extruded_quads"] = (
        len(ankle) == 16 and len(wrist) == 12
        and abs(sum(v.co.z for v in ankle) / 16 - 0.06 * H) < 0.02
        and rep_limbs["verts"] == rep_app["verts"] + 2 * (16 * len(ns["LEG"]) + 12 * len(ns["ARM"]))
        and rep_limbs["ngons"] == 0 and rep_limbs["non_manifold"] == 0 and rep_limbs["tris"] == 0
    )

    # 4. Relax an isolated knee region after jitter: back toward the clean surface, border untouched
    knee = [v for v in bm.verts if 0.23 * H < v.co.z < 0.32 * H and v.co.x > 0.02]
    clean = {v: v.co.copy() for v in knee}
    inner = [v for v in knee if all(e.other_vert(v) in clean for e in v.link_edges)]
    for v in inner:
        v.co += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.012
    err_jitter = float(np.mean([(v.co - clean[v]).length for v in inner]))
    moved = ns["relax_region"](bm, knee, iterations=20)
    err_relaxed = float(np.mean([(v.co - clean[v]).length for v in inner]))
    border_still = all((v.co - clean[v]).length < 1e-9 for v in knee if v not in inner)
    counts["relax"] = {"movable": moved, "mean_err_jitter_m": round(err_jitter, 5), "mean_err_relaxed_m": round(err_relaxed, 5)}
    checks["relax_region_recovers_pins_border"] = moved == len(inner) > 0 and err_relaxed < 0.6 * err_jitter and border_still

    # 5. Flatten and circle a wavy ankle ring
    for v in ankle:
        v.co.z += rng.uniform(-0.01, 0.01)
    before = ns["flatten_loop"](ankle)
    co = np.array([v.co[:] for v in ankle])
    planar = float(np.abs((co - co.mean(0)) @ np.linalg.svd(co - co.mean(0))[2][2]).max())
    r = ns["circle_loop"](ankle)
    co = np.array([v.co[:] for v in ankle])
    spread = float(np.linalg.norm(co - co.mean(0), axis=1).std())
    gaps = np.linalg.norm(co - np.roll(co, 1, axis=0), axis=1)
    checks["flatten_and_circle_loop"] = before > 0.005 and planar < 1e-6 and spread < 1e-6 and gaps.std() < 1e-6 and r > 0

    # 6. Pelvic tilt: rotate the upper half -3 deg about X with Linear Connected falloff
    waist = Vector((0, 0, 0.61 * H))
    upper = [v for v in bm.verts if v.co.z >= waist.z]
    snap = {v: v.co.copy() for v in bm.verts}
    R = Matrix.Rotation(math.radians(-3), 4, "X")
    n_fall = ns["proportional_transform"](bm, upper, R, waist, size=0.32, falloff="LINEAR")
    sel_err = max((v.co - (R @ (snap[v] - waist) + waist)).length for v in upper)
    far_move = max((v.co - snap[v]).length for v in bm.verts if snap[v].z < waist.z - 0.4)
    seam_x = max(abs(v.co.x) for v in bm.verts if abs(snap[v].x) < 1e-9)
    part = [(v.co - snap[v]).length for v in bm.verts if v not in set(upper) and (v.co - snap[v]).length > 1e-9]
    counts["pelvic_tilt"] = {"falloff_verts": n_fall, "max_selected_err_m": sel_err}
    checks["proportional_tilt"] = n_fall > 0 and sel_err < 1e-5 and far_move == 0.0 and seam_x == 0.0 and len(part) == n_fall

    # 7. Bridge: mismatched rings refused, matching 12-vert wrist bridged to a placeholder mitten
    try:
        ns["bridge_matching_loops"](bm, wrist, wrist[:-1])
        refused = False
    except ValueError:
        refused = True
    arm_dir = Vector((math.cos(math.radians(45)), 0, -math.sin(math.radians(45))))
    bridged = ns["placeholder_mitten"](bm, wrist, arm_dir, H=H)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    rep_final = ns["topology_report"](ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    left = sorted(len(l) for l, c in ns["open_loops"](bm))
    bm.free()
    counts["final"] = {k: rep_final[k] for k in ("verts", "faces", "tris", "poles_3", "poles_5", "poles_6plus")}
    checks["bridge_matching_loops"] = (
        refused and len(bridged) == 12 and left == [9, 16]
        and rep_final["ngons"] == 0 and rep_final["non_manifold"] == 0
        and rep_final["tris"] == 2 * 12 and all(z > 0.4 * H for z in rep_final["tri_z"])  # only the mitten fans
    )

    bpy.ops.object.select_all(action="DESELECT")
    render(out_dir, "body_cage_front.png", (math.radians(90), 0, 0), center=(0.7, 0.0, 0.9), width=3.4)
    male.hide_render = True
    render(out_dir, "body_cage_side.png", (math.radians(90), 0, math.radians(90)))
    male.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / "body_cage.blend"))

    report = {"checks": checks, "all_passed": all(checks.values()), "counts": counts}
    (out_dir / "body_cage_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("BODY_CAGE_CHECK", json.dumps(report))
    sys.exit(0 if report["all_passed"] else 1)


if __name__ == "__main__":
    main()
