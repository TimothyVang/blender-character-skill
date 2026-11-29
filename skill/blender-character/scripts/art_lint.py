"""Deterministic 3D Art & Anti-Slop Linter (Gates G1-G6) for Blender 4.2-4.5+.

Pure bpy + bmesh + mathutils + numpy (zero external packages). Pure-Python scoring and 2D UV/PBR
math helpers can be imported without Blender for fast unit testing.

CLI (headless Blender):
  blender --background FILE.blend --python skill/blender-character/scripts/art_lint.py -- \
      --stage clay|retopo|uv|shading|rig|export|all \
      --route sculpt|lowpoly|anime_vrm|body_cage|creature|speed_sculpt \
      [--root CHARACTER] [--objects ObjA,ObjB] [--target-height 1.7] [--udim] [--asymmetric] [--out report.json]

Live Blender (via blender-live exec_python):
  import sys; sys.path.insert(0, "skill/blender-character/scripts")
  import art_lint
  result = art_lint.lint_scene(stage="retopo", route="sculpt", root="CHARACTER")
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

try:
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    HAS_BPY = True
except ImportError:  # pragma: no cover - pure Python unit-test import
    bmesh = None
    bpy = None
    Vector = None
    BVHTree = None
    KDTree = None
    HAS_BPY = False

STAGES = ("blockout", "clay", "retopo", "uv", "shading", "rig", "export", "all")
ROUTES = ("sculpt", "lowpoly", "anime_vrm", "body_cage", "creature", "speed_sculpt")

TEMP_NAME_RE = re.compile(
    r"(^BLOCKOUT_PROXY$|^BLKC_|_TMP$|_old$|^body_pose_fix$|^body_quadriflow$|^HAIR_OUTLINE_PROXY$|^hair_proxy_tubes$|_rig_helper$|_blockout$)",
    re.I,
)
DEFAULT_NAME_RE = re.compile(r"^(Cube|Sphere|Cylinder|Cone|Plane|Icosphere|Torus|Circle|Grid|Mesh)(\.\d+)?$")
TRAILING_NUM_RE = re.compile(r"\.\d{3}$")

DATA_SOCKETS = frozenset({
    "Roughness",
    "Metallic",
    "Specular IOR Level",
    "Specular",
    "Normal",
    "Height",
    "Displacement",
    "Alpha",
    "Coat Weight",
    "Coat Roughness",
    "Sheen Roughness",
    "Subsurface Scale",
    "Ambient Occlusion",
    "Transmission Weight",
})
COLOR_SOCKETS = frozenset({
    "Base Color",
    "Color",
    "Emission Color",
    "Emission",
    "Subsurface Color",
    "Coat Tint",
    "Sheen Tint",
})


def stage_domains(stage: str) -> set[str]:
    """Which gate domains apply at a given pipeline stage."""
    if stage not in STAGES:
        raise ValueError(f"Unknown stage {stage!r}; expected one of {STAGES}")
    if stage == "all":
        return {"scene", "mesh", "uv", "mat", "rig"}
    order = {
        "blockout": {"scene", "mesh"},
        "clay": {"scene", "mesh"},
        "retopo": {"scene", "mesh"},
        "uv": {"scene", "mesh", "uv"},
        "shading": {"scene", "mesh", "uv", "mat"},
        "rig": {"scene", "mesh", "uv", "mat", "rig"},
        "export": {"scene", "mesh", "uv", "mat", "rig"},
    }
    return order[stage]


def build_verdict(findings: list[dict[str, Any]], *, stage: str, route: str, objects: list[str]) -> dict[str, Any]:
    """Assemble deterministic verdict JSON from raw rule findings."""
    blockers = [f for f in findings if f["severity"] == "BLOCKER" and f["status"] == "FAIL"]
    warnings = [f for f in findings if f["severity"] == "WARNING" and f["status"] == "FAIL"]
    passed = [f for f in findings if f["status"] == "PASS"]
    skipped = [f for f in findings if f["status"] == "SKIPPED"]

    verdict = "FAIL" if blockers else ("WARN" if warnings else "PASS")
    return {
        "gate": "ART_LINT_G1_G6",
        "stage": stage,
        "route": route,
        "verdict": verdict,
        "objects_checked": objects,
        "counts": {
            "total": len(findings),
            "passed": len(passed),
            "blockers": len(blockers),
            "warnings": len(warnings),
            "skipped": len(skipped),
        },
        "blockers": blockers,
        "warnings": warnings,
        "skipped": skipped,
        "checks": findings,
    }


def _cross2(o: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    return float((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]))


def _point_in_tri_2d(p: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray, eps: float = 1e-7) -> bool:
    d1 = _cross2(a, b, p)
    d2 = _cross2(b, c, p)
    d3 = _cross2(c, a, p)
    has_neg = (d1 < -eps) or (d2 < -eps) or (d3 < -eps)
    has_pos = (d1 > eps) or (d2 > eps) or (d3 > eps)
    if has_neg and has_pos:
        return False
    return (abs(d1) > eps) and (abs(d2) > eps) and (abs(d3) > eps)


def _segments_strictly_intersect_2d(
    p1: np.ndarray, p2: np.ndarray, q1: np.ndarray, q2: np.ndarray, eps: float = 1e-7
) -> bool:
    o1 = _cross2(p1, p2, q1)
    o2 = _cross2(p1, p2, q2)
    o3 = _cross2(q1, q2, p1)
    o4 = _cross2(q1, q2, p2)
    return (o1 * o2 < -eps * eps) and (o3 * o4 < -eps * eps)


def _tris_strictly_overlap_2d(t1: np.ndarray, t2: np.ndarray, eps: float = 1e-6) -> bool:
    """True if two 2D triangles share strictly positive interior area (ignores shared edges/vertices)."""
    # AABB reject
    if (
        t1[:, 0].max() <= t2[:, 0].min() + eps
        or t2[:, 0].max() <= t1[:, 0].min() + eps
        or t1[:, 1].max() <= t2[:, 1].min() + eps
        or t2[:, 1].max() <= t1[:, 1].min() + eps
    ):
        return False
    # Check strictly crossing edges
    for i in range(3):
        a1, a2 = t1[i], t1[(i + 1) % 3]
        for j in range(3):
            b1, b2 = t2[j], t2[(j + 1) % 3]
            if _segments_strictly_intersect_2d(a1, a2, b1, b2, eps=eps):
                return True
    # Check interior point containment (handles one triangle inside another or identical overlapped triangles)
    c1 = t1.mean(axis=0)
    c2 = t2.mean(axis=0)
    if _point_in_tri_2d(c1, t2[0], t2[1], t2[2], eps=eps) or _point_in_tri_2d(c2, t1[0], t1[1], t1[2], eps=eps):
        return True
    for i in range(3):
        if _point_in_tri_2d(t1[i], t2[0], t2[1], t2[2], eps=eps):
            return True
        if _point_in_tri_2d(t2[i], t1[0], t1[1], t1[2], eps=eps):
            return True
    return False


def detect_uv_overlaps_2d(
    uv_tris: np.ndarray,
    face_ids: np.ndarray | None = None,
    *,
    grid_res: int = 32,
    max_tris: int = 30000,
    max_pairs: int = 500,
) -> dict[str, Any]:
    """Spatial-hashed exact 2D UV triangle overlap detector (pure numpy, ignores same-face sub-tris).

    uv_tris: shape (N, 3, 2) float64.
    """
    n = len(uv_tris)
    if n == 0:
        return {"checked": True, "overlap_pairs": 0, "overlapping_faces": 0}
    if n > max_tris:
        return {"checked": False, "reason": f"mesh has {n} UV triangles (> {max_tris} fast cap)", "overlap_pairs": 0}

    mins = uv_tris.min(axis=1)
    maxs = uv_tris.max(axis=1)
    gmin = mins.min(axis=0)
    gmax = maxs.max(axis=0)
    span = np.maximum(gmax - gmin, 1e-6)

    cells: dict[tuple[int, int], list[int]] = defaultdict(list)
    for idx in range(n):
        c0 = np.clip(((mins[idx] - gmin) / span * grid_res).astype(int), 0, grid_res - 1)
        c1 = np.clip(((maxs[idx] - gmin) / span * grid_res).astype(int), 0, grid_res - 1)
        for gx in range(int(c0[0]), int(c1[0]) + 1):
            for gy in range(int(c0[1]), int(c1[1]) + 1):
                cells[(gx, gy)].append(idx)

    tested: set[tuple[int, int]] = set()
    overlaps = 0
    bad_faces: set[int] = set()
    for bucket in cells.values():
        m = len(bucket)
        if m < 2 or m > 1024:
            continue
        for a_i in range(m):
            i = bucket[a_i]
            for b_i in range(a_i + 1, m):
                j = bucket[b_i]
                if face_ids is not None and face_ids[i] == face_ids[j]:
                    continue
                pair = (i, j) if i < j else (j, i)
                if pair in tested:
                    continue
                tested.add(pair)
                if _tris_strictly_overlap_2d(uv_tris[i], uv_tris[j]):
                    overlaps += 1
                    bad_faces.add(int(face_ids[i]) if face_ids is not None else i)
                    bad_faces.add(int(face_ids[j]) if face_ids is not None else j)
                    if overlaps >= max_pairs:
                        return {
                            "checked": True,
                            "overlap_pairs": overlaps,
                            "overlapping_faces": len(bad_faces),
                            "capped": True,
                        }
    return {
        "checked": True,
        "overlap_pairs": overlaps,
        "overlapping_faces": len(bad_faces),
        "capped": False,
    }


def check_pbr_albedo_array(
    srgb_01: np.ndarray,
    *,
    is_metallic: bool = False,
    dark_floor_srgb: int = 30,
    bright_ceil_srgb: int = 243,
    metal_floor_srgb: int = 180,
) -> dict[str, Any]:
    """Validate PBR albedo luminance values (pure numpy, input sRGB in [0, 1] shape (..., 3)).

    Based on Unity / Adobe Substance PBR material validation ranges:
    - Dielectrics: [30..243] sRGB hard floor/ceiling (strict studio target 50..243).
    - Metals: >= 180 sRGB (strict 186..255).
    """
    arr = np.asarray(srgb_01, dtype=np.float64).reshape(-1, 3)
    if len(arr) == 0:
        return {"too_dark_pct": 0.0, "too_bright_pct": 0.0, "p05_srgb": 0.0, "p95_srgb": 0.0, "passed": True}
    s255 = np.clip(arr, 0.0, 1.0) * 255.0
    lum = 0.2126 * s255[:, 0] + 0.7152 * s255[:, 1] + 0.0722 * s255[:, 2]
    floor = metal_floor_srgb if is_metallic else dark_floor_srgb
    ceil = 255 if is_metallic else bright_ceil_srgb
    too_dark = float((lum < floor).mean()) * 100.0
    too_bright = float((lum > ceil).mean()) * 100.0
    return {
        "too_dark_pct": round(too_dark, 2),
        "too_bright_pct": round(too_bright, 2),
        "p05_srgb": round(float(np.percentile(lum, 5)), 1),
        "p95_srgb": round(float(np.percentile(lum, 95)), 1),
        "range_srgb": [floor, ceil],
        "passed": (too_dark <= 5.0) and (too_bright <= 5.0),
    }


def pose_deformation_metrics(
    rest_areas: np.ndarray,
    posed_areas: np.ndarray,
    rest_edges: np.ndarray,
    posed_edges: np.ndarray,
    *,
    min_area_ratio: float = 0.25,
    max_area_ratio: float = 3.0,
    max_edge_stretch: float = 2.5,
    min_edge_ratio: float = 0.35,
) -> dict[str, Any]:
    """Pure-numpy face-area collapse/stretch and edge stretch/compression metrics."""
    ra = np.asarray(rest_areas, dtype=np.float64)
    pa = np.asarray(posed_areas, dtype=np.float64)
    valid_a = ra > 1e-10
    if valid_a.any():
        ar = pa[valid_a] / ra[valid_a]
        collapsed = int((ar < min_area_ratio).sum())
        stretched = int((ar > max_area_ratio).sum())
        min_ar = round(float(ar.min()), 4)
        max_ar = round(float(ar.max()), 4)
    else:
        collapsed = stretched = 0
        min_ar = max_ar = 1.0

    re_len = np.asarray(rest_edges, dtype=np.float64)
    pe_len = np.asarray(posed_edges, dtype=np.float64)
    valid_e = re_len > 1e-7
    if valid_e.any():
        er = pe_len[valid_e] / re_len[valid_e]
        e_stretch = int((er > max_edge_stretch).sum())
        e_compress = int((er < min_edge_ratio).sum())
        max_er = round(float(er.max()), 4)
        min_er = round(float(er.min()), 4)
    else:
        e_stretch = e_compress = 0
        max_er = min_er = 1.0

    return {
        "collapsed_faces": collapsed,
        "stretched_faces": stretched,
        "min_area_ratio": min_ar,
        "max_area_ratio": max_ar,
        "over_stretched_edges": e_stretch,
        "over_compressed_edges": e_compress,
        "min_edge_ratio": min_er,
        "max_edge_ratio": max_er,
        "passed": (collapsed == 0) and (stretched == 0),
    }


def _mirror_bone_name(name: str) -> str | None:
    for a, b in ((".L", ".R"), ("_L", "_R"), (".l", ".r"), ("_l", "_r"), ("Left", "Right"), ("left", "right")):
        if name.endswith(a):
            return name[: -len(a)] + b
        if name.endswith(b):
            return name[: -len(b)] + a
        if a in name and a in ("Left", "left"):
            return name.replace(a, b, 1)
        if b in name and b in ("Right", "right"):
            return name.replace(b, a, 1)
    return None


def _is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


# ---------------------------------------------------------------------------
# Blender-dependent checks
# ---------------------------------------------------------------------------
def _require_bpy() -> None:
    if not HAS_BPY:
        raise RuntimeError("This function requires Blender's Python environment (bpy).")


def _collect_target_objects(root: str | None, objects: list[str] | None) -> tuple[list[Any], Any | None]:
    """Return (mesh_objects, root_object) to lint."""
    if objects:
        meshes = [bpy.data.objects[n] for n in objects if n in bpy.data.objects and bpy.data.objects[n].type == "MESH"]
        return meshes, bpy.data.objects.get(root) if root else None

    root_obj = bpy.data.objects.get(root) if root else None
    if root_obj is not None:
        out = []

        def walk(o: Any) -> None:
            if o.type == "MESH" and not o.hide_viewport and not o.hide_render:
                out.append(o)
            for ch in o.children:
                walk(ch)

        walk(root_obj)
        return out, root_obj

    # Fallback: all visible renderable non-widget mesh objects in the scene
    meshes = [
        o for o in bpy.data.objects
        if o.type == "MESH"
        and not o.hide_viewport
        and not o.hide_render
        and not o.name.startswith("WGT-")
        and not o.name.startswith("REF_")
        and o.name.lower() not in ("backdrop", "floor", "ground")
    ]
    return meshes, None


def _world_bounds(meshes: list[Any]) -> tuple[np.ndarray, np.ndarray] | None:
    pts = []
    for o in meshes:
        if len(o.data.vertices) == 0:
            continue
        mw = o.matrix_world
        for corner in o.bound_box:
            w = mw @ Vector(corner)
            pts.append((w.x, w.y, w.z))
    if not pts:
        return None
    arr = np.asarray(pts, dtype=np.float64)
    return arr.min(axis=0), arr.max(axis=0)


def _lint_scene(
    meshes: list[Any],
    root_obj: Any | None,
    root_name: str | None,
    *,
    stage: str,
    route: str,
    target_height: float | None,
    add_finding: Any,
) -> float:
    """Run G1 (3D space sanity) + G2 (scene/transform hygiene) checks. Returns measured height H."""
    sc = bpy.context.scene

    # 1. Metric units
    unit_ok = (sc.unit_settings.system == "METRIC") and (abs(sc.unit_settings.scale_length - 1.0) <= 1e-4)
    add_finding(
        "scene.units_metric", "G2_SCENE_HYGIENE", "BLOCKER", "PASS" if unit_ok else "FAIL", "SCENE",
        {"system": sc.unit_settings.system, "scale_length": round(sc.unit_settings.scale_length, 5)},
        "METRIC, scale_length=1.0",
        "Set scene.unit_settings.system='METRIC' and scale_length=1.0.",
    )

    # 2. UI save hygiene (non-empty screens so opening the .blend shows a 3D Viewport)
    has_view3d = any(a.type == "VIEW_3D" for scr in bpy.data.screens for a in scr.areas)
    add_finding(
        "scene.ui_save_hygiene", "G2_SCENE_HYGIENE", "WARNING", "PASS" if has_view3d else "FAIL", "SCENE",
        {"screens": len(bpy.data.screens), "has_view3d": has_view3d},
        "at least one VIEW_3D area",
        "Do not save user files from read_factory_settings(use_empty=True); delete objects from a normal startup scene.",
    )

    # 3. Root hierarchy
    if root_name:
        has_root = root_obj is not None
        add_finding(
            "scene.root_present", "G2_SCENE_HYGIENE", "WARNING" if stage == "blockout" else "BLOCKER",
            "PASS" if has_root else "FAIL", root_name,
            {"exists": has_root, "mesh_children": len(meshes)},
            f"{root_name} empty with >= 1 mesh child",
            f"Create empty '{root_name}' at (0,0,0) and parent all character parts to it.",
        )

    # 4. World bounds: grounding, height, anti-cardboard depth/width ratio
    bounds = _world_bounds(meshes)
    measured_h = 1.7
    if bounds is not None:
        bmin, bmax = bounds
        size = bmax - bmin
        measured_h = float(size[2]) if size[2] > 1e-5 else 1.7
        z_min = float(bmin[2])
        grounded = abs(z_min) <= 0.03 * max(1.0, measured_h)
        add_finding(
            "scene.grounded_z0", "G1_3D_SPACE", "BLOCKER" if stage in ("clay", "retopo", "rig", "export", "all") else "WARNING",
            "PASS" if grounded else "FAIL", "SCENE",
            {"z_min_m": round(z_min, 4), "height_m": round(measured_h, 4)},
            "|z_min| <= 3% H",
            "Move the character so the soles of the feet rest cleanly on Z = 0.",
        )

        if target_height is not None:
            tol = 0.08 * target_height
            h_ok = abs(measured_h - target_height) <= tol
            add_finding(
                "scene.target_height", "G1_3D_SPACE", "BLOCKER" if stage in ("clay", "retopo", "export", "all") else "WARNING",
                "PASS" if h_ok else "FAIL", "SCENE",
                {"height_m": round(measured_h, 4), "target_m": target_height},
                f"{target_height:.2f} m +-8%",
                f"Scale CHARACTER uniformly to match real-world target height {target_height:.2f} m and apply scale.",
            )

        dw_ratio = float(size[1] / max(1e-6, size[0]))
        not_cardboard = dw_ratio >= 0.12
        add_finding(
            "scene.depth_to_width_ratio", "G1_3D_SPACE", "BLOCKER", "PASS" if not_cardboard else "FAIL", "SCENE",
            {"depth_y_m": round(float(size[1]), 4), "width_x_m": round(float(size[0]), 4), "depth_over_width": round(dw_ratio, 4)},
            "depth_y / width_x >= 0.12",
            "Model is flat/cardboard in Y depth; sculpt true 3D thickness verified in LEFT/RIGHT and 48-view clay pan.",
        )

    # 5. Per-object transforms, naming, and modifier stack
    strict_transform = stage in ("retopo", "uv", "shading", "rig", "export", "all")
    for o in meshes:
        sx, sy, sz = o.scale
        det = o.matrix_world.determinant()
        neg_scale = (det <= 0.0) or (sx < 0) or (sy < 0) or (sz < 0)
        non_uniform = (abs(sx - sy) > 1e-4) or (abs(sy - sz) > 1e-4) or (abs(sx - sz) > 1e-4)
        unapplied_scale = any(abs(s - 1.0) > 1e-4 for s in (sx, sy, sz))
        unapplied_rot = any(abs(r) > 1e-4 for r in o.rotation_euler)

        if neg_scale:
            add_finding(
                "scene.no_negative_scale", "G2_SCENE_HYGIENE", "BLOCKER", "FAIL", o.name,
                {"scale": [round(sx, 4), round(sy, 4), round(sz, 4)], "det": round(det, 5)},
                "det(matrix_world) > 0 and scale > 0",
                f"Apply scale on '{o.name}' and recalculate normals outside (Shift+N / bmesh.ops.recalc_face_normals).",
            )
        else:
            add_finding("scene.no_negative_scale", "G2_SCENE_HYGIENE", "BLOCKER", "PASS", o.name, {"det": round(det, 4)}, "> 0", "")

        scale_bad = non_uniform or (strict_transform and unapplied_scale)
        add_finding(
            "scene.transforms_applied", "G2_SCENE_HYGIENE",
            "BLOCKER" if (non_uniform or strict_transform) else "WARNING",
            "FAIL" if (scale_bad or (strict_transform and unapplied_rot)) else "PASS",
            o.name,
            {"scale": [round(sx, 4), round(sy, 4), round(sz, 4)], "rot": [round(r, 4) for r in o.rotation_euler]},
            "scale=(1,1,1), rot=(0,0,0)" if strict_transform else "uniform scale",
            f"Run bpy.ops.object.transform_apply(location=False, rotation=True, scale=True) on '{o.name}'.",
        )

        # Modifier hygiene at export/rig
        if stage == "export":
            disallowed = [m.name for m in o.modifiers if m.type not in ("ARMATURE",)]
            add_finding(
                "scene.modifier_hygiene", "G2_SCENE_HYGIENE", "BLOCKER",
                "FAIL" if disallowed else "PASS", o.name,
                {"unapplied_modifiers": disallowed}, "only ARMATURE allowed at export",
                f"Apply or remove modifiers {disallowed} on '{o.name}' before export.",
            )

        # Naming hygiene at retopo+
        if strict_transform:
            bad_name = bool(TEMP_NAME_RE.search(o.name) or DEFAULT_NAME_RE.match(o.name) or TRAILING_NUM_RE.search(o.name))
            add_finding(
                "scene.clean_naming", "G2_SCENE_HYGIENE", "WARNING",
                "FAIL" if bad_name else "PASS", o.name,
                {"name": o.name}, "no temp/default/.001 names",
                f"Rename or delete temporary/default object '{o.name}' to match stage naming conventions.",
            )

    return measured_h


def _lint_mesh(
    o: Any,
    *,
    stage: str,
    route: str,
    height_m: float,
    symmetric: bool,
    add_finding: Any,
) -> None:
    """Run G3 deterministic topology, normal winding, self-intersection & anti-slop checks on one mesh."""
    me = o.data
    n_verts = len(me.vertices)
    if n_verts == 0:
        add_finding(
            "mesh.non_empty", "G3_TOPOLOGY", "BLOCKER", "FAIL", o.name,
            {"verts": 0}, ">= 3 verts", f"Object '{o.name}' is an empty mesh; delete or rebuild it.",
        )
        return

    coords = np.empty(n_verts * 3, dtype=np.float32)
    me.vertices.foreach_get("co", coords)
    coords = coords.reshape(-1, 3)
    bad_nan = int((~np.isfinite(coords)).any(axis=1).sum())
    add_finding(
        "mesh.no_nan_inf", "G3_TOPOLOGY", "BLOCKER", "FAIL" if bad_nan else "PASS", o.name,
        {"nan_inf_verts": bad_nan}, "0", f"Remove or repair {bad_nan} NaN/Inf vertices in '{o.name}'.",
    )
    if bad_nan:
        return

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    try:
        n_faces = len(bm.faces)
        n_edges = len(bm.edges)

        loose_verts = sum(1 for v in bm.verts if len(v.link_edges) == 0)
        wire_edges = sum(1 for e in bm.edges if len(e.link_faces) == 0)
        non_manifold_edges = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        boundary_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        zero_edges = sum(1 for e in bm.edges if e.calc_length() < 1e-6)
        zero_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-10)

        # Lamina (duplicate vertex-set faces)
        face_keys: set[tuple[int, ...]] = set()
        lamina_faces = 0
        for f in bm.faces:
            key = tuple(sorted(v.index for v in f.verts))
            if key in face_keys:
                lamina_faces += 1
            else:
                face_keys.add(key)

        # Winding consistency across manifold interior edges
        inconsistent_winding = 0
        for e in bm.edges:
            if len(e.link_faces) == 2:
                l0, l1 = e.link_loops[0], e.link_loops[1]
                if l0.vert == l1.vert:
                    inconsistent_winding += 1

        # Outward signed volume for closed shells (boundary_edges == 0 and non_manifold_edges == 0)
        inside_out = False
        signed_vol = None
        if n_faces > 0 and boundary_edges == 0 and non_manifold_edges == 0:
            signed_vol = float(bm.calc_volume(signed=True))
            inside_out = signed_vol < -1e-9

        # Polygon classes, poles, quad aspect ratio, sliver angles
        tris = quads = ngons = 0
        bad_aspect_quads = 0
        sliver_faces = 0
        for f in bm.faces:
            nv = len(f.verts)
            if nv == 3:
                tris += 1
            elif nv == 4:
                quads += 1
                elens = [e.calc_length() for e in f.edges]
                mn = min(elens)
                if mn > 1e-8 and (max(elens) / mn) > 6.0:
                    bad_aspect_quads += 1
            else:
                ngons += 1
            # Corner angle check (sliver detection)
            for lp in f.loops:
                ang = lp.calc_angle()
                if ang < math.radians(5.0):
                    sliver_faces += 1
                    break

        poles_6plus = sum(1 for v in bm.verts if len(v.link_edges) >= 6 and not v.is_boundary)
        quad_ratio = round(quads / float(max(1, n_faces)), 4)
        sliver_pct = round(100.0 * sliver_faces / float(max(1, n_faces)), 3)
        aspect_pct = round(100.0 * bad_aspect_quads / float(max(1, quads)), 3) if quads else 0.0

        # Connected components & tiny floating debris (<0.5% face share when >=2 shells)
        visited = set()
        comp_sizes = []
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            visited.add(f.index)
            cnt = 0
            while stack:
                cur = stack.pop()
                cnt += 1
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            comp_sizes.append(cnt)
        floating_debris = 0
        if len(comp_sizes) >= 2:
            biggest = max(comp_sizes)
            floating_debris = sum(1 for c in comp_sizes if c < max(4, int(biggest * 0.005)))

        # Sharp dihedral spikes on smooth-shaded organic clay (>= 85 deg unmarked creases)
        sharp_spikes = 0
        if stage in ("clay", "retopo", "all") and route != "lowpoly" and n_edges <= 200000:
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.smooth:
                    ang = e.calc_face_angle(0.0)
                    if ang >= math.radians(85.0):
                        sharp_spikes += 1
        spike_pct = round(100.0 * sharp_spikes / float(max(1, n_edges)), 3)

        strict_topo = stage in ("retopo", "uv", "shading", "rig", "export", "all")
        add_finding(
            "mesh.no_nonmanifold_edges", "G3_TOPOLOGY", "BLOCKER",
            "FAIL" if non_manifold_edges else "PASS", o.name,
            {"non_manifold_edges": non_manifold_edges}, "0",
            f"Repair {non_manifold_edges} non-manifold edges on '{o.name}' (delete interior faces / merge duplicates).",
        )
        add_finding(
            "mesh.no_lamina_faces", "G3_TOPOLOGY", "BLOCKER",
            "FAIL" if lamina_faces else "PASS", o.name,
            {"lamina_faces": lamina_faces}, "0",
            f"Remove {lamina_faces} duplicate/lamina faces on '{o.name}' (Merge by Distance + Delete Doubles).",
        )
        add_finding(
            "mesh.consistent_normals", "G3_TOPOLOGY", "BLOCKER",
            "FAIL" if (inconsistent_winding or inside_out) else "PASS", o.name,
            {"inconsistent_edges": inconsistent_winding, "inside_out": inside_out, "signed_vol": round(signed_vol, 6) if signed_vol is not None else None},
            "0 inconsistent edges, outward volume > 0",
            f"Recalculate face normals outside on '{o.name}' (bmesh.ops.recalc_face_normals).",
        )
        add_finding(
            "mesh.no_zero_area_faces", "G3_TOPOLOGY", "BLOCKER" if strict_topo else "WARNING",
            "FAIL" if zero_faces else "PASS", o.name,
            {"zero_area_faces": zero_faces}, "0",
            f"Run bmesh.ops.dissolve_degenerate on '{o.name}' to remove {zero_faces} degenerate faces.",
        )
        add_finding(
            "mesh.no_zero_length_edges", "G3_TOPOLOGY", "BLOCKER" if strict_topo else "WARNING",
            "FAIL" if zero_edges else "PASS", o.name,
            {"zero_length_edges": zero_edges}, "0",
            f"Merge vertices by distance (1e-5 m) on '{o.name}' to remove {zero_edges} zero-length edges.",
        )
        add_finding(
            "mesh.no_loose_geometry", "G3_TOPOLOGY", "BLOCKER" if strict_topo else "WARNING",
            "FAIL" if (loose_verts or wire_edges) else "PASS", o.name,
            {"loose_verts": loose_verts, "wire_edges": wire_edges}, "0",
            f"Delete loose vertices ({loose_verts}) and wire edges ({wire_edges}) on '{o.name}'.",
        )
        add_finding(
            "mesh.no_floating_debris", "G3_TOPOLOGY", "WARNING" if stage == "blockout" else "BLOCKER",
            "FAIL" if floating_debris else "PASS", o.name,
            {"components": len(comp_sizes), "debris_shells": floating_debris}, "0 tiny debris shells",
            f"Separate by loose parts and delete {floating_debris} tiny disconnected polygon flecks on '{o.name}'.",
        )

        if strict_topo and route != "speed_sculpt":
            add_finding(
                "mesh.no_ngons", "G3_TOPOLOGY", "BLOCKER",
                "FAIL" if ngons else "PASS", o.name,
                {"ngons": ngons, "tris": tris, "quads": quads}, "0 n-gons",
                f"Triangulate or knife-cut {ngons} n-gons into quads on '{o.name}' before rigging/export.",
            )
            if route in ("retopo", "body_cage", "anime_vrm", "sculpt"):
                min_q = 0.70 if route == "body_cage" else 0.80
                q_sev = "BLOCKER" if (route == "body_cage" and quad_ratio < 0.70) else "WARNING"
                add_finding(
                    "mesh.quad_ratio", "G3_TOPOLOGY", q_sev,
                    "PASS" if quad_ratio >= min_q else "FAIL", o.name,
                    {"quad_ratio": quad_ratio, "quads": quads, "tris": tris, "ngons": ngons}, f">= {min_q}",
                    f"Clean triangulated patches on '{o.name}' so deforming topology stays predominantly quads.",
                )
            add_finding(
                "mesh.no_sliver_triangles", "G3_TOPOLOGY", "BLOCKER" if sliver_pct > 5.0 else "WARNING",
                "PASS" if sliver_pct <= 0.5 else "FAIL", o.name,
                {"sliver_faces": sliver_faces, "sliver_pct": sliver_pct}, "<= 0.5% faces with corner < 5 deg",
                f"Relax or collapse {sliver_faces} sliver faces (< 5 deg corners) on '{o.name}'.",
            )
            add_finding(
                "mesh.quad_aspect_ratio", "G3_TOPOLOGY", "WARNING",
                "PASS" if aspect_pct <= 2.0 else "FAIL", o.name,
                {"stretched_quads": bad_aspect_quads, "pct": aspect_pct}, "<= 2% quads with edge ratio > 6:1",
                f"Insert loops or relax stretched quads ({bad_aspect_quads}) on '{o.name}'.",
            )
            add_finding(
                "mesh.poles_6plus", "G3_TOPOLOGY", "WARNING",
                "PASS" if poles_6plus <= max(4, int(n_verts * 0.01)) else "FAIL", o.name,
                {"poles_6plus": poles_6plus}, "minimal 6+ poles, none on joints",
                f"Inspect {poles_6plus} high-valence (6+) poles on '{o.name}' and relocate away from bending joints.",
            )

        if stage in ("clay", "retopo", "all") and route != "lowpoly":
            add_finding(
                "mesh.organic_sharp_spikes", "G1_3D_SPACE", "WARNING",
                "PASS" if spike_pct <= 3.0 else "FAIL", o.name,
                {"sharp_smooth_edges": sharp_spikes, "pct": spike_pct}, "<= 3% smooth edges >= 85 deg",
                f"Smooth or Taubin-relax {sharp_spikes} abrupt crease/cardboard spikes on '{o.name}' (avoid narrow fit_outline).",
            )

        # Self-intersection via BVHTree (exclude face pairs sharing any vertex)
        if n_faces <= 60000:
            bm_tri = bm.copy()
            try:
                bmesh.ops.triangulate(bm_tri, faces=bm_tri.faces[:])
                bm_tri.faces.ensure_lookup_table()
                bvh = BVHTree.FromBMesh(bm_tri, epsilon=1e-6)
                raw_pairs = bvh.overlap(bvh)
                self_hits = 0
                seen_pairs: set[tuple[int, int]] = set()
                for i, j in raw_pairs:
                    if i >= j:
                        continue
                    pair = (i, j)
                    if pair in seen_pairs:
                        continue
                    seen_pairs.add(pair)
                    fi = bm_tri.faces[i]
                    fj = bm_tri.faces[j]
                    vi = {v.index for v in fi.verts}
                    if any(v.index in vi for v in fj.verts):
                        continue
                    self_hits += 1
                    if self_hits >= 500:
                        break
            finally:
                bm_tri.free()
            add_finding(
                "mesh.self_intersections", "G3_TOPOLOGY",
                "BLOCKER" if strict_topo else "WARNING",
                "FAIL" if self_hits else "PASS", o.name,
                {"self_intersecting_tri_pairs": self_hits}, "0",
                f"Unfold/relax {self_hits} self-intersecting triangle pairs on '{o.name}' (caused by crumpled folds or narrow fit_outline).",
            )
        else:
            add_finding(
                "mesh.self_intersections", "G3_TOPOLOGY", "INFO", "SKIPPED", o.name,
                {"faces": n_faces}, "<= 60000 faces fast cap",
                "Run self-intersection check on the retopologized mesh.",
            )

        # X-Symmetry check (for symmetric centered parts, skip .L/.R single-side parts)
        if symmetric and not re.search(r"(\.[LR]|_[lr])$", o.name):
            kd = KDTree(n_verts)
            for idx, v in enumerate(bm.verts):
                kd.insert(v.co, idx)
            kd.balance()
            step = max(1, n_verts // 4000)
            dists = []
            for idx in range(0, n_verts, step):
                co = bm.verts[idx].co
                mir = Vector((-co.x, co.y, co.z))
                _, _, d = kd.find(mir)
                dists.append(float(d))
            p95 = float(np.percentile(dists, 95)) if dists else 0.0
            sym_tol = 0.005 * max(0.5, height_m)
            add_finding(
                "mesh.symmetry_x", "G3_TOPOLOGY", "WARNING",
                "PASS" if p95 <= sym_tol else "FAIL", o.name,
                {"p95_m": round(p95, 5), "max_m": round(max(dists) if dists else 0.0, 5)},
                f"p95 <= {sym_tol:.4f} m (0.5% H)",
                f"Symmetrize '{o.name}' across X or pass --asymmetric if design is intentionally asymmetric.",
            )
    finally:
        bm.free()


def _lint_uv(o: Any, *, route: str, udim: bool, tex_res: int, add_finding: Any) -> None:
    """Run G4 deterministic UV & texel density checks on one mesh."""
    me = o.data
    if not me.uv_layers:
        add_finding(
            "uv.present", "G4_UV_TEXEL", "BLOCKER", "FAIL", o.name,
            {"uv_layers": 0}, ">= 1 UV layer",
            f"Unwrap '{o.name}' (Stage 07) before texturing or project_paint.",
        )
        return

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.active
    if uv_layer is None:
        bm.free()
        add_finding("uv.present", "G4_UV_TEXEL", "BLOCKER", "FAIL", o.name, {"active_uv": None}, "active UV layer", f"Activate a UV map on '{o.name}'.")
        return

    try:
        uv_tris_list = []
        face_ids_list = []
        zero_uv_faces = 0
        inverted_uv_faces = 0
        oob_verts = 0
        udim_cross_faces = 0
        world_areas = []
        uv_areas = []

        for f in bm.faces:
            uvs = [lp[uv_layer].uv.copy() for lp in f.loops]
            for uv in uvs:
                if not udim and (uv.x < -1e-4 or uv.x > 1.0001 or uv.y < -1e-4 or uv.y > 1.0001):
                    oob_verts += 1
            if udim:
                tiles = {(int(math.floor(uv.x + 1e-4)), int(math.floor(uv.y + 1e-4))) for uv in uvs}
                if len(tiles) > 1:
                    udim_cross_faces += 1

            # Fan-triangulate face in UV space
            f_uv_area = 0.0
            for k in range(1, len(uvs) - 1):
                a, b, c = uvs[0], uvs[k], uvs[k + 1]
                signed_a = 0.5 * ((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x))
                f_uv_area += signed_a
                uv_tris_list.append(((a.x, a.y), (b.x, b.y), (c.x, c.y)))
                face_ids_list.append(f.index)

            if abs(f_uv_area) < 1e-10:
                zero_uv_faces += 1
            elif f_uv_area < 0:
                inverted_uv_faces += 1
            world_areas.append(max(1e-12, f.calc_area()))
            uv_areas.append(abs(f_uv_area))

        n_faces = max(1, len(bm.faces))
        inv_pct = round(100.0 * inverted_uv_faces / n_faces, 2)
        total_uv_area = float(sum(uv_areas))
        total_world_area = float(sum(world_areas))

        # Stretch distortion ratio: normalized UV area / normalized 3D area
        wa = np.asarray(world_areas, dtype=np.float64)
        ua = np.asarray(uv_areas, dtype=np.float64)
        if total_uv_area > 1e-10 and total_world_area > 1e-10:
            ratios = (ua / total_uv_area) / np.maximum(wa / total_world_area, 1e-12)
            sym_stretch = np.maximum(ratios, 1.0 / np.maximum(ratios, 1e-6))
            stretch_p95 = round(float(np.percentile(sym_stretch, 95)), 2)
        else:
            stretch_p95 = 999.0

        # Texel density spread (px/m) across faces
        td = np.sqrt(np.maximum(ua, 1e-12) * (tex_res * tex_res) / np.maximum(wa, 1e-12))
        td_p10 = float(np.percentile(td, 10))
        td_p90 = float(np.percentile(td, 90))
        td_ratio = round(td_p90 / max(1e-6, td_p10), 2)

        add_finding(
            "uv.no_zero_area", "G4_UV_TEXEL", "BLOCKER",
            "FAIL" if zero_uv_faces else "PASS", o.name,
            {"zero_area_uv_faces": zero_uv_faces}, "0",
            f"Re-unwrap '{o.name}'; {zero_uv_faces} faces have collapsed (0,0) UVs.",
        )

        if udim:
            add_finding(
                "uv.udim_bounds", "G4_UV_TEXEL", "BLOCKER",
                "FAIL" if udim_cross_faces else "PASS", o.name,
                {"udim_crossing_faces": udim_cross_faces}, "0",
                f"Pack islands cleanly inside UDIM tiles on '{o.name}'; {udim_cross_faces} faces cross tile borders.",
            )
        else:
            add_finding(
                "uv.in_bounds_01", "G4_UV_TEXEL", "BLOCKER",
                "FAIL" if oob_verts else "PASS", o.name,
                {"out_of_bounds_loops": oob_verts}, "0 loops outside [0, 1]",
                f"Pack UVs inside [0, 1] on '{o.name}' (or pass --udim for multi-tile UDIM assets).",
            )

        add_finding(
            "uv.no_inverted_faces", "G4_UV_TEXEL",
            "BLOCKER" if inv_pct > 5.0 else "WARNING",
            "PASS" if inv_pct <= 1.0 else "FAIL", o.name,
            {"inverted_uv_faces": inverted_uv_faces, "pct": inv_pct}, "<= 1%",
            f"Flip inverted UV islands on '{o.name}' so tangent-space normal maps render correctly.",
        )

        # Overlap detection
        uv_arr = np.asarray(uv_tris_list, dtype=np.float64)
        fid_arr = np.asarray(face_ids_list, dtype=np.int32)
        ov = detect_uv_overlaps_2d(uv_arr, fid_arr)
        if ov["checked"]:
            ov_sev = "WARNING" if route == "lowpoly" else "BLOCKER"
            add_finding(
                "uv.no_overlaps", "G4_UV_TEXEL", ov_sev,
                "FAIL" if ov["overlap_pairs"] > 0 else "PASS", o.name,
                ov, "0 overlapping UV island pairs",
                f"Re-pack UV islands with margin >= 0.008 on '{o.name}' to remove {ov['overlap_pairs']} overlaps.",
            )
        else:
            add_finding("uv.no_overlaps", "G4_UV_TEXEL", "INFO", "SKIPPED", o.name, ov, "fast cap", "")

        add_finding(
            "uv.area_stretch", "G4_UV_TEXEL",
            "BLOCKER" if stretch_p95 > 10.0 else "WARNING",
            "PASS" if stretch_p95 <= 4.0 else "FAIL", o.name,
            {"stretch_p95": stretch_p95}, "<= 4.0",
            f"Add UV seams and unwrap with Minimum Stretch on '{o.name}' (current p95 stretch {stretch_p95}x).",
        )
        add_finding(
            "uv.coverage", "G4_UV_TEXEL", "WARNING",
            "PASS" if (udim or total_uv_area >= 0.45) else "FAIL", o.name,
            {"uv_area": round(total_uv_area, 4)}, ">= 0.45 tile coverage",
            f"Re-pack UV islands on '{o.name}' to use more of the texture tile (currently {total_uv_area*100:.1f}%).",
        )
        add_finding(
            "uv.texel_density_consistency", "G4_UV_TEXEL", "WARNING",
            "PASS" if td_ratio <= 4.0 else "FAIL", o.name,
            {"p10_px_per_m": round(td_p10, 1), "p90_px_per_m": round(td_p90, 1), "p90_over_p10": td_ratio},
            "p90/p10 <= 4.0",
            f"Run Average Islands Scale on '{o.name}' so texel density stays consistent across body/garment parts.",
        )
    finally:
        bm.free()


def _lint_materials(o: Any, *, route: str, add_finding: Any) -> None:
    """Run G5 deterministic material slots, texture files, color space & PBR albedo luminance checks."""
    slots = o.material_slots
    if len(slots) == 0:
        add_finding(
            "mat.assigned", "G5_PBR_MATERIAL", "BLOCKER", "FAIL", o.name,
            {"material_slots": 0}, ">= 1 material",
            f"Assign a material to '{o.name}' (Stage 09).",
        )
        return

    empty_slots = [i for i, s in enumerate(slots) if s.material is None]
    add_finding(
        "mat.no_missing_slots", "G5_PBR_MATERIAL", "BLOCKER",
        "FAIL" if empty_slots else "PASS", o.name,
        {"empty_slots": empty_slots, "total_slots": len(slots)}, "0 empty slots",
        f"Remove or populate empty material slots {empty_slots} on '{o.name}'.",
    )

    seen_mats = set()
    for s in slots:
        mat = s.material
        if mat is None or mat.name in seen_mats:
            continue
        seen_mats.add(mat.name)
        if not mat.use_nodes or mat.node_tree is None:
            continue
        nt = mat.node_tree
        is_unlit_or_projected = mat.name.startswith("PROJ_") or any(
            n.type == "EMISSION" and len(n.outputs) > 0
            and any(lk.to_node.type == "OUTPUT_MATERIAL" for lk in n.outputs[0].links)
            for n in nt.nodes
        )

        # Check all TEX_IMAGE nodes
        missing_imgs = []
        bad_pot = []
        bad_colorspace = []
        for n in nt.nodes:
            if n.type != "TEX_IMAGE":
                continue
            img = n.image
            if img is None:
                missing_imgs.append(n.name)
                continue
            w, h = img.size[0], img.size[1]
            if w == 0 or h == 0:
                missing_imgs.append(img.name)
                continue
            if not (_is_power_of_two(w) and _is_power_of_two(h)) or max(w, h) > 4096:
                bad_pot.append({"image": img.name, "size": [w, h]})

            # Trace direct destination socket names (and one hop through NormalMap/Bump/SeparateColor)
            cs = img.colorspace_settings.name
            for out_sock in n.outputs:
                for lk in out_sock.links:
                    dst_node = lk.to_node
                    dst_sock = lk.to_socket.name
                    expects_data = (
                        dst_node.type in ("NORMAL_MAP", "BUMP", "DISPLACEMENT", "SEPARATE_COLOR", "SEPXYZ")
                        or dst_sock in DATA_SOCKETS
                    )
                    expects_color = (dst_node.type in ("BSDF_PRINCIPLED", "EMISSION") and dst_sock in COLOR_SOCKETS)
                    if expects_data and cs not in ("Non-Color", "Linear", "Linear Rec.709", "Raw"):
                        bad_colorspace.append({
                            "image": img.name,
                            "socket": f"{dst_node.name}.{dst_sock}",
                            "colorspace": cs,
                            "expected": "Non-Color",
                        })
                    elif expects_color and cs == "Non-Color":
                        bad_colorspace.append({
                            "image": img.name,
                            "socket": f"{dst_node.name}.{dst_sock}",
                            "colorspace": cs,
                            "expected": "sRGB",
                        })

        add_finding(
            "mat.no_missing_textures", "G5_PBR_MATERIAL", "BLOCKER",
            "FAIL" if missing_imgs else "PASS", f"{o.name}:{mat.name}",
            {"missing_images": missing_imgs}, "0 missing/zero-size images",
            f"Pack or relink missing images {missing_imgs} in material '{mat.name}' to prevent magenta renders.",
        )
        if bad_pot:
            add_finding(
                "mat.texture_power_of_two", "G5_PBR_MATERIAL", "WARNING", "FAIL", f"{o.name}:{mat.name}",
                {"non_pot_or_oversized": bad_pot}, "power-of-two and <= 4096",
                f"Resize textures {bad_pot} to power-of-two (512/1024/2048/4096) for GPU mipmaps.",
            )
        add_finding(
            "mat.colorspace_correct", "G5_PBR_MATERIAL", "BLOCKER",
            "FAIL" if bad_colorspace else "PASS", f"{o.name}:{mat.name}",
            {"mismatches": bad_colorspace}, "Normal/Roughness/Metallic=Non-Color; BaseColor=sRGB",
            f"Fix image color spaces {bad_colorspace} on '{mat.name}' (Normal/Roughness in sRGB breaks shading).",
        )

        # PBR albedo luminance validation (skip for unlit/toon/projected routes)
        if not is_unlit_or_projected and route not in ("lowpoly", "anime_vrm", "speed_sculpt"):
            for n in nt.nodes:
                if n.type != "BSDF_PRINCIPLED":
                    continue
                bc = n.inputs.get("Base Color")
                met = n.inputs.get("Metallic")
                is_met = bool(met and (not met.is_linked) and met.default_value > 0.5)
                if bc is None:
                    continue
                if not bc.is_linked:
                    lin = np.asarray(bc.default_value[:3], dtype=np.float64)
                    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0.0), 1.0 / 2.4) - 0.055)
                    res = check_pbr_albedo_array(srgb, is_metallic=is_met)
                else:
                    src = bc.links[0].from_node
                    if src.type == "TEX_IMAGE" and src.image and src.image.size[0] > 0:
                        px = np.empty(len(src.image.pixels), dtype=np.float32)
                        src.image.pixels.foreach_get(px)
                        px = px.reshape(-1, 4)
                        step = max(1, len(px) // 8192)
                        res = check_pbr_albedo_array(px[::step, :3], is_metallic=is_met)
                    else:
                        continue
                add_finding(
                    "mat.pbr_albedo_range", "G5_PBR_MATERIAL", "WARNING",
                    "PASS" if res["passed"] else "FAIL", f"{o.name}:{mat.name}",
                    res, f"<= 5% pixels outside {res['range_srgb']} sRGB",
                    f"Clamp PBR Base Color luminance on '{mat.name}' inside {res['range_srgb']} sRGB (avoid pure black/white AI slop).",
                )


def _lint_rig(meshes: list[Any], *, stage: str, route: str, add_finding: Any) -> None:
    """Run G6 deterministic skeleton & skin-weight validation checks."""
    armatures = []
    seen_arm = set()
    for o in meshes:
        for m in o.modifiers:
            if m.type == "ARMATURE" and m.object is not None and m.object.name not in seen_arm:
                seen_arm.add(m.object.name)
                armatures.append(m.object)
    if not armatures:
        armatures = [o for o in bpy.data.objects if o.type == "ARMATURE" and not o.hide_viewport]

    if not armatures:
        add_finding(
            "rig.armature_present", "G6_RIG_DEFORM", "BLOCKER", "FAIL", "SCENE",
            {"armatures": 0}, ">= 1 armature",
            "Create and bind the rig (Stage 10) before passing rig/export gates.",
        )
        return

    max_inf = 4 if (route in ("lowpoly", "anime_vrm", "body_cage") or stage == "export") else 8

    for arm in armatures:
        bones = arm.data.bones
        sx, sy, sz = arm.scale
        rot_bad = any(abs(r) > 1e-4 for r in arm.rotation_euler)
        scale_bad = any(abs(s - 1.0) > 1e-4 for s in (sx, sy, sz))
        add_finding(
            "rig.armature_transforms", "G6_RIG_DEFORM", "BLOCKER",
            "FAIL" if (rot_bad or scale_bad) else "PASS", arm.name,
            {"scale": [round(sx, 4), round(sy, 4), round(sz, 4)], "rot": [round(r, 4) for r in arm.rotation_euler]},
            "scale=(1,1,1), rot=(0,0,0)",
            f"Apply rotation and scale on armature '{arm.name}'.",
        )

        zero_bones = [b.name for b in bones if b.length < 1e-5]
        add_finding(
            "rig.no_zero_length_bones", "G6_RIG_DEFORM", "BLOCKER",
            "FAIL" if zero_bones else "PASS", arm.name,
            {"zero_length_bones": zero_bones[:15], "count": len(zero_bones)}, "0",
            f"Fix or delete zero-length bones {zero_bones[:10]} in '{arm.name}'.",
        )

        neg_pose_bones = [pb.name for pb in arm.pose.bones if any(s <= 0.0 for s in pb.scale)]
        add_finding(
            "rig.no_negative_bone_scale", "G6_RIG_DEFORM", "BLOCKER",
            "FAIL" if neg_pose_bones else "PASS", arm.name,
            {"negative_scale_bones": neg_pose_bones[:15]}, "0",
            f"Reset negative pose bone scales on {neg_pose_bones[:10]} in '{arm.name}'.",
        )

        roots = [b for b in bones if b.parent is None and (b.use_deform or b.children)]
        single_root_sev = "BLOCKER" if (stage == "export" and route in ("lowpoly", "anime_vrm")) else "WARNING"
        add_finding(
            "rig.single_root", "G6_RIG_DEFORM", single_root_sev,
            "PASS" if len(roots) == 1 else "FAIL", arm.name,
            {"root_bones": [b.name for b in roots[:10]], "count": len(roots)}, "1 root bone",
            f"Parent all top-level bones in '{arm.name}' under a single 'root' bone at (0,0,0).",
        )

        # L/R bone mirror pairs + roll symmetry
        unpaired = []
        roll_bad = []
        for b in bones:
            m = _mirror_bone_name(b.name)
            if m and m != b.name:
                if m not in bones:
                    unpaired.append(b.name)
                elif b.name < m:
                    za, zb = b.z_axis, bones[m].z_axis
                    if abs(za.x + zb.x) > 0.08 or abs(za.y - zb.y) > 0.08 or abs(za.z - zb.z) > 0.08:
                        roll_bad.append(b.name)
        add_finding(
            "rig.lr_mirror_and_roll", "G6_RIG_DEFORM", "WARNING",
            "FAIL" if (unpaired or roll_bad) else "PASS", arm.name,
            {"unpaired": unpaired[:10], "asymmetric_roll": roll_bad[:10]}, "0 unpaired, mirrored roll",
            f"Symmetrize L/R bone names and rolls in '{arm.name}'.",
        )

        # Skin weights on all meshes bound to this armature
        deform_names = {b.name for b in bones if b.use_deform}
        all_bone_names = {b.name for b in bones}
        bound_meshes = [
            o for o in meshes
            if any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)
        ]
        for ob in bound_meshes:
            gi = {g.index: g.name for g in ob.vertex_groups}
            unweighted = 0
            over_limit = 0
            unnormalized = 0
            on_nondeform = 0
            for v in ob.data.vertices:
                ws = [(gi.get(g.group), g.weight) for g in v.groups if g.weight > 1e-4]
                dws = [w for n, w in ws if n in deform_names]
                if not dws:
                    unweighted += 1
                else:
                    if len(dws) > max_inf:
                        over_limit += 1
                    if abs(sum(dws) - 1.0) > 0.01:
                        unnormalized += 1
                if any(n in all_bone_names and n not in deform_names for n, _ in ws):
                    on_nondeform += 1
            orphan_groups = [g.name for g in ob.vertex_groups if g.name not in all_bone_names]

            add_finding(
                "rig.no_unweighted_verts", "G6_RIG_DEFORM", "BLOCKER",
                "FAIL" if unweighted else "PASS", ob.name,
                {"unweighted_verts": unweighted, "total_verts": len(ob.data.vertices)}, "0",
                f"Assign skin weights to {unweighted} unweighted vertices on '{ob.name}' so they do not stay stuck at origin.",
            )
            add_finding(
                "rig.max_influences", "G6_RIG_DEFORM",
                "BLOCKER" if max_inf <= 4 else "WARNING",
                "FAIL" if over_limit else "PASS", ob.name,
                {"over_limit_verts": over_limit, "limit": max_inf}, f"<= {max_inf} deform bones/vert",
                f"Run bpy.ops.object.vertex_group_limit_total(group_select_mode='BONE_DEFORM', limit={max_inf}) and normalize on '{ob.name}'.",
            )
            add_finding(
                "rig.weights_normalized", "G6_RIG_DEFORM", "BLOCKER",
                "FAIL" if unnormalized else "PASS", ob.name,
                {"unnormalized_verts": unnormalized}, "|sum(weights) - 1.0| <= 0.01",
                f"Run bpy.ops.object.vertex_group_normalize_all(group_select_mode='BONE_DEFORM', lock_active=False) on '{ob.name}'.",
            )
            if on_nondeform or orphan_groups:
                add_finding(
                    "rig.clean_vertex_groups", "G6_RIG_DEFORM", "WARNING", "FAIL", ob.name,
                    {"weights_on_nondeform": on_nondeform, "orphan_groups": orphan_groups[:10]},
                    "0 non-deform weights, 0 orphan groups",
                    f"Remove orphan vertex groups and non-deform weights on '{ob.name}'.",
                )


def lint_pose_deformation(
    armature_name: str,
    mesh_names: list[str] | None = None,
    *,
    min_area_ratio: float = 0.25,
    max_area_ratio: float = 3.0,
    max_edge_stretch: float = 2.5,
) -> dict[str, Any]:
    """Deterministically measure rest-vs-posed face area collapse/stretch and edge stretch on rigged meshes."""
    _require_bpy()
    arm = bpy.data.objects.get(armature_name)
    if arm is None or arm.type != "ARMATURE":
        raise ValueError(f"Armature {armature_name!r} not found")

    if mesh_names:
        targets = [bpy.data.objects[n] for n in mesh_names if n in bpy.data.objects and bpy.data.objects[n].type == "MESH"]
    else:
        targets = [
            o for o in bpy.data.objects
            if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)
        ]

    orig_pos = arm.data.pose_position

    def _eval_areas_edges(ob: Any) -> tuple[np.ndarray, np.ndarray]:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        try:
            me.calc_loop_triangles()
            bm = bmesh.new()
            bm.from_mesh(me)
            areas = np.array([f.calc_area() for f in bm.faces], dtype=np.float64)
            edges = np.array([e.calc_length() for e in bm.edges], dtype=np.float64)
            bm.free()
            return areas, edges
        finally:
            ev.to_mesh_clear()

    results = {}
    all_passed = True
    try:
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        rest_cache = {o.name: _eval_areas_edges(o) for o in targets}

        arm.data.pose_position = "POSE"
        bpy.context.view_layer.update()
        for o in targets:
            ra, re_len = rest_cache[o.name]
            pa, pe_len = _eval_areas_edges(o)
            if len(ra) != len(pa) or len(re_len) != len(pe_len):
                results[o.name] = {"passed": False, "error": "topology changed between REST and POSE"}
                all_passed = False
                continue
            m = pose_deformation_metrics(
                ra, pa, re_len, pe_len,
                min_area_ratio=min_area_ratio,
                max_area_ratio=max_area_ratio,
                max_edge_stretch=max_edge_stretch,
            )
            results[o.name] = m
            if not m["passed"]:
                all_passed = False
    finally:
        arm.data.pose_position = orig_pos
        bpy.context.view_layer.update()

    return {
        "gate": "G6_POSE_DEFORMATION",
        "armature": armature_name,
        "verdict": "PASS" if all_passed else "FAIL",
        "thresholds": {
            "min_area_ratio": min_area_ratio,
            "max_area_ratio": max_area_ratio,
            "max_edge_stretch": max_edge_stretch,
        },
        "meshes": results,
    }


def lint_scene(
    *,
    stage: str = "retopo",
    route: str = "sculpt",
    root: str | None = None,
    objects: list[str] | None = None,
    target_height: float | None = None,
    udim: bool | None = None,
    symmetric: bool = True,
    tex_res: int = 2048,
) -> dict[str, Any]:
    """Run all applicable deterministic 3D art gates for `stage` and `route` on the current Blender scene."""
    _require_bpy()
    if route not in ROUTES:
        raise ValueError(f"Unknown route {route!r}; expected one of {ROUTES}")
    domains = stage_domains(stage)
    use_udim = (route == "creature") if udim is None else bool(udim)
    bpy.context.view_layer.update()

    meshes, root_obj = _collect_target_objects(root, objects)
    findings: list[dict[str, Any]] = []

    def add_finding(
        rule_id: str, category: str, severity: str, status: str, obj: str,
        measured: Any, threshold: Any, fix_hint: str,
    ) -> None:
        findings.append({
            "rule_id": rule_id,
            "category": category,
            "severity": severity,
            "status": status,
            "object": obj,
            "measured": measured,
            "threshold": threshold,
            "fix_hint": fix_hint,
        })

    if not meshes:
        add_finding(
            "scene.has_meshes", "G2_SCENE_HYGIENE", "BLOCKER", "FAIL", root or "SCENE",
            {"meshes": 0}, ">= 1 visible mesh",
            "No visible target meshes found; pass --root CHARACTER or --objects MeshName.",
        )
        return build_verdict(findings, stage=stage, route=route, objects=[])

    height_m = 1.7
    if "scene" in domains:
        height_m = _lint_scene(
            meshes, root_obj, root, stage=stage, route=route, target_height=target_height, add_finding=add_finding
        )
    if "mesh" in domains:
        for o in meshes:
            _lint_mesh(o, stage=stage, route=route, height_m=height_m, symmetric=symmetric, add_finding=add_finding)
    if "uv" in domains and route != "speed_sculpt":
        for o in meshes:
            _lint_uv(o, route=route, udim=use_udim, tex_res=tex_res, add_finding=add_finding)
    if "mat" in domains:
        for o in meshes:
            _lint_materials(o, route=route, add_finding=add_finding)
    if "rig" in domains and route != "speed_sculpt":
        _lint_rig(meshes, stage=stage, route=route, add_finding=add_finding)

    return build_verdict(findings, stage=stage, route=route, objects=[o.name for o in meshes])


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Deterministic 3D Art & Anti-Slop Linter (Gates G1-G6).")
    p.add_argument("--stage", choices=STAGES, default="retopo")
    p.add_argument("--route", choices=ROUTES, default="sculpt")
    p.add_argument("--root", default=None, help="Root object name (e.g. CHARACTER)")
    p.add_argument("--objects", default=None, help="Comma-separated mesh object names")
    p.add_argument("--target-height", type=float, default=None, help="Expected real-world height in metres")
    p.add_argument("--udim", action="store_true", help="Validate UVs as multi-tile UDIM instead of [0,1]")
    p.add_argument("--asymmetric", action="store_true", help="Disable X-symmetry check")
    p.add_argument("--tex-res", type=int, default=2048, help="Reference texture size for texel density calculation")
    p.add_argument("--out", default=None, help="Write JSON report to this path")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = _parse_args(argv)
    objs = [s.strip() for s in args.objects.split(",") if s.strip()] if args.objects else None
    report = lint_scene(
        stage=args.stage,
        route=args.route,
        root=args.root,
        objects=objs,
        target_height=args.target_height,
        udim=True if args.udim else None,
        symmetric=not args.asymmetric,
        tex_res=args.tex_res,
    )
    text = json.dumps(report, indent=2)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
    print("ART_LINT " + json.dumps({
        "verdict": report["verdict"],
        "stage": report["stage"],
        "route": report["route"],
        "counts": report["counts"],
    }))
    if not args.out:
        print(text)
    return 0 if report["verdict"] != "FAIL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
