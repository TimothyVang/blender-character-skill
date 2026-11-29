"""Pre-3D reference blueprint validator (Gate G0): pure Python (numpy + Pillow), no Blender required.

Checks orthographic turnaround/concept pictures BEFORE opening Blender so contradicting AI views,
low-resolution images, non-uniform backgrounds, or cross-view vertical proportion drift fail fast
instead of wasting sculpting rounds.

CLI:
  python skill/blender-character/scripts/ref_blueprint_check.py \
      --front path/front.png --left path/left.png [--back path/back.png] [--right path/right.png] [--top path/top.png] \
      [--mode paint|blockout] [--out report.json] [--overlay alignment.png]

Import:
  from ref_blueprint_check import check_blueprints
  report = check_blueprints({"FRONT": "front.png", "LEFT": "left.png"}, mode="paint")
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

VALID_VIEWS = ("FRONT", "BACK", "LEFT", "RIGHT", "TOP")
WORK_SIZE = 512
FIT_SIZE = 512
MAX_FILL = 0.90
MIN_FILL = 0.02
MIN_PART_SHARE = 0.02


def _components(mask: np.ndarray) -> tuple[np.ndarray, int]:
    """4-connected component labels (0 = background) via scanline-run Union-Find."""
    h, w = mask.shape
    parent = [0]
    row_runs: list[list[tuple[int, int, int]]] = []

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for y in range(h):
        row = mask[y]
        if not row.any():
            row_runs.append([])
            continue
        padded = np.empty(w + 2, dtype=np.int8)
        padded[0] = 0
        padded[-1] = 0
        padded[1:-1] = row
        diff = np.diff(padded)
        starts = np.flatnonzero(diff == 1)
        ends = np.flatnonzero(diff == -1)
        prev = row_runs[y - 1] if y > 0 else []
        runs = []
        p_idx = 0
        for s, e in zip(starts.tolist(), ends.tolist()):
            lbl = len(parent)
            parent.append(lbl)
            while p_idx < len(prev) and prev[p_idx][1] <= s:
                p_idx += 1
            k = p_idx
            while k < len(prev) and prev[k][0] < e:
                union(lbl, prev[k][2])
                k += 1
            runs.append((s, e, lbl))
        row_runs.append(runs)

    remap = {}
    out = np.zeros((h, w), dtype=np.int32)
    nxt = 0
    for y, runs in enumerate(row_runs):
        for s, e, lbl in runs:
            r = find(lbl)
            if r not in remap:
                nxt += 1
                remap[r] = nxt
            out[y, s:e] = remap[r]
    return out, nxt


def _drop_specks(mask: np.ndarray) -> np.ndarray:
    lab, n = _components(mask)
    if n <= 1:
        return mask
    counts = np.bincount(lab.ravel())[1:]
    keep = np.flatnonzero(counts >= counts.max() * MIN_PART_SHARE) + 1
    return np.isin(lab, keep)


def _fill_holes(mask: np.ndarray) -> np.ndarray:
    lab, n = _components(~mask)
    if n == 0:
        return mask
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    return ~np.isin(lab, border[border > 0])


def _extract_subject(path: str, work: int = WORK_SIZE) -> dict[str, Any]:
    """Load image, segment subject mask, and measure source geometry and background hygiene."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Reference image not found: {path}")
    orig = Image.open(path)
    orig_w, orig_h = orig.size
    rgba_orig = orig.convert("RGBA")

    im = rgba_orig.copy()
    if max(im.size) > work:
        im.thumbnail((work, work), Image.LANCZOS)
    arr = np.asarray(im, dtype=np.uint8)
    rgb = arr[..., :3].astype(np.float64)
    alpha = arr[..., 3]
    h, w = alpha.shape

    has_transparency = bool((alpha < 128).any() and (alpha >= 128).any())
    bg_spread = 0.0
    bg_uniform = True

    if has_transparency:
        fg = alpha >= 128
    else:
        corners = np.stack([
            rgb[:8, :8].reshape(-1, 3),
            rgb[:8, -8:].reshape(-1, 3),
            rgb[-8:, :8].reshape(-1, 3),
            rgb[-8:, -8:].reshape(-1, 3),
        ], axis=0)
        corner_meds = np.median(corners, axis=1)
        bg = np.median(corner_meds, axis=0)
        bg_spread = float(np.max(np.linalg.norm(corner_meds - bg, axis=1)))
        bg_uniform = bg_spread <= 45.0
        dist = np.linalg.norm(rgb - bg, axis=2)
        border_dist = np.concatenate([dist[0], dist[-1], dist[:, 0], dist[:, -1]])
        thresh = max(18.0, min(60.0, float(np.percentile(border_dist, 95)) + 12.0))
        fg = dist > thresh

    fg = _drop_specks(fg)
    fg = _fill_holes(fg)

    fill_ratio = float(fg.mean())
    ys, xs = np.nonzero(fg)
    if len(ys) == 0:
        return {
            "path": path,
            "orig_size": [orig_w, orig_h],
            "mask": fg,
            "rgb": arr[..., :3],
            "has_transparency": has_transparency,
            "bg_spread": round(bg_spread, 2),
            "bg_uniform": bg_uniform,
            "fill_ratio": 0.0,
            "figure_px_tall": 0,
            "figure_px_wide": 0,
            "bbox_norm": None,
            "touches_border": False,
        }

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    scale_y = orig_h / float(h)
    scale_x = orig_w / float(w)
    fig_h_orig = int(round((y1 - y0 + 1) * scale_y))
    fig_w_orig = int(round((x1 - x0 + 1) * scale_x))
    touches_border = bool(y0 == 0 or y1 == h - 1 or x0 == 0 or x1 == w - 1)

    return {
        "path": path,
        "orig_size": [orig_w, orig_h],
        "mask": fg,
        "rgb": arr[..., :3],
        "has_transparency": has_transparency,
        "bg_spread": round(bg_spread, 2),
        "bg_uniform": bg_uniform,
        "fill_ratio": round(fill_ratio, 4),
        "figure_px_tall": fig_h_orig,
        "figure_px_wide": fig_w_orig,
        "bbox_px_work": [x0, y0, x1, y1],
        "bbox_norm": [
            round(x0 / w, 4),
            round(y0 / h, 4),
            round((x1 + 1) / w, 4),
            round((y1 + 1) / h, 4),
        ],
        "touches_border": touches_border,
    }


def _fit_mask(mask: np.ndarray, size: int = FIT_SIZE) -> np.ndarray:
    """Crop mask to tight box and uniformly scale onto a centered square canvas."""
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return np.zeros((size, size), dtype=bool)
    crop = mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    ch, cw = crop.shape
    target = size - 2
    scale = target / float(max(ch, cw))
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    im = Image.fromarray((crop.astype(np.uint8) * 255)).resize((nw, nh), Image.BILINEAR)
    canvas = np.zeros((size, size), dtype=bool)
    oy = (size - nh) // 2
    ox = (size - nw) // 2
    canvas[oy : oy + nh, ox : ox + nw] = np.asarray(im) >= 128
    return canvas


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = int((a & b).sum())
    union = int((a | b).sum())
    return float(inter) / float(union) if union else 0.0


def _best_mirrored_iou(mask_a: np.ndarray, mask_b: np.ndarray, max_shift: int = 4) -> float:
    """Best IoU between mask_a and horizontally mirrored mask_b within +-max_shift px."""
    fa = _fit_mask(mask_a)
    fb = _fit_mask(mask_b)[:, ::-1]
    best = _iou(fa, fb)
    h, w = fa.shape
    for dy in range(-max_shift, max_shift + 1):
        for dx in range(-max_shift, max_shift + 1):
            if dx == 0 and dy == 0:
                continue
            shifted = np.zeros_like(fb)
            sy0, sy1 = max(0, dy), min(h, h + dy)
            sx0, sx1 = max(0, dx), min(w, w + dx)
            shifted[sy0:sy1, sx0:sx1] = fb[sy0 - dy : sy1 - dy, sx0 - dx : sx1 - dx]
            val = _iou(fa, shifted)
            if val > best:
                best = val
    return round(best, 4)


def _vertical_width_profile(mask: np.ndarray, bins: int = 100) -> np.ndarray:
    """Normalized width(z) profile from feet (index 0, z=0) to top of head (index bins-1, z=1).

    Widths are normalized by figure height so front and side profiles are directly comparable in H units.
    """
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return np.zeros(bins, dtype=np.float64)
    y0, y1 = int(ys.min()), int(ys.max())
    crop = mask[y0 : y1 + 1, :]
    ch = float(crop.shape[0])
    prof = np.zeros(bins, dtype=np.float64)
    for b in range(bins):
        # z=0 is bottom row (y=ch-1), z=1 is top row (y=0)
        z_lo = b / float(bins)
        z_hi = (b + 1) / float(bins)
        r_hi = int(round((1.0 - z_lo) * ch))
        r_lo = int(round((1.0 - z_hi) * ch))
        r_lo = max(0, min(crop.shape[0] - 1, r_lo))
        r_hi = max(r_lo + 1, min(crop.shape[0], r_hi))
        band = crop[r_lo:r_hi, :]
        # Use bounding span per row (handles legs/arms separated by air gaps)
        spans = []
        for row in band:
            idx = np.flatnonzero(row)
            if len(idx):
                spans.append((idx[-1] - idx[0] + 1) / ch)
            else:
                spans.append(0.0)
        prof[b] = float(np.mean(spans)) if spans else 0.0
    return prof


def _extract_landmarks(mask: np.ndarray) -> dict[str, Any]:
    """Deterministically locate vertical silhouette landmarks in normalized height z in [0, 1]."""
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return {}
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    fig_h = max(1.0, float(y1 - y0 + 1))
    fig_w = float(x1 - x0 + 1)
    prof = _vertical_width_profile(mask, bins=100)

    # Smooth lightly to reject 1-bin noise
    kernel = np.array([0.2, 0.6, 0.2], dtype=np.float64)
    smooth = np.convolve(prof, kernel, mode="same")

    # Local anatomical bands (heuristic search windows in normalized standing height z):
    # neck pinch: minimum width in z in [0.72, 0.88]
    neck_slice = smooth[72:88]
    neck_z = (72 + int(np.argmin(neck_slice))) / 100.0 if len(neck_slice) else 0.80

    # upper torso / shoulder peak: maximum width in z in [0.60, int(neck_z*100)]
    sh_hi = max(62, min(84, int(round(neck_z * 100))))
    sh_slice = smooth[58:sh_hi]
    shoulder_z = (58 + int(np.argmax(sh_slice))) / 100.0 if len(sh_slice) else 0.72

    # waist pinch: minimum width in z in [0.45, int(shoulder_z*100)]
    wa_hi = max(48, int(round(shoulder_z * 100)))
    wa_slice = smooth[45:wa_hi]
    waist_z = (45 + int(np.argmin(wa_slice))) / 100.0 if len(wa_slice) else 0.58

    # hip / skirt peak: maximum width in z in [0.25, int(waist_z*100)+1]
    hip_hi = max(28, min(65, int(round(waist_z * 100)) + 1))
    hip_slice = smooth[25:hip_hi]
    hip_z = (25 + int(np.argmax(hip_slice))) / 100.0 if len(hip_slice) else 0.45

    # head widest row: maximum width in z in [int(neck_z*100), 99]
    hd_lo = min(95, max(75, int(round(neck_z * 100))))
    hd_slice = smooth[hd_lo:99]
    head_mid_z = (hd_lo + int(np.argmax(hd_slice))) / 100.0 if len(hd_slice) else 0.90

    # leg split / crotch (highest row in z in [0.15, 0.55] with an interior air gap between 2 horizontal runs)
    crop = mask[y0 : y1 + 1, :]
    crotch_z = None
    for b in range(55, 14, -1):
        row_idx = int(round((1.0 - b / 100.0) * (crop.shape[0] - 1)))
        row = crop[max(0, min(crop.shape[0] - 1, row_idx))]
        padded = np.empty(len(row) + 2, dtype=np.int8)
        padded[0] = 0
        padded[-1] = 0
        padded[1:-1] = row
        runs = int((np.diff(padded) == 1).sum())
        if runs >= 2:
            crotch_z = round(b / 100.0, 2)
            break

    return {
        "width_over_H": round(fig_w / fig_h, 4),
        "head_top_z": 1.0,
        "head_mid_z": round(head_mid_z, 2),
        "neck_pinch_z": round(neck_z, 2),
        "shoulder_peak_z": round(shoulder_z, 2),
        "waist_pinch_z": round(waist_z, 2),
        "hip_peak_z": round(hip_z, 2),
        "crotch_split_z": crotch_z,
        "feet_z": 0.0,
        "head_height_frac": round(1.0 - neck_z, 3),
        "profile_10": [round(float(smooth[i * 10 + 5]), 4) for i in range(10)],
    }


def _write_alignment_overlay(
    extracted: dict[str, dict[str, Any]],
    landmarks: dict[str, dict[str, Any]],
    overlay_path: str,
    cell_h: int = 768,
) -> str:
    """Render side-by-side tight-cropped views with horizontal 10% ruler + detected landmark lines."""
    order = [v for v in ("FRONT", "LEFT", "BACK", "RIGHT", "TOP") if v in extracted and extracted[v]["bbox_norm"]]
    if not order:
        return ""
    tiles = []
    for v in order:
        info = extracted[v]
        x0, y0, x1, y1 = info["bbox_px_work"]
        rgb_crop = info["rgb"][y0 : y1 + 1, x0 : x1 + 1]
        ch, cw = rgb_crop.shape[:2]
        nw = max(64, int(round(cw * (cell_h / float(max(1, ch))))))
        im = Image.fromarray(rgb_crop).resize((nw, cell_h), Image.LANCZOS)
        tiles.append((v, im))

    pad = 12
    total_w = sum(im.width for _, im in tiles) + pad * (len(tiles) + 1)
    header_h = 32
    canvas = Image.new("RGB", (total_w, cell_h + header_h + pad), (28, 28, 32))
    draw = ImageDraw.Draw(canvas)

    x_cursor = pad
    for v, im in tiles:
        canvas.paste(im, (x_cursor, header_h))
        draw.text((x_cursor + 4, 8), f"{v} ({extracted[v]['figure_px_tall']}px)", fill=(235, 235, 240))
        x_cursor += im.width + pad

    # Draw 10% horizontal alignment gridlines across all views
    for pct in range(10, 100, 10):
        y = header_h + int(round((1.0 - pct / 100.0) * cell_h))
        draw.line([(0, y), (total_w, y)], fill=(0, 180, 220), width=1)
        draw.text((2, max(header_h, y - 11)), f"{pct}%", fill=(0, 220, 255))

    # Draw FRONT landmark guides in magenta across all panels so cross-view drift pops visually
    ref_lm = landmarks.get("FRONT") or next(iter(landmarks.values()), {})
    for key, label in (("neck_pinch_z", "neck"), ("shoulder_peak_z", "sh"), ("waist_pinch_z", "waist"), ("hip_peak_z", "hip")):
        z = ref_lm.get(key)
        if z is not None:
            y = header_h + int(round((1.0 - float(z)) * cell_h))
            draw.line([(0, y), (total_w, y)], fill=(255, 70, 190), width=2)
            draw.text((total_w - 42, max(header_h, y - 12)), label, fill=(255, 110, 210))

    out = Path(overlay_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return str(out)


def check_blueprints(
    references: dict[str, str],
    *,
    mode: str = "paint",
    min_paint_px: int = 1800,
    min_blockout_px: int = 512,
    parity_threshold: float = 0.98,
    landmark_drift_tol: float = 0.06,
    frame_height_drift_tol: float = 0.04,
    overlay_path: str | None = None,
) -> dict[str, Any]:
    """Run deterministic Gate G0 checks across reference pictures before entering 3D modeling."""
    if not references:
        raise ValueError("At least one reference picture is required")

    norm_refs: dict[str, str] = {}
    for k, p in references.items():
        vk = str(k).upper().strip()
        if vk not in VALID_VIEWS:
            raise ValueError(f"Unknown view {k!r}; expected one of {VALID_VIEWS}")
        norm_refs[vk] = str(p)

    extracted: dict[str, dict[str, Any]] = {}
    landmarks: dict[str, dict[str, Any]] = {}
    findings: list[dict[str, Any]] = []

    def add_finding(rule_id: str, severity: str, status: str, view: str, measured: Any, threshold: Any, fix_hint: str) -> None:
        findings.append({
            "rule_id": rule_id,
            "severity": severity,
            "status": status,
            "view": view,
            "measured": measured,
            "threshold": threshold,
            "fix_hint": fix_hint,
        })

    # 1. Per-view cutout, background & resolution checks
    for v, path in norm_refs.items():
        info = _extract_subject(path)
        extracted[v] = info
        fill = info["fill_ratio"]
        if fill < MIN_FILL or fill > MAX_FILL:
            add_finding(
                "ref.cutout_valid", "BLOCKER", "FAIL", v,
                {"fill_ratio": fill, "bg_spread": info["bg_spread"]},
                f"{MIN_FILL} <= fill_ratio <= {MAX_FILL}",
                f"Replace {v} with a clean cutout on a transparent or single-colour background.",
            )
        elif not info["has_transparency"] and not info["bg_uniform"]:
            add_finding(
                "ref.background_uniform", "BLOCKER", "FAIL", v,
                {"bg_spread": info["bg_spread"]},
                "corner_spread <= 45.0 or alpha transparency",
                f"Remove busy/gradient background on {v}; use transparent PNG or flat solid background.",
            )
        else:
            add_finding(
                "ref.cutout_valid", "BLOCKER", "PASS", v,
                {"fill_ratio": fill, "transparent": info["has_transparency"], "bg_spread": info["bg_spread"]},
                f"{MIN_FILL} <= fill_ratio <= {MAX_FILL}",
                "",
            )

        fig_h = info["figure_px_tall"]
        req_px = min_paint_px if mode == "paint" else min_blockout_px
        if fig_h < min_blockout_px:
            add_finding(
                "ref.resolution_floor", "BLOCKER", "FAIL", v,
                fig_h, f">= {min_blockout_px} px",
                f"Upscale {v} (currently {fig_h} px tall) before modeling; below {min_blockout_px} px loses landmark precision.",
            )
        elif mode == "paint" and fig_h < min_paint_px:
            add_finding(
                "ref.resolution_paint", "WARNING", "FAIL", v,
                fig_h, f">= {min_paint_px} px (2K paint floor)",
                f"Upscale {v} (currently {fig_h} px tall) to >= {min_paint_px} px before project_paint (Stage 01 req 7).",
            )
        else:
            add_finding("ref.resolution_floor", "BLOCKER", "PASS", v, fig_h, f">= {req_px} px", "")

        if v != "TOP" and info["bbox_norm"] is not None:
            landmarks[v] = _extract_landmarks(info["mask"])

    # 2. Opposite-view silhouette parity (FRONT vs mirrored BACK; LEFT vs mirrored RIGHT)
    reference_pairs: dict[str, float] = {}
    gated_views: list[str] = []
    ungated_views: dict[str, str] = {}

    if "FRONT" in extracted and "BACK" in extracted:
        iou_fb = _best_mirrored_iou(extracted["FRONT"]["mask"], extracted["BACK"]["mask"])
        reference_pairs["FRONT_BACK"] = iou_fb
        gated_views.append("FRONT")
        if iou_fb < parity_threshold:
            ungated_views["BACK"] = f"disagrees with FRONT (mirrored IoU {iou_fb} < {parity_threshold})"
            add_finding(
                "ref.opposite_parity", "WARNING", "FAIL", "FRONT_BACK",
                iou_fb, f">= {parity_threshold}",
                "Opposite drawings disagree; gate FRONT, report BACK only, and leave BACK out of fit_outline/priority_views.",
            )
        else:
            gated_views.append("BACK")
            add_finding("ref.opposite_parity", "WARNING", "PASS", "FRONT_BACK", iou_fb, f">= {parity_threshold}", "")
    elif "FRONT" in extracted:
        gated_views.append("FRONT")
    elif "BACK" in extracted:
        gated_views.append("BACK")

    if "LEFT" in extracted and "RIGHT" in extracted:
        iou_lr = _best_mirrored_iou(extracted["LEFT"]["mask"], extracted["RIGHT"]["mask"])
        reference_pairs["LEFT_RIGHT"] = iou_lr
        gated_views.append("LEFT")
        if iou_lr < parity_threshold:
            ungated_views["RIGHT"] = f"disagrees with LEFT (mirrored IoU {iou_lr} < {parity_threshold})"
            add_finding(
                "ref.opposite_parity", "WARNING", "FAIL", "LEFT_RIGHT",
                iou_lr, f">= {parity_threshold}",
                "Side drawings disagree; gate LEFT (or RIGHT), report the other, and omit it from fit_outline.",
            )
        else:
            gated_views.append("RIGHT")
            add_finding("ref.opposite_parity", "WARNING", "PASS", "LEFT_RIGHT", iou_lr, f">= {parity_threshold}", "")
    elif "LEFT" in extracted:
        gated_views.append("LEFT")
    elif "RIGHT" in extracted:
        gated_views.append("RIGHT")

    if "TOP" in extracted:
        # Check if TOP looks like a different pose (e.g. wide T-pose span vs FRONT A-pose width)
        top_box = extracted["TOP"]["bbox_norm"]
        if top_box and "FRONT" in landmarks:
            top_w = max(1e-6, top_box[2] - top_box[0])
            top_h = max(1e-6, top_box[3] - top_box[1])
            top_aspect = round(max(top_w, top_h) / min(top_w, top_h), 3)
            if top_aspect > 2.8:
                ungated_views["TOP"] = f"wide arm-span aspect ({top_aspect}) suggests T-pose vs neutral A-pose; verify before gating"
                add_finding(
                    "ref.top_pose_check", "WARNING", "FAIL", "TOP",
                    {"aspect_ratio": top_aspect}, "<= 2.8",
                    "Confirm TOP shares the same arm pose as FRONT; leave TOP report-only if drawn in T-pose.",
                )
            else:
                gated_views.append("TOP")
        else:
            gated_views.append("TOP")

    # 3. Cross-view 3D vertical alignment & proportion closure (FRONT vs LEFT/RIGHT)
    cross_view: dict[str, Any] = {}
    front_lm = landmarks.get("FRONT")
    if front_lm:
        front_box = extracted["FRONT"]["bbox_norm"]
        front_h_frac = (front_box[3] - front_box[1]) if front_box else 0.0
        for side_v in ("LEFT", "RIGHT"):
            if side_v not in landmarks:
                continue
            side_lm = landmarks[side_v]
            side_box = extracted[side_v]["bbox_norm"]
            side_h_frac = (side_box[3] - side_box[1]) if side_box else 0.0

            # Compare raw frame vertical span ONLY when both images share identical pixel dimensions
            same_canvas = extracted["FRONT"]["orig_size"] == extracted[side_v]["orig_size"]
            top_drift = abs(front_box[1] - side_box[1]) if (same_canvas and front_box and side_box) else None
            bot_drift = abs(front_box[3] - side_box[3]) if (same_canvas and front_box and side_box) else None
            span_drift = abs(front_h_frac - side_h_frac) if same_canvas else None

            # Compare normalized anatomical landmark Z heights (neck pinch, head height fraction)
            neck_drift = round(abs(front_lm["neck_pinch_z"] - side_lm["neck_pinch_z"]), 4)
            head_mid_drift = round(abs(front_lm["head_mid_z"] - side_lm["head_mid_z"]), 4)
            dw_ratio = round(side_lm["width_over_H"] / max(1e-6, front_lm["width_over_H"]), 4)

            cross_view[f"FRONT_{side_v}"] = {
                "same_canvas_size": same_canvas,
                "frame_top_drift": round(top_drift, 4) if top_drift is not None else None,
                "frame_bottom_drift": round(bot_drift, 4) if bot_drift is not None else None,
                "frame_span_drift": round(span_drift, 4) if span_drift is not None else None,
                "neck_z_drift": neck_drift,
                "head_mid_z_drift": head_mid_drift,
                "depth_to_width_ratio": dw_ratio,
            }

            if same_canvas and span_drift is not None and (top_drift > frame_height_drift_tol or bot_drift > frame_height_drift_tol):
                add_finding(
                    "ref.cross_view_frame_alignment", "WARNING", "FAIL", f"FRONT_{side_v}",
                    {"top_drift": round(top_drift, 4), "bottom_drift": round(bot_drift, 4)},
                    f"<= {frame_height_drift_tol}",
                    f"Tight-crop and align {side_v} top/feet to FRONT before placing REF empties.",
                )

            if neck_drift > landmark_drift_tol:
                add_finding(
                    "ref.cross_view_landmark_drift", "BLOCKER", "FAIL", f"FRONT_{side_v}",
                    {"neck_z_drift": neck_drift, "front_neck_z": front_lm["neck_pinch_z"], "side_neck_z": side_lm["neck_pinch_z"]},
                    f"<= {landmark_drift_tol}",
                    f"FRONT and {side_v} disagree on head/neck proportion by {neck_drift*100:.1f}% H; fix or re-align references before sculpting 3D.",
                )
            else:
                add_finding(
                    "ref.cross_view_landmark_drift", "BLOCKER", "PASS", f"FRONT_{side_v}",
                    {"neck_z_drift": neck_drift}, f"<= {landmark_drift_tol}", "",
                )

            if dw_ratio < 0.15 or dw_ratio > 1.80:
                add_finding(
                    "ref.depth_width_sanity", "BLOCKER", "FAIL", f"FRONT_{side_v}",
                    {"depth_to_width_ratio": dw_ratio}, "0.15 <= D/W <= 1.80",
                    f"{side_v} depth-to-FRONT-width ratio ({dw_ratio}) is implausible for a single 3D subject; check crop or pose mismatch.",
                )
            else:
                add_finding(
                    "ref.depth_width_sanity", "BLOCKER", "PASS", f"FRONT_{side_v}",
                    {"depth_to_width_ratio": dw_ratio}, "0.15 <= D/W <= 1.80", "",
                )

    # 4. Single-view 3D warning (never claim 3D match from 1 picture)
    has_front_or_back = ("FRONT" in norm_refs) or ("BACK" in norm_refs)
    has_side = ("LEFT" in norm_refs) or ("RIGHT" in norm_refs)
    if not (has_front_or_back and has_side):
        add_finding(
            "ref.multi_view_coverage", "WARNING", "FAIL", "SET",
            {"views": sorted(norm_refs.keys())}, "at least FRONT/BACK + LEFT/RIGHT",
            "Only one orthogonal axis supplied; you can measure that view's outline only, never claim a 1:1 match in 3D.",
        )

    overlay_written = ""
    if overlay_path:
        overlay_written = _write_alignment_overlay(extracted, landmarks, overlay_path)

    blockers = [f for f in findings if f["severity"] == "BLOCKER" and f["status"] == "FAIL"]
    warnings = [f for f in findings if f["severity"] == "WARNING" and f["status"] == "FAIL"]
    verdict = "FAIL" if blockers else ("WARN" if warnings else "PASS")

    views_summary = {
        v: {
            "path": info["path"],
            "orig_size": info["orig_size"],
            "figure_px_tall": info["figure_px_tall"],
            "figure_px_wide": info["figure_px_wide"],
            "fill_ratio": info["fill_ratio"],
            "has_transparency": info["has_transparency"],
            "bg_spread": info["bg_spread"],
        }
        for v, info in extracted.items()
    }

    return {
        "gate": "G0_REFERENCE_BLUEPRINTS",
        "mode": mode,
        "verdict": verdict,
        "blocker_count": len(blockers),
        "warning_count": len(warnings),
        "views": views_summary,
        "reference_pairs": reference_pairs,
        "cross_view": cross_view,
        "landmarks": landmarks,
        "recommended_gated_views": gated_views,
        "ungated_views": ungated_views,
        "overlay_path": overlay_written,
        "blockers": blockers,
        "warnings": warnings,
        "checks": findings,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Gate G0: Pre-3D orthographic reference blueprint validator.")
    for v in VALID_VIEWS:
        p.add_argument(f"--{v.lower()}", dest=v, default=None, help=f"Path to {v} reference picture")
    p.add_argument("--mode", choices=("paint", "blockout"), default="paint")
    p.add_argument("--parity-threshold", type=float, default=0.98)
    p.add_argument("--landmark-tol", type=float, default=0.06)
    p.add_argument("--out", default=None, help="Optional JSON report path")
    p.add_argument("--overlay", default=None, help="Optional alignment overlay PNG path")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    refs = {v: getattr(args, v) for v in VALID_VIEWS if getattr(args, v)}
    if not refs:
        print("Error: supply at least one of --front, --back, --left, --right, --top", file=sys.stderr)
        return 2
    report = check_blueprints(
        refs,
        mode=args.mode,
        parity_threshold=args.parity_threshold,
        landmark_drift_tol=args.landmark_tol,
        overlay_path=args.overlay,
    )
    text = json.dumps(report, indent=2)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
    print(text)
    return 0 if report["verdict"] != "FAIL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
