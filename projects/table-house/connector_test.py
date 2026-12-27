"""Fit test 2: real corners cut out of the house, to try the connectors before the long prints.

1 dot / 2 dots: low house slot, gap 0.15 / 0.25. 3 dots: tower rail. 4 dots: tower hook, for the printed porch.
Run: python projects/table-house/connector_test.py -> build/table-house/fit_test_2_connectors.3mf
"""
import sys
from pathlib import Path

import cadquery as cq
import trimesh

import table_house as t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import marks  # noqa: E402
from bambu_project import make_project  # noqa: E402
from plate_3mf import write_color_plate  # noqa: E402

t.connectors = True
L, Y = 18.0, 24.0                                     # corner size
tower = t.add_hooks(t.add_rails(t.make_tower()[0]))
rail = tower.intersect(t.box(t.TW - L, t.TW + 9, -1, Y, -1, 34))
hook = tower.intersect(t.box(-9, L, -1, Y, -1, 46))
house = t.make_house().translate((t.x_house, 0, 0)).intersect(t.box(t.x_house, t.x_house + 60, -1, 60, -1, 60))
slots = [t.add_slots(house, t.x_house, 1, ys=(t.rail_y,), g=g)
         .intersect(t.box(t.x_house, t.x_house + L, -1, Y, -1, 34)) for g in (0.15, 0.25)]
for s in slots:
    assert t.overlap(s, rail) < 0.01 < t.overlap(s.translate((0.7, 0, 0)), rail)
porch = t.make_porch().translate((t.x_porch, 0, 0))
assert t.overlap(porch, hook) < 0.01 < t.overlap(porch.translate((-0.7, 0, 0)), hook)

plate = {}
dot_x = {1: t.x_house + 11.5, 2: t.x_house + 11.5, 3: t.TW - 9.5, 4: 10.0}
for n, name, p, (x, y) in ((1, "1 dot - house slot, gap 0.15", slots[0], (0, 0)), (2, "2 dots - house slot, gap 0.25", slots[1], (0, 32)),
                           (3, "3 dots - tower rail", rail, (30, 0)), (4, "4 dots - tower hook", hook, (36, 32))):
    p = p.union(marks.cq_dots(n, dot_x[n], 14, t.floor))
    assert p.solids().size() == 1 and p.val().isValid(), name
    bb = p.val().BoundingBox()
    ps = [(name, p)] + ([("break-away post", t.make_posts()[0])] if n == 4 else [])
    plate[name] = []
    for pn, q in ps:
        f = t.OUT / "_tmp.stl"
        cq.exporters.export(q.translate((x - bb.xmin, y - bb.ymin, -bb.zmin)), str(f), tolerance=0.01, angularTolerance=0.1)
        plate[name].append((pn, trimesh.load(f), 1))
        f.unlink()
trimesh.util.concatenate([m for ps in plate.values() for _, m, _ in ps]).export(t.OUT / "fit_test_2_view.stl")
raw = t.OUT / "fit_test_2_parts.3mf"
write_color_plate(raw, plate)
make_project(raw, t.OUT / "fit_test_2_connectors.3mf", ["#3F8E43"], "Bambu PLA Basic @BBL P2S")
raw.unlink()
