"""Magnet pocket gauge: a strip of labelled through-holes, one size each.

Small holes print undersized on FDM, so the right pocket is found by test,
not by the magnet's nominal size. Through-holes: press a magnet in from the
top; if it drops straight through, that size is too loose. Push it back out
with a pen from below. Each hole has its diameter engraved beside it.
Prints as modelled (Z=0 on the bed).

Run: python lib/fit_tests/magnet_gauge.py   -> build/magnet_gauge/magnet_gauge.stl
"""
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]

# ============================================================
# PARAMETERS (mm)
# ============================================================
bores = (4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 5.0, 5.1, 5.2)
per_row = 5
pitch_x = 9.0            # hole to hole
row_pitch = 11.0
thick = 3.0              # deeper than a 2 mm magnet, so it can sit flush or below
margin = 3.0
label_h = 2.8            # engraved text height
label_depth = 0.4
label_dy = 4.6           # label centre below the hole centre
corner_r = 2.0


def make(bores=bores):
    rows = -(-len(bores) // per_row)
    w = (per_row - 1) * pitch_x + 2 * (max(bores) / 2 + margin)
    h = rows * row_pitch + 2 * margin
    g = (cq.Workplane("XY").rect(w, h).extrude(thick)
         .edges("|Z").fillet(corner_r).faces(">Z").edges().chamfer(0.4))
    for i, d in enumerate(bores):
        r, c = divmod(i, per_row)
        x = (c - (per_row - 1) / 2) * pitch_x
        y = ((rows - 1) / 2 - r) * row_pitch + (label_dy - 1.2) / 2
        g = g.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(thick))
        txt = (cq.Workplane("XY").workplane(offset=thick - label_depth)
               .center(x, y - label_dy)
               .text(f"{d:.1f}", label_h, label_depth + 0.1, kind="bold",
                     halign="center", valign="center"))
        g = g.cut(txt)
    return g


if __name__ == "__main__":
    out = ROOT / "build" / "magnet_gauge"
    out.mkdir(parents=True, exist_ok=True)
    m = make()
    assert m.solids().size() == 1 and m.val().isValid()
    cq.exporters.export(m, str(out / "magnet_gauge.stl"), tolerance=0.01, angularTolerance=0.1)
    bb = m.val().BoundingBox()
    print(f"magnet gauge {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}, bores {bores[0]}-{bores[-1]}")
