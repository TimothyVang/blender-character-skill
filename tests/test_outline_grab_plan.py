"""outline_grab_plan reads an outline_match overlay and plans grabs that move the model's edge onto the picture's."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skill" / "blender-character" / "scripts"))
import outline_grab_plan as ogp  # noqa: E402

WHITE, RED, BLUE = (255, 255, 255), (230, 40, 40), (40, 90, 230)


def _overlay(tmp_path, right_edge_colour, label=True):
    """A 2-panel sheet: FRONT panel holds a 100 x 400 px body (x 200..299, y 50..449) whose right edge column is red
    or blue; world box x -0.15..0.15, z 0..1.2, so one pixel is 3 mm."""
    a = np.zeros((512, 1024, 3), np.uint8)
    a[50:450, 200:300] = WHITE
    if right_edge_colour == "red":
        a[50:450, 300:302] = RED  # the picture is 2 px wider: the model misses it
    else:
        a[50:450, 298:300] = BLUE  # the model is 2 px wider than the picture
    img = Image.fromarray(a)
    if label:
        ImageDraw.Draw(img).text((2, 2), "FRONT iou 0.9700 failed", fill=WHITE)
    p = tmp_path / "overlay.png"
    img.save(p)
    return str(p)


def _geom(edge_x):
    # one vertex on the right outline (normal +x) at mid height, one front-facing vertex that must be ignored
    return {"xmin": -0.15, "xmax": 0.15, "zmin": 0.0, "zmax": 1.2,
            "verts": [[edge_x, 0.0, 0.6], [0.0, -0.1, 0.6]], "normals": [[1, 0, 0], [0, -1, 0]]}


def test_vertex_grab_pushes_a_short_edge_out(tmp_path):
    ov = _overlay(tmp_path, "red")
    # model right edge pixel 299 -> world x = -0.15 + (299 - 200 + 0.5) * 0.003
    st = ogp.vertex_grabs(ov, _geom(-0.15 + 99.5 * 0.003), gain=1.0)
    assert len(st) == 1
    (a, b) = st[0]["points"]
    assert abs((b[0] - a[0]) - 2 * 0.003) < 1e-6 and b[1:] == a[1:]


def test_vertex_grab_pulls_an_extra_edge_in(tmp_path):
    ov = _overlay(tmp_path, "blue")
    st = ogp.vertex_grabs(ov, _geom(-0.15 + 99.5 * 0.003), gain=1.0)
    assert len(st) == 1
    (a, b) = st[0]["points"]
    assert abs((b[0] - a[0]) + 2 * 0.003) < 1e-6


def test_vertex_away_from_the_edge_is_left_alone(tmp_path):
    # a side-facing vertex 10 px inside the outline (hidden under clothes in a real overlay) gets no stroke
    ov = _overlay(tmp_path, "red")
    assert ogp.vertex_grabs(ov, _geom(-0.15 + 89.5 * 0.003)) == []


def test_sliver_grab_follows_the_sliver_direction(tmp_path):
    ov = _overlay(tmp_path, "blue")
    st = ogp.sliver_grabs(ov, _geom(-0.15 + 99.5 * 0.003), gain=1.0, radius=0.05)
    assert st, "the sliver next to the vertex must get strokes"
    assert all(s["points"][1][0] < s["points"][0][0] for s in st)  # blue: every move goes inwards (-x)


def test_label_text_does_not_shift_the_frame(tmp_path):
    with_label = ogp.vertex_grabs(_overlay(tmp_path, "red", label=True), _geom(-0.15 + 99.5 * 0.003), gain=1.0)
    without = ogp.vertex_grabs(_overlay(tmp_path, "red", label=False), _geom(-0.15 + 99.5 * 0.003), gain=1.0)
    assert with_label == without
