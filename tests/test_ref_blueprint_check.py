"""Deterministic unit tests for Gate G0 pre-3D reference blueprint validator."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPT = Path(__file__).resolve().parents[1] / "skill" / "blender-character" / "scripts" / "ref_blueprint_check.py"
spec = importlib.util.spec_from_file_location("ref_blueprint_check", SCRIPT)
rbc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rbc)


def _draw_humanoid_silhouette(
    path: Path,
    *,
    size: tuple[int, int] = (2048, 2048),
    view: str = "FRONT",
    neck_frac: float = 0.80,
    width_scale: float = 1.0,
    bg_gradient: bool = False,
    transparent: bool = True,
    asymmetric_arm: bool = False,
) -> Path:
    """Draw a clean orthographic humanoid silhouette with controllable anatomical z-bands."""
    w, h = size
    if transparent:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    else:
        im = Image.new("RGB", (w, h), (235, 235, 235))
        if bg_gradient:
            arr = np.zeros((h, w, 3), dtype=np.uint8)
            arr[:, :, 0] = np.linspace(20, 240, w, dtype=np.uint8)[None, :]
            arr[:, :, 1] = np.linspace(240, 30, h, dtype=np.uint8)[:, None]
            arr[:, :, 2] = 120
            im = Image.fromarray(arr)

    draw = ImageDraw.Draw(im)
    fg = (70, 90, 120, 255) if transparent else (70, 90, 120)

    # Figure spans y in [top_y, bot_y] = 92% of image height
    top_y = int(h * 0.04)
    bot_y = int(h * 0.96)
    fig_h = bot_y - top_y
    cx = w // 2

    def zy(z: float) -> int:
        return int(round(bot_y - z * fig_h))

    # Proportional widths in fraction of fig_h
    is_side = view in ("LEFT", "RIGHT")
    head_rx = fig_h * (0.075 if is_side else 0.085) * width_scale
    neck_rx = fig_h * (0.032 if is_side else 0.035) * width_scale
    sh_rx = fig_h * (0.085 if is_side else 0.165) * width_scale
    waist_rx = fig_h * (0.055 if is_side else 0.085) * width_scale
    hip_rx = fig_h * (0.085 if is_side else 0.135) * width_scale
    leg_rx = fig_h * (0.045 if is_side else 0.042) * width_scale

    # Head ellipse from neck_frac to 1.0
    draw.ellipse([cx - head_rx, zy(1.0), cx + head_rx, zy(neck_frac)], fill=fg)
    # Neck
    sh_z = neck_frac - 0.06
    draw.rectangle([cx - neck_rx, zy(neck_frac + 0.02), cx + neck_rx, zy(sh_z)], fill=fg)
    # Torso trapezoid (shoulders -> waist -> hips)
    waist_z = neck_frac - 0.24
    hip_z = neck_frac - 0.36
    crotch_z = hip_z - 0.04
    draw.polygon(
        [
            (cx - sh_rx, zy(sh_z)),
            (cx + sh_rx, zy(sh_z)),
            (cx + waist_rx, zy(waist_z)),
            (cx + hip_rx, zy(hip_z)),
            (cx - hip_rx, zy(hip_z)),
            (cx - waist_rx, zy(waist_z)),
        ],
        fill=fg,
    )
    if is_side:
        # Single overlapping leg silhouette in profile
        draw.rectangle([cx - leg_rx, zy(hip_z), cx + leg_rx, zy(0.0)], fill=fg)
        # Small nose/foot asymmetry for LEFT vs RIGHT parity check
        sign = -1 if view == "LEFT" else 1
        draw.polygon([(cx + sign * head_rx, zy(0.91)), (cx + sign * (head_rx + fig_h * 0.02), zy(0.88)), (cx + sign * head_rx, zy(0.86))], fill=fg)
    else:
        # Two separated legs in FRONT/BACK
        gap = fig_h * 0.035 * width_scale
        draw.rectangle([cx - gap - 2 * leg_rx, zy(crotch_z + 0.05), cx - gap, zy(0.0)], fill=fg)
        draw.rectangle([cx + gap, zy(crotch_z + 0.05), cx + gap + 2 * leg_rx, zy(0.0)], fill=fg)
        if asymmetric_arm:
            # Raised left arm sticking far out (breaks FRONT/BACK mirrored parity)
            draw.polygon(
                [
                    (cx + sh_rx, zy(sh_z)),
                    (cx + sh_rx + fig_h * 0.25, zy(sh_z + 0.12)),
                    (cx + sh_rx + fig_h * 0.24, zy(sh_z + 0.05)),
                    (cx + sh_rx, zy(sh_z - 0.05)),
                ],
                fill=fg,
            )

    im.save(path)
    return path


def test_consistent_4view_2k_blueprints_pass_and_write_overlay(tmp_path):
    front = _draw_humanoid_silhouette(tmp_path / "front.png", view="FRONT")
    back = _draw_humanoid_silhouette(tmp_path / "back.png", view="BACK")
    left = _draw_humanoid_silhouette(tmp_path / "left.png", view="LEFT")
    right = _draw_humanoid_silhouette(tmp_path / "right.png", view="RIGHT")
    overlay = tmp_path / "g0_overlay.png"

    rep = rbc.check_blueprints(
        {"FRONT": str(front), "BACK": str(back), "LEFT": str(left), "RIGHT": str(right)},
        mode="paint",
        overlay_path=str(overlay),
    )
    assert rep["verdict"] == "PASS"
    assert rep["blocker_count"] == 0
    assert rep["warning_count"] == 0
    assert rep["reference_pairs"]["FRONT_BACK"] >= 0.98
    assert rep["reference_pairs"]["LEFT_RIGHT"] >= 0.98
    assert rep["cross_view"]["FRONT_LEFT"]["neck_z_drift"] <= 0.04
    assert overlay.is_file() and overlay.stat().st_size > 1000


def test_disagreeing_back_view_routes_to_ungated(tmp_path):
    front = _draw_humanoid_silhouette(tmp_path / "front.png", view="FRONT")
    back = _draw_humanoid_silhouette(tmp_path / "back.png", view="BACK", asymmetric_arm=True)
    left = _draw_humanoid_silhouette(tmp_path / "left.png", view="LEFT")

    rep = rbc.check_blueprints({"FRONT": str(front), "BACK": str(back), "LEFT": str(left)}, mode="paint")
    assert rep["reference_pairs"]["FRONT_BACK"] < 0.98
    assert "FRONT" in rep["recommended_gated_views"]
    assert "BACK" in rep["ungated_views"]
    assert rep["verdict"] == "WARN"


def test_cross_view_neck_proportion_drift_is_blocker(tmp_path):
    front = _draw_humanoid_silhouette(tmp_path / "front.png", view="FRONT", neck_frac=0.84)
    left = _draw_humanoid_silhouette(tmp_path / "left.png", view="LEFT", neck_frac=0.73)

    rep = rbc.check_blueprints({"FRONT": str(front), "LEFT": str(left)}, mode="paint")
    assert rep["verdict"] == "FAIL"
    rule_ids = {b["rule_id"] for b in rep["blockers"]}
    assert "ref.cross_view_landmark_drift" in rule_ids


def test_flat_cardboard_side_view_is_blocker(tmp_path):
    front = _draw_humanoid_silhouette(tmp_path / "front.png", view="FRONT", width_scale=1.2)
    left = _draw_humanoid_silhouette(tmp_path / "left.png", view="LEFT", width_scale=0.15)

    rep = rbc.check_blueprints({"FRONT": str(front), "LEFT": str(left)}, mode="paint")
    assert rep["verdict"] == "FAIL"
    rule_ids = {b["rule_id"] for b in rep["blockers"]}
    assert "ref.depth_width_sanity" in rule_ids


def test_low_res_and_busy_background_blocked(tmp_path):
    low_front = _draw_humanoid_silhouette(tmp_path / "low.png", size=(384, 384), view="FRONT")
    rep_low = rbc.check_blueprints({"FRONT": str(low_front)}, mode="paint")
    assert rep_low["verdict"] == "FAIL"
    assert any(b["rule_id"] == "ref.resolution_floor" for b in rep_low["blockers"])
    assert any(w["rule_id"] == "ref.multi_view_coverage" for w in rep_low["warnings"])

    busy = _draw_humanoid_silhouette(tmp_path / "busy.png", size=(2048, 2048), view="FRONT", transparent=False, bg_gradient=True)
    rep_busy = rbc.check_blueprints({"FRONT": str(busy)}, mode="paint")
    assert rep_busy["verdict"] == "FAIL"
    assert any(b["rule_id"] in ("ref.background_uniform", "ref.cutout_valid") for b in rep_busy["blockers"])
