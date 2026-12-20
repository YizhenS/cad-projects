"""Slot-width test for US quarters (24.26 x 1.75 mm, US Mint). Prints as exported, no supports."""
from pathlib import Path
import cadquery as cq
coin_d, coin_t = 24.26, 1.75
widths = [1.9, 2.0, 2.1, 2.2, 2.3]   # slot widths to try, numbered 1-5
slot_l, slot_depth, floor, rib, end = coin_d + 0.8, 14.0, 2.0, 1.8, 3.0
label_w = 9.0
W = sum(widths) + rib*(len(widths) - 1) + 2*end
H = floor + slot_depth
b = cq.Workplane("XY").box(slot_l + 2*end + label_w, W, H, centered=False).edges("|Z").fillet(2)
y = end
for i, w in enumerate(widths, 1):
    s = cq.Workplane("XY").box(slot_l, w, slot_depth + 1, centered=False).translate((end, y, floor))
    lead = (cq.Workplane("YZ").polyline([(y - .4, H + .01), (y + w + .4, H + .01), (y + w, H - .6), (y, H - .6)]).close()
            .extrude(slot_l).translate((end, 0, 0)))
    b = b.cut(s).cut(lead)
    n = cq.Workplane("XY").text(str(i), 3.8, .6, kind="bold").translate((end + slot_l + end/2 + label_w/2, y + w/2, H - .6))
    b = b.cut(n)
    y += w + rib
if __name__ == "__main__":
    assert b.val().isValid() and b.solids().size() == 1
    bb = b.val().BoundingBox(); print("size", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), "cm3", round(b.val().Volume()/1000, 1), "coin sticks out", round(coin_d - slot_depth, 1))
    out = Path(__file__).resolve().parents[2]/"build/etron-phone-cupholder/coin_test.stl"
    cq.exporters.export(b, str(out), tolerance=.02, angularTolerance=.1)
