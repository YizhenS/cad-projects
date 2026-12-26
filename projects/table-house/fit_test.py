"""Mini tower to test the glue joint, the roof step and the window pockets.

Same code, wall, clearances and print orientation as the real tower, only
smaller. Two bases compare the joint clearance.
Run: python projects/table-house/fit_test.py -> build/table-house/fit_test_1_plate.3mf
"""
import os
import sys
from pathlib import Path

import cadquery as cq
import trimesh

import table_house as t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import marks  # noqa: E402
from bambu_project import make_project  # noqa: E402
from plate_3mf import write_color_plate  # noqa: E402

EXTRA = 0.10                                   # added clearance per side on the looser base

# shrink the tower; everything that decides a fit stays as in table_house.py
t.TW, t.D, t.z_split, t.z_eave = 60.0, 44.0, 12.0, 48.0
t.z_peak = t.z_eave + t.tower_slope * t.TW / 2
t.lap_t, t.lap_gap = 1.1, 0.15                 # as printed; the house now uses base 2's values
t.slot_z = (-100.0, -70.0)                     # no tissue slot
ROUND, SIDE = (t.TW / 2, 45.0), (t.D / 2, 33.0)


def pockets(p):
    k, g = t.decor_scale, t.recess_gap
    p = p.cut(cq.Workplane("XZ").center(*ROUND).circle(t.round_d * k / 2 + g).extrude(-t.recess))
    return p.cut(cq.Workplane("XY").box(2 * t.recess, t.side_w * k + 2 * g, t.side_h * k + 2 * g)
                 .edges("|X").fillet(t.side_r * k).translate((0, *SIDE)))


def dots_back(n, z):
    """Raised ID dots on the back wall."""
    return (cq.Workplane("XZ", origin=(t.TW / 2, t.D - 0.3, z))
            .pushPoints([((i - (n - 1) / 2) * marks.DOT_GAP, 0) for i in range(n)])
            .circle(marks.DOT_D / 2).extrude(-(marks.MARK_H + 0.3)))


lower, upper = t.make_tower()
lower = lower.cut(t.box(9, t.TW - 9, 9, t.D - 9, -1, t.floor + 1))      # open floor, saves filament
o = t.wall - t.lap_t
rim = (t.box(0, t.TW, 0, t.D, t.z_split, t.z_split + 9)
       .cut(t.box(o + EXTRA, t.TW - o - EXTRA, o + EXTRA, t.D - o - EXTRA, 0, 99)))
loose = lower.cut(rim)
upper = pockets(upper)
roof = t.make_roof()

for name, low in (("tight", lower), ("loose", loose)):
    assert t.overlap(low, upper) < 0.01, name
    slack = t.lap_gap + (EXTRA if name == "loose" else 0)
    assert t.overlap(low.translate((slack - 0.03, 0, 0)), upper) < 0.01 < t.overlap(low.translate((slack + 0.05, 0, 0)), upper)
assert t.overlap(roof, upper) < 0.01
assert t.overlap(roof.translate((0, t.liner_gap + 0.1, 0)), upper) > 0.1 and t.overlap(roof.translate((1, 0, 0)), upper) > 0.1

lower, loose, upper = lower.union(dots_back(1, 6)), loose.union(dots_back(2, 6)), upper.union(dots_back(3, 34))
end = roof.rotate((0, 0, 0), (1, 0, 0), 90)    # stood on its front end, as the real roof
b = end.val().BoundingBox()
end = end.union(marks.cq_dots(4, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), 42.4)
                .translate((t.TW / 2 + 15, -(t.z_peak - 15 * t.tower_slope + t.roof_t * 0.677), b.zmax)))
upper_flat = upper.translate((0, 0, -t.z_split))

plate = {}
for name, p, (x, y) in (("1 dot - base, gap 0.15", lower, (0, 0)), ("2 dots - base, gap 0.25", loose, (0, 55)),
                        ("3 dots - top with window pockets", upper_flat, (70, 0)), ("4 dots - roof", end, (70, 55))):
    assert p.solids().size() == 1 and p.val().isValid(), name
    f = t.OUT / "_tmp.stl"
    cq.exporters.export(p, str(f), tolerance=0.01, angularTolerance=0.1)
    m = trimesh.load(f)
    m.apply_translation(-m.bounds[0] + (x, y, 0))
    plate[name] = [(name, m, 1)]
    print(name, m.extents.round(1))
os.remove(t.OUT / "_tmp.stl")
trimesh.util.concatenate([m for ps in plate.values() for _, m, _ in ps]).export(t.OUT / "fit_test_1_view.stl")
raw = t.OUT / "fit_test_1_parts.3mf"
write_color_plate(raw, plate)
make_project(raw, t.OUT / "fit_test_1_plate.3mf", ["#FFFFFF"], "Bambu PLA Matte @BBL P2S", initial_layer_print_height="0.2")
raw.unlink()
