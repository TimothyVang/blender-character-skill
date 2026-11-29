import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTE_MD = ROOT / "skill" / "blender-character" / "references" / "creature-paleoart-route.md"
CHECK_PY = ROOT / "skill" / "blender-character" / "scripts" / "creature_route_check.py"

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


def test_creature_route_python_blocks_parse_and_match_checker():
    text = ROUTE_MD.read_text(encoding="utf-8")
    assert not PRIVATE_RE.search(text)
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    assert len(blocks) == 12
    for block in blocks:
        ast.parse(block)

    checker_src = CHECK_PY.read_text(encoding="utf-8")
    ast.parse(checker_src)
    for needle in (
        "def skeletal_ref_planes(",
        "def crease_and_bolster_folds(",
        "def reptile_eye_assembly(",
        "def assign_longitudinal_udims(",
        "def theropod_creature_rig(",
        "def attach_creature_fuzz(",
        "def spline_ik_tentacle_rig(",
        "def add_volume_support_bones(",
        "def add_stretchy_tongue_and_flap_ik(",
        "def build_hooked_saliva_rig(",
        "def serpentine_leviathan_rig(",
        "def bake_serpentine_follow_leader(",
        "def add_fascia_web_and_zone_groom(",
        "def layer_creature_life_and_shake(",
    ):
        assert any(needle in b for b in blocks), f"missing {needle} in {ROUTE_MD.name}"


def test_creature_video_annotations_cover_all_six_videos():
    expected_clip_counts = {
        "GHAV51igy9c": 30,
        "W6IeDnLGFOo": 39,
        "JFP8bHHUUo4": 18,
        "dumnJ78SicI": 6,
        "VRjQHAowu6o": 8,
        "7dKxq7KWQAs": 26,
    }
    for vid, expected_clips in expected_clip_counts.items():
        ann_dir = ROOT / "annotations" / vid
        jsonl_files = sorted(ann_dir.glob("*.jsonl"))
        assert jsonl_files, f"no jsonl files in {ann_dir}"
        seen_clips = set()
        total_rows = 0
        for jf in jsonl_files:
            raw = jf.read_text(encoding="utf-8")
            assert not PRIVATE_RE.search(raw), f"private path leaked in {jf}"
            for line in raw.splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                assert set(row.keys()) == REQUIRED_KEYS
                assert row["clip_id"].startswith(f"{vid}-")
                assert 0.0 <= float(row["start"]) <= float(row["end"])
                assert row["stage"] in VALID_STAGES
                assert isinstance(row["step"], int) and row["step"] >= 1
                assert isinstance(row["settings"], dict)
                assert row["confidence"] in {"seen", "inferred"}
                seen_clips.add(row["clip_id"])
                total_rows += 1
        assert len(seen_clips) == expected_clips, f"{vid}: expected {expected_clips} clips, got {len(seen_clips)}"
        assert total_rows >= expected_clips * 2
