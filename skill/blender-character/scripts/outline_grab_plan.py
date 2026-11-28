"""Plan grab strokes that close the last outline gaps outline_match reports, for one view, from its overlay picture.

outline_match draws each view as a 512 px panel: white where model and picture agree, red where only the picture has
the subject (the model is missing it), blue where only the model does (the model has extra). fit_outline's smooth
warp stops improving on thin limbs, where the red sliver on one edge and the blue on the other average out. These
plans move each edge on its own with sculpt_strokes grab:

  vertex_grabs   one grab per mesh vertex sitting on the outline, from the model's edge to the picture's edge in
                 its own pixel row (gain 0.9). Use first.
  sliver_grabs   one grab per few rows of every red/blue sliver near the mesh, started on the outline between
                 vertices, radius reaching the rings on both sides (gain 0.375 worked; 1.5 and 0.75 overshot).

Keep a round only when the view's IoU rises and the other gated views stay passed; restore the vertex snapshot
otherwise. `geom` comes from running GEOM_CODE (with the object and its `also` list) through exec_python.

Works for FRONT/BACK only (picture x = world x, picture up = world z). Pure numpy + Pillow (+ scipy for slivers);
no Blender needed, so it runs in the MCP client.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

PANEL = 512
LABEL_BOX = (16, 200)  # rows, columns of the "FRONT iou ..." label outline_match writes in white at the top left

GEOM_CODE = """
import bpy, numpy as np
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for n in {names!r}:
    o = bpy.data.objects[n]; me = o.evaluated_get(dg).to_mesh()
    pts.append(np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])); o.evaluated_get(dg).to_mesh_clear()
allp = np.vstack(pts)
ob = bpy.data.objects[{obj!r}]
cv = np.array([(ob.matrix_world @ v.co)[:] for v in ob.data.vertices])
nm = np.array([(ob.matrix_world.to_3x3() @ v.normal).normalized()[:] for v in ob.data.vertices])
result = {{'xmin': float(allp[:,0].min()), 'xmax': float(allp[:,0].max()), 'zmin': float(allp[:,2].min()),
          'zmax': float(allp[:,2].max()), 'verts': cv.round(5).tolist(), 'normals': nm.round(4).tolist()}}
"""


def geom_code(obj: str, also: list[str]) -> str:
    """exec_python code returning the world box of obj + also (what outline_match frames) and obj's verts/normals."""
    return GEOM_CODE.format(names=[obj, *also], obj=obj)


def _masks(overlay: str, panel: int = 0):
    im = np.asarray(Image.open(overlay).convert("RGB")).astype(int)[:, panel * PANEL:(panel + 1) * PANEL]
    white = (im[:, :, 0] > 200) & (im[:, :, 1] > 200) & (im[:, :, 2] > 200)
    red = (im[:, :, 0] > 200) & (im[:, :, 1] < 80) & (im[:, :, 2] < 80)
    blue = (im[:, :, 2] > 200) & (im[:, :, 0] < 80)
    for m in (white, red, blue):
        m[:LABEL_BOX[0], :LABEL_BOX[1]] = False
    return white, red, blue


def _frame(white, blue, geom):
    """Pixel -> world mapping: the model's mask box is the model's world box, at one scale."""
    ys, xs = np.nonzero(white | blue)
    x0, y0 = int(xs.min()), int(ys.min())
    s = (geom["zmax"] - geom["zmin"]) / (ys.max() - y0 + 1)
    return x0, y0, float(s)


def vertex_grabs(overlay: str, geom: dict, gain: float = 0.9, radius: float = 0.01, panel: int = 0) -> list[dict]:
    white, red, blue = _masks(overlay, panel)
    mod, ref = white | blue, white | red
    x0, y0, s = _frame(white, blue, geom)
    out = []
    for v, n in zip(np.array(geom["verts"]), np.array(geom["normals"])):
        if abs(n[0]) < 0.6 or abs(n[1]) > 0.5:
            continue  # not facing sideways, so not on this view's outline
        side = 1 if n[0] > 0 else -1
        px = x0 + (v[0] - geom["xmin"]) / s - 0.5
        row = int(round(y0 + (geom["zmax"] - v[2]) / s - 0.5))
        if not 0 <= row < mod.shape[0]:
            continue
        c = int(round(px))

        def edge(mask):  # last inside pixel walking outwards along `side`
            start = c
            for _ in range(4):
                if 0 <= start < PANEL and mask[row, start]:
                    break
                start -= side
            else:
                return None
            e = start
            while 0 <= e + side < PANEL and mask[row, e + side] and abs(e - c) < 14:
                e += side
            return e

        em, er = edge(mod), edge(ref)
        if em is None or er is None or abs(em - px) > 2.0:
            continue  # the outline here belongs to clothes, hair or hands, not to this vertex
        delta = (er - em) * side
        if delta == 0 or abs(delta) > 6:
            continue
        p = [float(v[0]), float(v[1]), float(v[2])]
        out.append({"brush": "grab", "points": [p, [p[0] + side * delta * s * gain, p[1], p[2]]],
                    "radius": radius, "strength": 1.0})
    return out


def sliver_grabs(overlay: str, geom: dict, gain: float = 0.375, chunk: int = 6, radius: float = 0.025,
                 panel: int = 0) -> list[dict]:
    from scipy import ndimage
    white, red, blue = _masks(overlay, panel)
    x0, y0, s = _frame(white, blue, geom)
    verts = np.array(geom["verts"])
    out = []
    for mask, is_blue in ((blue, True), (red, False)):
        lab, n = ndimage.label(mask, structure=np.ones((3, 3)))  # slivers run diagonally: 8-connected
        for k in range(1, n + 1):
            ky, kx = np.nonzero(lab == k)
            for c0 in range(ky.min(), ky.max() + 1, chunk):
                sel = (ky >= c0) & (ky < c0 + chunk)
                py, px = ky[sel], kx[sel]
                if len(py) == 0:
                    continue
                wx = geom["xmin"] + (px.mean() - x0 + 0.5) * s
                wz = geom["zmax"] - (py.mean() - y0 + 0.5) * s
                d = np.hypot(verts[:, 0] - wx, verts[:, 2] - wz)
                i = int(np.argmin(d))
                if d[i] > radius:
                    continue  # the sliver is on hair, hands, boots or clothes
                l = white[py, np.clip(px - 1, 0, PANEL - 1)].sum() + white[py, np.clip(px - 2, 0, PANEL - 1)].sum()
                r = white[py, np.clip(px + 1, 0, PANEL - 1)].sum() + white[py, np.clip(px + 2, 0, PANEL - 1)].sum()
                inside = -1 if l > r else 1  # +x direction into the model
                width = len(py) / (py.max() - py.min() + 1)
                move = (inside if is_blue else -inside) * width * s * gain
                p = [float(wx), float(verts[i][1]), float(wz)]
                out.append({"brush": "grab", "points": [p, [p[0] + move, p[1], p[2]]], "radius": radius,
                            "strength": 1.0, "snap": True})
    return out
