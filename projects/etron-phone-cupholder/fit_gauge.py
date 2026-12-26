"""Numbered gauge that plugs into the printed fit_lower piece, to measure the console opening.

Outline = narrowest opening from the LiDAR scan (z 155-195), set back by `inset`.
Frame: +X dash, +Y driver side, Z=0 plug bottom (same as model.py). Exported upside down.
"""
from pathlib import Path
import cadquery as cq
# ===== PARAMETERS (mm) =====
scan = [(94, -49), (93, 3), (92, 27), (89, 50), (82, 72), (75, 96), (69, 112), (27, 108), (-44, 101),
        (-110, 92), (-125, 88), (-125, -56), (-95, -56), (6, -53)]   # rear edge = armrest front
inset, corner_r = 5.0, 8.0
top_z, rim_z = 171.4, 100.0          # old top height; rim of the lower piece
plate_t, frame_w = 2.4, 13.0
leg_x, leg_w, leg_t = (-60.0, 60.0), 18.0, 4.0
in_y, tab_clear, tab_t, tab_len = 41.05, 0.4, 1.8, 8.0   # inside of the lower tube
# ===== MODEL =====
def outline(d, h): return cq.Workplane("XY").polyline(scan).close().offset2D(-d, "intersection").extrude(h)
full = outline(inset, plate_t)
full = full.edges(cq.selectors.BoxSelector((-130, -60, -1), (-115, 100, 9))).edges("|Z").fillet(corner_r)
g = full.cut(outline(inset + frame_w, plate_t))
for x in leg_x:
    g = g.union(full.intersect(cq.Workplane("XY").box(leg_w, 400, plate_t, centered=(True, True, False)).translate((x, 0, 0))))
g = g.translate((0, 0, top_z - plate_t))
for x in leg_x:
    for s in (-1, 1):
        yo = in_y - tab_clear
        leg = cq.Workplane("XY").box(leg_w, leg_t, top_z - rim_z - .5, centered=(True, True, False)).translate((x, s*(yo - tab_t + leg_t/2), rim_z))
        tab = cq.Workplane("XY").box(leg_w, tab_t, tab_len + 1, centered=(True, True, False)).translate((x, s*(yo - tab_t/2), rim_z - tab_len))
        g = g.union(leg).union(tab)
# numbers, clockwise from the front right, read from above
marks = {1: (82, -37), 2: (81, 0), 3: (79, 38), 4: (69, 72), 5: (59, 97), 6: (20, 96), 7: (-30, 91),
         8: (-85, 84), 9: (-113, 55), 10: (-113, -22), 11: (-85, -44.5), 12: (-20, -42.5), 13: (35, -41)}
for n, (x, y) in marks.items():
    t = cq.Workplane("XY").text(str(n), 8, 0.8, kind="bold").rotate((0, 0, 0), (0, 0, 1), -90).translate((x, y, top_z - .8))
    g = g.cut(t)
if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2]/"build/etron-phone-cupholder/fit_gauge.stl"
    assert g.val().isValid() and g.solids().size() == 1
    b = g.val().BoundingBox(); print("size", round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1), "cm3", round(g.val().Volume()/1000, 1))
    cq.exporters.export(g, str(out.with_name("_gauge_in_place.stl")), tolerance=.02, angularTolerance=.1)
    cq.exporters.export(g.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, top_z)), str(out), tolerance=.02, angularTolerance=.1)
