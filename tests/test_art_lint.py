"""Pure-Python unit tests for art_lint.py deterministic 3D art linter math and rule engine."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skill" / "blender-character" / "scripts" / "art_lint.py"
spec = importlib.util.spec_from_file_location("art_lint", SCRIPT)
al = importlib.util.module_from_spec(spec)
spec.loader.exec_module(al)


def test_stage_domains_progression():
    assert al.stage_domains("blockout") == {"scene", "mesh"}
    assert al.stage_domains("retopo") == {"scene", "mesh"}
    assert al.stage_domains("uv") == {"scene", "mesh", "uv"}
    assert al.stage_domains("shading") == {"scene", "mesh", "uv", "mat"}
    assert al.stage_domains("rig") == {"scene", "mesh", "uv", "mat", "rig"}
    assert al.stage_domains("all") == {"scene", "mesh", "uv", "mat", "rig"}
    with pytest.raises(ValueError):
        al.stage_domains("nonexistent")


def test_uv_overlap_detector_clean_vs_overlapping_vs_adjacent():
    # Two adjacent triangles sharing an edge (one quad split along diagonal) -> 0 overlaps
    quad_tris = np.array(
        [
            [[0.0, 0.0], [0.5, 0.0], [0.5, 0.5]],
            [[0.0, 0.0], [0.5, 0.5], [0.0, 0.5]],
            # Second disjoint island
            [[0.6, 0.0], [0.9, 0.0], [0.9, 0.4]],
        ],
        dtype=np.float64,
    )
    fids = np.array([0, 1, 2], dtype=np.int32)
    clean = al.detect_uv_overlaps_2d(quad_tris, fids)
    assert clean["checked"] is True
    assert clean["overlap_pairs"] == 0

    # Overlapping island sitting on top of the first island
    bad_tris = np.array(
        [
            [[0.1, 0.1], [0.6, 0.1], [0.35, 0.6]],
            [[0.2, 0.2], [0.7, 0.2], [0.45, 0.7]],
        ],
        dtype=np.float64,
    )
    bad = al.detect_uv_overlaps_2d(bad_tris, np.array([0, 1], dtype=np.int32))
    assert bad["checked"] is True
    assert bad["overlap_pairs"] >= 1
    assert bad["overlapping_faces"] == 2


def test_pbr_albedo_range_validation():
    # Safe dielectric (mid-grey sRGB 140/255)
    safe = np.full((64, 3), 140.0 / 255.0)
    assert al.check_pbr_albedo_array(safe, is_metallic=False)["passed"] is True

    # Illegal pure-black dielectric soot (sRGB 5/255)
    soot = np.full((64, 3), 5.0 / 255.0)
    res_dark = al.check_pbr_albedo_array(soot, is_metallic=False)
    assert res_dark["passed"] is False
    assert res_dark["too_dark_pct"] == 100.0

    # Illegal blown-white dielectric (sRGB 254/255)
    snow = np.full((64, 3), 254.0 / 255.0)
    res_bright = al.check_pbr_albedo_array(snow, is_metallic=False)
    assert res_bright["passed"] is False
    assert res_bright["too_bright_pct"] == 100.0

    # Valid bright metal (sRGB 215/255) vs invalid dark metal (sRGB 90/255)
    assert al.check_pbr_albedo_array(np.full((32, 3), 215.0 / 255.0), is_metallic=True)["passed"] is True
    assert al.check_pbr_albedo_array(np.full((32, 3), 90.0 / 255.0), is_metallic=True)["passed"] is False


def test_pose_deformation_metrics_detects_collapse_and_stretch():
    rest_a = np.array([1.0, 1.0, 1.0, 1.0])
    rest_e = np.array([1.0, 1.0, 1.0, 1.0])
    ok = al.pose_deformation_metrics(rest_a, np.array([0.8, 1.1, 0.9, 1.2]), rest_e, np.array([0.9, 1.2, 0.8, 1.1]))
    assert ok["passed"] is True
    assert ok["collapsed_faces"] == 0
    assert ok["stretched_faces"] == 0

    crushed = al.pose_deformation_metrics(rest_a, np.array([0.10, 1.0, 3.8, 1.0]), rest_e, np.array([0.2, 1.0, 3.1, 1.0]))
    assert crushed["passed"] is False
    assert crushed["collapsed_faces"] == 1
    assert crushed["stretched_faces"] == 1
    assert crushed["over_stretched_edges"] == 1
    assert crushed["over_compressed_edges"] == 1


def test_build_verdict_classification():
    findings = [
        {"rule_id": "a", "category": "G3", "severity": "BLOCKER", "status": "PASS", "object": "M", "measured": 0, "threshold": "0", "fix_hint": ""},
        {"rule_id": "b", "category": "G4", "severity": "WARNING", "status": "FAIL", "object": "M", "measured": 5, "threshold": "<= 4", "fix_hint": "fix"},
    ]
    v_warn = al.build_verdict(findings, stage="uv", route="sculpt", objects=["M"])
    assert v_warn["verdict"] == "WARN"
    assert v_warn["counts"]["warnings"] == 1 and v_warn["counts"]["blockers"] == 0

    findings.append(
        {"rule_id": "c", "category": "G3", "severity": "BLOCKER", "status": "FAIL", "object": "M", "measured": 1, "threshold": "0", "fix_hint": "fix"}
    )
    v_fail = al.build_verdict(findings, stage="uv", route="sculpt", objects=["M"])
    assert v_fail["verdict"] == "FAIL"
    assert v_fail["counts"]["blockers"] == 1
