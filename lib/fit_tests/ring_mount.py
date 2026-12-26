"""Tray for the Adafruit NeoRing-16 RGBW, LEDs facing out of the tray.

The floor is open under the ring, so wires can leave from any solder pad, and
the centre is open for the 1000 uF capacitor. Fix the ring with tape or glue. The ring rests on a raised
ledge at its inner edge and three narrow posts at its outer edge (the pads are
near the outer edge: turn the ring so they fall between posts), `standoff` above the floor, so wires soldered to the back
pads can bend over before going down through the floor slots.
Z=0 is the bed; prints as modelled.

Run: python lib/fit_tests/ring_mount.py   -> build/ring/ring_mount.stl
"""
import math
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]

# Published size: 44.5 OD, 31.75 ID, 3.25 thick (thickness measured 3.2)
ring_od = 44.5
ring_id = 31.75
ring_t = 3.2
clear = 0.4              # per side, on the inside edge
# Fit test 1: a 45.3 pocket was too small, the ring has a small notch/tab on
# its outer edge that takes it past 45. Pocket set generously instead.
pocket_d = 46.0

wall = 2.0
floor_t = 2.0
wall_h = 2.4             # above the floor; LEDs stand proud, so light is not shaded
ledge = 1.6              # ring rests on this much at its inner edge
# The solder pads sit 0.6 mm from the ring's OUTER edge, so the outer edge is
# only held by narrow posts over the spokes; turn the ring so pads fall between.
post_w = 3.0             # outer support posts, width
post_ledge = 1.6         # how far a post reaches in under the ring
standoff = 3.5           # ledges raised this far above the floor: 1.5 mm wire + ~1 mm solder blob + 1 mm to bend
n_spokes = 3
spoke_w = 5.0

ro, ri = pocket_d / 2, ring_id / 2 - clear


def annulus(a, b, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(a).circle(b).extrude(z1 - z0)


seat_z = floor_t + standoff     # ring underside


def spokes(z0, z1, width):
    out = None
    for k in range(n_spokes):
        a = 360 / n_spokes * k
        sp = (cq.Workplane("XY").workplane(offset=z0).center((ro + wall / 2) / 2, 0)
              .rect(ro + wall / 2, width).extrude(z1 - z0).rotate((0, 0, 0), (0, 0, 1), a))
        out = sp if out is None else out.union(sp)
    return out


def make():
    m = annulus(ro + wall, ri - wall, 0, seat_z + wall_h)
    m = m.cut(annulus(ro, ri, floor_t, seat_z + wall_h + 1))
    # floor open from the inner ledge right out to the wall, except the spokes,
    # so wires drop straight down from pads at the outer edge
    m = m.cut(annulus(ro, ring_id / 2 + ledge, -1, floor_t + 1).cut(spokes(-2, floor_t + 2, spoke_w)))
    # full ledge under the inner edge, narrow posts under the outer edge
    m = m.union(annulus(ring_id / 2 + ledge, ri, floor_t - 0.01, seat_z))
    posts = annulus(ro + 0.01, ring_od / 2 - post_ledge, floor_t - 0.01, seat_z).intersect(
        spokes(floor_t - 0.01, seat_z, post_w))
    return m.union(posts)


if __name__ == "__main__":
    out = ROOT / "build" / "ring"
    out.mkdir(parents=True, exist_ok=True)
    m = make()
    assert m.solids().size() == 1 and m.val().isValid()
    ring = annulus(ring_od / 2, ring_id / 2, seat_z + 0.01, seat_z + ring_t)
    hit = m.intersect(ring)
    assert not hit.vals() or hit.val().Volume() < 1e-3, "ring collides with tray"
    assert 2 * (ri - wall) > 20, "no room for the capacitor"
    assert post_w < spoke_w, "posts must stand on the spokes"
    gap_deg = 360 / n_spokes - math.degrees(post_w / (ring_od / 2))
    print(f"outer edge free between posts: {gap_deg:.0f} deg of each {360 / n_spokes:.0f}")
    cq.exporters.export(m, str(out / "ring_mount.stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"fit check passed; {2 * (ro + wall):.1f} dia x {seat_z + wall_h:.1f}, centre hole {2 * (ri - wall):.1f}")
