"""One-piece measuring gauge: the proven fit_lower shape + numbered plate, fused.

Replaces fit_gauge.py (its legs could slide front/back in the lower part).
Frame: +X dash, +Y driver side, Z=0 plug bottom (same as model.py).
PRINT UPSIDE DOWN (exported that way): numbered plate on the bed, no supports.
"""
from pathlib import Path
import tempfile
import cadquery as cq
import manifold3d as mf
import numpy as np
import trimesh
from fit_gauge import scan

# ===== PARAMETERS (mm) =====
top_z, rim_z = 171.4, 100.0       # planned top height; rim of fit_lower
wall = 0.86                       # 2 lines, same as fit_lower
inset, corner_r = 5.0, 8.0        # plate set back from the scanned opening
rear_x = -108.0                   # rear edge; was -120, too close to the armrest
plate_t, frame_w = 2.4, 13.0
front_top_x = 83.0                # front wall leans back from 99 at the rim to this at the plate
rib_x, bar_w = (-33.0, 33.0), 10.0
spine_y, spine_w = 41.5, 10.0     # plate strip above the driver-side wall
fin_out = 44.0                    # 45 deg braces under the driver-side overhang
win_top, win_v = 161.0, 138.0     # wall windows: straight part, then a 45 deg V
text_h, text_d = 8.0, 0.8
marks = {1: (82, -37), 2: (81, 0), 3: (79, 38), 4: (69, 72), 5: (59, 97), 6: (20, 96), 7: (-30, 91),
         8: (-80, 84.5), 9: (-101.5, 55), 10: (-101.5, -22), 11: (-80, -44), 12: (-20, -42.5), 13: (35, -41)}

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/etron-phone-cupholder/fit_gauge_onepiece.stl"
MF = mf.Manifold


def to_mf(tm):
    return MF(mf.Mesh(np.asarray(tm.vertices, np.float32), np.asarray(tm.faces, np.uint32)))


def cq_mf(w):
    with tempfile.TemporaryDirectory() as d:
        cq.exporters.export(w, d + "/p.stl", tolerance=0.02, angularTolerance=0.1)
        return to_mf(trimesh.load(d + "/p.stl"))


def ext(cs, za, zb): return cs.extrude(zb - za).translate((0, 0, za))
def inner(cs): return cs.offset(-wall, mf.JoinType.Round, 2.0, 64)
def yz(p, xa, xb): return MF.hull_points(np.array([(x, y, z) for x in (xa, xb) for y, z in p], float))
def xz(p, ya, yb): return MF.hull_points(np.array([(x, y, z) for y in (ya, yb) for x, z in p], float))
def window(c, w):  # 45 deg V toward the rim, so it prints upside down without supports
    return [(c - w/2, win_top), (c + w/2, win_top), (c + w/2, win_v), (c, win_v - w/2), (c - w/2, win_v)]


# ===== PLATE =====
def outline(d):
    cut = cq.Workplane("XY").box(400, 400, 20, centered=(False, True, True)).translate((rear_x + d - inset, 0, 0))
    return cq.Workplane("XY").polyline(scan).close().offset2D(-d, "intersection").extrude(plate_t).intersect(cut)


full = outline(inset)
full = full.edges(cq.selectors.BoxSelector((rear_x - 1, -60, -1), (rear_x + 1, 100, 9))).edges("|Z").fillet(corner_r)
plate = full.cut(outline(inset + frame_w))
for x in rib_x:
    plate = plate.union(full.intersect(cq.Workplane("XY").box(bar_w, 400, 20).translate((x, 0, 0))))
plate = plate.union(full.intersect(cq.Workplane("XY").box(400, spine_w, 20).translate((0, spine_y, 0))))
for n, (x, y) in marks.items():
    plate = plate.cut(cq.Workplane("XY").text(str(n), text_h, 2, kind="bold")
                      .rotate((0, 0, 0), (0, 0, 1), -90).translate((x, y, plate_t - text_d)))
assert plate.solids().size() == 1
plate = cq_mf(plate).translate((0, 0, top_z - plate_t))

# ===== BODY =====
lower = to_mf(trimesh.load(HERE / "exports/fit_lower.stl"))
rim = lower.slice(rim_z - 0.05).hull()
x0, y0, x1, y1 = rim.bounds()
z_in = top_z - plate_t + 0.2                       # walls run slightly into the plate
top = rim.translate((-x0, 0)).scale(((front_top_x - x0) / (x1 - x0), 1)).translate((x0, 0))


def loft(a, b): return MF.batch_hull([ext(a, rim_z - 0.05, rim_z), ext(b, z_in - 0.05, z_in)])


solid = loft(rim, top)
cavity = MF.batch_hull([ext(inner(rim), rim_z - 1, rim_z), ext(inner(top), z_in, z_in + 1)])
skin = solid - cavity
for c, w in ((-66, 40), (0, 40), (58, 30)):
    skin -= xz(window(c, w), -60, 60)
skin -= yz(window(0, 46), -120, 120)
braces = MF()
for x in rib_x:
    a, b = x - wall/2, x + wall/2
    braces += (yz([(-60, 88), (60, 88), (60, z_in), (-60, z_in)], a, b) ^ (solid + (lower.hull() ^ ext(rim, 80, rim_z)))) - yz(window(0, 50), a - 1, b + 1)
    braces += yz([(y1 - wall/2, z_in), (y1 + fin_out, z_in), (y1 - wall/2, z_in - fin_out - wall/2)], a, b)
part = plate + skin + braces + lower

# ===== CHECKS + EXPORT =====
if __name__ == "__main__":
    assert len(part.decompose()) == 1
    for z in (5, 40, 66, 80, 98):                  # the in-bin part must stay exactly what fit the car
        a, b = part.slice(z).hull(), lower.slice(z).hull()
        assert abs(a.area() - b.area()) < 1, z
    m = part.rotate((180, 0, 0)).translate((0, 0, top_z)).simplify(0.002)
    g = m.to_mesh()
    tm = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert tm.is_watertight
    n, c, ar = tm.face_normals, tm.triangles_center, tm.area_faces
    bad = (n[:, 2] < -np.sin(np.radians(50))) & (c[:, 2] > 0.3)
    print("size", tm.extents.round(1), "g PLA", round(tm.volume * 1.24e-3), "gauge past body: front",
          round(x1 - 88.1, 1), "(body in front of plate at the rim)")
    for lo in np.unique(np.floor(c[bad, 2] / 2) * 2):
        q = bad & (np.floor(c[:, 2] / 2) * 2 == lo)
        print(f"  overhang print z {lo:.0f}: {ar[q].sum():.0f} mm2, x {c[q,0].min():.0f}..{c[q,0].max():.0f}, y {c[q,1].min():.0f}..{c[q,1].max():.0f}")
    tm.export(OUT)
    up = tm.copy(); up.apply_transform(trimesh.transformations.rotation_matrix(np.pi, (1, 0, 0))); up.apply_translation((0, 0, top_z))
    up.export(OUT.with_name("_onepiece_in_place.stl"))
