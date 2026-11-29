import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE_MD = ROOT / "skill" / "blender-character" / "references" / "sculpt-brushes-guide.md"
CHECK_PY = ROOT / "skill" / "blender-character" / "scripts" / "sculpt_brushes_check.py"

REQUIRED_KEYS = {
    "clip_id", "start", "end", "stage", "step",
    "action", "tool", "settings", "view", "why",
    "reader_equivalent", "confidence",
}
VALID_STAGES = {
    "01-concept-and-references", "02-blockout", "03-sculpt-face", "04-sculpt-body",
    "05-clothes-accessories", "06-retopology", "07-uv", "08-hair",
    "09-shading-texturing", "10-rigging-posing", "rig-for-animation", "11-lighting-presenting",
}
PRIVATE_RE = re.compile(
    r"C:\\Users|newbi|Timothy|af\.mil|game-engine|sector-genesis|SkyDrift|Soundcloud|blender-content-creator",
    re.I,
)


def test_sculpt_brushes_guide_python_blocks_parse_and_match_checker():
    text = GUIDE_MD.read_text(encoding="utf-8")
    assert not PRIVATE_RE.search(text)
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    assert len(blocks) == 6
    for block in blocks:
        ast.parse(block)

    checker_src = CHECK_PY.read_text(encoding="utf-8")
    ast.parse(checker_src)
    for needle in (
        "def silhouette_grab(",
        "def ortho_slab_grab(",
        "def planar_scrape_fill(",
        "def multiplane_scrape(",
        "def tangential_slide_relax(",
        "def assign_anatomical_face_sets(",
        "def face_set_pose_bend(",
        "def open_cuff_multires_setup(",
        "def boundary_cuff_deform(",
        "def cloth_tension_fan(",
        "def cloth_pinch_seam(",
        "def tufted_button_dimple(",
    ):
        assert any(needle in b for b in blocks), f"missing {needle} in {GUIDE_MD.name}"


def test_grant_abbitt_annotations_cover_all_82_sheets():
    ann_dir = ROOT / "annotations" / "5-mNgCpEkCI"
    jsonl_files = sorted(ann_dir.glob("*.jsonl"))
    assert jsonl_files
    seen_clips = set()
    for jf in jsonl_files:
        raw = jf.read_text(encoding="utf-8")
        assert not PRIVATE_RE.search(raw), f"private path leaked in {jf}"
        for line in raw.splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            assert set(row.keys()) == REQUIRED_KEYS
            assert row["clip_id"].startswith("5-mNgCpEkCI-")
            assert 0.0 <= float(row["start"]) <= float(row["end"])
            assert row["stage"] in VALID_STAGES
            assert isinstance(row["step"], int) and row["step"] >= 1
            assert isinstance(row["settings"], dict)
            assert row["confidence"] in {"seen", "inferred"}
            seen_clips.add(row["clip_id"])
    assert len(seen_clips) == 82
