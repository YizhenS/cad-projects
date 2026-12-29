# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "opencv-python-headless", "manifold3d", "shapely", "trimesh", "lxml", "networkx", "scipy"]
# ///
"""Photo plate: put an item on it, take a photo from above, read the sizes with measure.py.

PRINTS FACE DOWN: the black pattern is flush in the first two layers, so items lie flat and nothing shines.
Run: uv run plate.py        STLs, picture of the face
     uv run plate.py slice  also the Bambu project and a test slice
"""
import sys
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import layout as L

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/photo-plate"
sys.path.insert(0, str(HERE.parents[1] / "lib"))

# ===== PARAMETERS (mm) =====
corner_r = 6.0
ink = 0.4                         # depth of the black pattern: two layers
edge = 0.3                        # first layer pulled in, against a squished edge
line = 0.8                        # ruler lines
tick = {5: 2.0, 10: 3.0, 50: 4.2} # length by spacing
tower = ("60", "234")             # prime tower, in the free strip behind the plate
orange, black = "#F17B2B", "#000000"
filaments = ["Bambu PLA Matte @BBL P2S", "Bambu PLA Basic @BBL P2S"]


def pattern():
    fx, fy = L.FIELD[0] / 2, L.FIELD[1] / 2
    marks = [box(*c).buffer(.01, join_style=2) for i in range(len(L.CENTERS)) for c in L.cells(i)]
    # rulers just outside the clear area, bottom and left; the line's inner edge is the edge of the clear area
    rule = [box(-90 - line / 2, -fy - line, 90 + line / 2, -fy), box(-fx - line, -70 - line / 2, -fx, 70 + line / 2)]
    for v in range(-90, 91, 5):
        n = tick[next(k for k in (50, 10, 5) if v % k == 0)]
        rule.append(box(v - line / 2, -fy - n, v + line / 2, -fy))
        if abs(v) <= 70: rule.append(box(-fx - n, v - line / 2, -fx, v + line / 2))
    return unary_union(marks + rule)


def ext(g, a, b):
    ring = lambda r, up: np.array(r.coords)[:-1][::1 if r.is_ccw == up else -1]
    cs = mf.CrossSection()
    for p in getattr(g, "geoms", [g]): cs += mf.CrossSection([ring(p.exterior, True), *[ring(r, False) for r in p.interiors]])
    return cs.extrude(b - a).translate((0, 0, a))


def to_tm(m):
    g = m.to_mesh()
    return trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)


if __name__ == "__main__":
    BUILD.mkdir(parents=True, exist_ok=True)
    face = pattern()
    flip = lambda g: affinity.scale(g, -1, 1, origin=(0, 0))          # face down on the bed
    out = box(-L.W / 2, -L.H / 2, L.W / 2, L.H / 2).buffer(-corner_r).buffer(corner_r, quad_segs=24)
    ink_m = ext(flip(face), 0, ink)
    body = ext(out.buffer(-edge), 0, .2) + ext(out, .2, L.T) - ink_m
    assert face.within(box(-L.W / 2, -L.H / 2, L.W / 2, L.H / 2).buffer(-2)) and (body ^ ink_m).volume() < 1e-3
    assert not face.intersects(box(-L.FIELD[0] / 2, -L.FIELD[1] / 2, L.FIELD[0] / 2, L.FIELD[1] / 2).buffer(-.01))
    parts = {"plate": to_tm(body), "markers": to_tm(ink_m)}
    for n, m in parts.items():
        assert m.is_watertight, n
        m.export(BUILD / f"{n}.stl"); print(n, m.extents.round(2), round(m.volume / 1000, 1), "cm3")
    thin = face.difference(face.buffer(-.39).buffer(.4))
    print("pattern thinner than 0.8 mm:", round(thin.area, 2), "mm2")
    if "slice" in sys.argv:
        from bambu_project import make_project
        from plate_3mf import write_color_plate
        raw = BUILD / "_raw.3mf"
        write_color_plate(raw, {"photo plate (face down)": [("plate", parts["plate"], 1), ("markers", parts["markers"], 2)]})
        make_project(raw, BUILD / "photo_plate.3mf", [orange, black], filaments=filaments, sparse_infill_density="15%",
                     sparse_infill_pattern="gyroid", enable_support="0", enable_prime_tower="1",
                     wipe_tower_x=[tower[0]], wipe_tower_y=[tower[1]], prime_tower_width="60", prime_tower_rib_wall="0")
        raw.unlink()
