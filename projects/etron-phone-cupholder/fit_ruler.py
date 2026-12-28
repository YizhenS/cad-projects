"""Two measuring tools for the car test with fit_gauge_onepiece.stl. Zero is the very end of each.

1 dot  - gap ruler: lay it flat on the gauge plate, push the narrow tip to the wall, read at the plate's edge.
2 dots - depth hook: the charger is under the plate's front corner (points 4-5), out of reach of a straight
         ruler. Thread the foot down through the front window, turn it under the corner, rest the foot on the
         plug or cable, read at the top of the plate.
PRINT FLAT, marks up, no supports. Two colours: the marks start at height `thick`.
"""
from pathlib import Path
import sys
import cadquery as cq
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from bambu_project import make_project
from marks import MARK_H, cq_dots, cq_text
from plate_3mf import write_color_plate

# ===== PARAMETERS (mm) =====
length, width, thick = 135.0, 20.0, 2.4
last, hook_last = 120, 90         # highest marks
tip_w, tip_l = 6.0, 10.0          # narrow tip, so it touches one spot of a slanted wall
stick_w, reach, foot_h = 12.0, 38.0, 6.0   # depth hook: stick width, foot past the stick, foot height
gusset = 6.0
tick_w, edge = 0.5, 0.2           # line width; ticks stop this far inside the edge
tick_1, tick_5, tick_10 = 2.4, 3.4, 4.2
number_h = 4.6
foot = 0.2                        # bottom chamfer, so first-layer squish doesn't move the zero

BUILD = HERE.parents[1] / "build/etron-phone-cupholder"


def bar(x0, x1, y):
    return cq.Workplane("XY").box(x1 - x0, tick_w, MARK_H, centered=(False, True, False)).translate((x0, y, thick))


def size(y): return tick_10 if y % 10 == 0 else tick_5 if y % 5 == 0 else tick_1
def solid(pts): return cq.Workplane("XY").polyline(pts).close().extrude(thick).faces("<Z").edges().chamfer(foot)
def number(y, x): return cq_text(str(y), x, y, thick, number_h).translate((0, 0, 0.01))
def dots(n, x): return cq_dots(n, x, length - 6, thick).translate((0, 0, 0.01))


def ruler_tick(y):
    h, n = (tip_w + (width - tip_w) * min((y - tick_w / 2) / tip_l, 1)) / 2 - edge, size(y)
    if y < tip_l:                 # on the tip the 5 goes right across
        n = h if y == 5 else min(n, h - 0.9)
    return [bar(-h, h, y)] if n >= h else [bar(-h, -h + n, y), bar(h - n, h, y)]


w2, s = width / 2, stick_w
ruler = solid([(-tip_w/2, 0), (tip_w/2, 0), (w2, tip_l), (w2, length), (-w2, length), (-w2, tip_l)])
ruler_marks = [t for y in range(1, last + 1) for t in ruler_tick(y)] + [number(y, 0) for y in range(10, last + 1, 10)] + [dots(1, 0)]
hook = solid([(0, 0), (s + reach, 0), (s + reach, foot_h), (s + gusset, foot_h), (s, foot_h + gusset), (s, length), (0, length)])
hook_marks = [bar(edge, edge + size(y), y) for y in range(1, hook_last + 1)] + [number(y, 8.2) for y in range(10, hook_last + 1, 10)] + [dots(2, s / 2)]


def mesh(w):
    f = BUILD / "_r.stl"
    cq.exporters.export(w, str(f), tolerance=0.01, angularTolerance=0.1)
    m = trimesh.load(f); f.unlink()
    assert m.is_watertight
    return m


if __name__ == "__main__":
    out = {}
    for name, body, marks, x in (("1 dot - gap ruler", ruler, ruler_marks, 0), ("2 dots - depth hook", hook, hook_marks, 20)):
        boxes = [q.BoundingBox() for m in marks for q in m.solids().vals()]
        for i, a in enumerate(boxes):              # no mark may touch another
            for c in boxes[i + 1:]:
                assert a.xmax + .3 < c.xmin or c.xmax + .3 < a.xmin or a.ymax + .3 < c.ymin or c.ymax + .3 < a.ymin, (a.center, c.center)
        pair = [mesh(body), trimesh.util.concatenate([mesh(q) for m in marks for q in m.solids().vals()])]
        for m in pair: m.apply_translation((x, 0, 0))
        out[name] = [(name, pair[0], 1), (name + " marks", pair[1], 2)]
    trimesh.util.concatenate([m for ps in out.values() for _, m, _ in ps]).export(BUILD / "fit_ruler.stl")
    raw = BUILD / "_ruler_raw.3mf"
    write_color_plate(raw, out)
    make_project(raw, BUILD / "fit_ruler.3mf", ["#FFFFFF", "#000000"], initial_layer_print_height="0.2")
    raw.unlink()
