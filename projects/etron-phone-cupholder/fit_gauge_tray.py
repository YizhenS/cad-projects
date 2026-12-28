"""Two test pieces, one trip: the one-piece gauge with an open corner (3-6), and a
key/AirPods tray that plugs into it over the 12V charger.

The tray hooks over the strip beside it: lips drop behind the strip on both sides of the front
bar (sets x), feet lean on the gauge body below (stops it tipping). With the tray in, the outer
edge is the same as fit_gauge_onepiece.py, so gaps 1-13 mean the same.
PRINT BOTH UPSIDE DOWN (exported that way), no supports.
"""
from pathlib import Path
import cadquery as cq
import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import Polygon, box
import fit_gauge_onepiece as G
import layout_v3 as L

# ===== PARAMETERS (mm) =====
under_z, floor_t = 124.0, 1.2     # tray underside; charger estimated at 109 (scan) to 120 (user)
wall = 1.28                       # 3 lines
floor_x, floor_slope = 35.0, 10.0 # floor stops here, open toward the dash; 45 deg edges shorten the bridge
clear = 0.4
flange_t, flange_x1 = 2.4, 74.0   # flange sits on top of the strip, stops before number 3
strip_y0 = G.spine_y - G.spine_w / 2      # 36.5, inner edge of the strip
lip_t, lip_h, lip_w = 1.8, 8.0, 22.0
body_y = 41.91                    # driver-side face of the gauge body
feet_x, foot_t = (14.0, 72.0), 1.8
tray_marks = {4: (67, 44), 5: (52, 44), 6: (18, 44)}

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/etron-phone-cupholder"
MF, top = mf.Manifold, G.top_z


def ext(p, a, b):
    c = np.array(p.exterior.coords)[:-1]
    return mf.CrossSection([c if p.exterior.is_ccw else c[::-1]]).extrude(b - a).translate((0, 0, a))
def cube(x0, x1, y0, y1, z0, z1): return MF.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def number(n, x, y, z):
    return G.cq_mf(cq.Workplane("XY").text(str(n), G.text_h, 2, kind="bold").rotate((0, 0, 0), (0, 0, 1), -90)
                   .translate((x, y, z - G.text_d)))


outer = Polygon(G.scan).buffer(-G.inset, join_style=2).intersection(box(G.rear_x, -200, 200, 200))
region = box(L.split_x + 1, L.left, 200, 200)
pocket = outer.buffer(-wall, join_style=2).intersection(region)
shell = outer.intersection(pocket.buffer(wall, join_style=2))
tx0, ty0 = shell.bounds[0], shell.bounds[1]

# ===== GAUGE with the corner opened =====
strip = ext(outer.intersection(box(tx0 - 14, strip_y0, 200, ty0 - clear)), top - G.plate_t, top)
gauge = G.part + strip
gauge -= cube(tx0 - clear, 200, ty0 - clear, 200, under_z - 5, top + 1)          # tray space, old 4-6 edge
gauge -= cube(G.rib_x[1] - 2, G.rib_x[1] + 2, body_y, 200, 100, top - G.plate_t) # front brace was in the way
for x in feet_x:                  # notches that let the tray's feet pass on the way in
    gauge -= cube(x - foot_t/2 - clear, x + foot_t/2 + clear, body_y + .1, ty0, top - G.plate_t - 1, top + 1)
gauge -= number(3, *G.marks[3], top)

# ===== TRAY =====
void = ext(pocket, under_z + floor_t + floor_slope, top + 9)
void += MF.batch_hull([ext(pocket.buffer(-floor_slope, join_style=2), under_z + floor_t, under_z + floor_t + .01),
                       ext(pocket, under_z + floor_t + floor_slope, under_z + floor_t + floor_slope + .01)])
void += ext(pocket.intersection(box(floor_x, 0, 200, 200)), under_z - 1, top + 9)
zt = top + flange_t
lip_y1 = strip_y0 - clear
tray = ext(shell, under_z, zt) + cube(tx0, flange_x1, lip_y1 - lip_t, ty0 + .5, top, zt)
bar0, bar1 = G.rib_x[1] - G.bar_w / 2, G.rib_x[1] + G.bar_w / 2
for a, b in ((bar0 - clear - lip_w, bar0 - clear), (bar1 + clear, bar1 + clear + lip_w)):
    tray += cube(a, b, lip_y1 - lip_t, lip_y1, top - lip_h, top + .5)
reach = ty0 - (body_y + clear)
for x in feet_x:
    p = [(ty0 + .3, under_z), (ty0 - reach, under_z), (ty0 - reach, under_z + 2), (ty0 + .3, under_z + 2 + reach + .3)]
    tray += MF.hull_points(np.array([(u, y, z) for u in (x - foot_t/2, x + foot_t/2) for y, z in p], float))
tray -= void
for n, (x, y) in tray_marks.items(): tray -= number(n, x, y, zt)


def finish(part, h, name):
    m = part.rotate((180, 0, 0)).translate((0, 0, h)).simplify(.002)
    g = m.to_mesh(); tm = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert tm.is_watertight and len(m.decompose()) == 1, (name, [round(q.volume(), 2) for q in m.decompose()])
    prev = m.slice(.1)
    for z in np.arange(.36, tm.extents[2], .24):
        s = m.slice(z)
        for r in s.decompose():
            if (r ^ prev).area() < .01 and r.area() > .2: print("  UNSUPPORTED", name, round(z, 2), r.bounds())
        new = (s - prev.offset(.6, mf.JoinType.Round, 2., 24)).area()
        if new > 30: print("  bridge/overhang", name, "at print z", round(z, 2), round(new), "mm2")
        prev = s
    print(name, tm.extents.round(1), "g solid", round(tm.volume * 1.24e-3)); tm.export(BUILD / f"{name}.stl")


if __name__ == "__main__":
    for z in (5, 40, 66, 80, 98):
        assert abs(gauge.slice(z).hull().area() - G.lower.slice(z).hull().area()) < 1, z
    print("overlap when plugged in, mm3:", round((gauge ^ tray).volume(), 4))
    for n, d in {"+x": (.6, 0, 0), "-x": (-.6, 0, 0), "+y": (0, .6, 0), "-y": (0, -.6, 0), "down": (0, 0, -.2)}.items():
        print("  moved", n, "blocked by", round((gauge ^ tray.translate(d)).volume(), 2), "mm3")
    print("  overlap while lifting out:", max(round((gauge ^ tray.translate((0, 0, h))).volume(), 4) for h in np.arange(0, 60, 1.)))
    e = (tray.slice(top - 1) + gauge.slice(top - 1)).hull(); f = G.part.slice(top - 1).hull()
    print("outer edge vs one-piece gauge, mm2:", round((e - f).area() + (f - e).area(), 2))
    finish(gauge, top, "gauge_open_corner"); finish(tray, zt, "tray_plug")
    both = []
    for p in (gauge, tray):
        g = p.to_mesh(); both.append(trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts))
    trimesh.util.concatenate(both).export(BUILD / "_gauge_and_tray.stl")
