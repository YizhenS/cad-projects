"""Bedside lamps fit test 4: NeoRing-16 tray with the ring raised on ledges
(ring_mount.standoff) so soldered wires can bend off the back pads.

  1 dot  ring tray, raised seat (dot on top of the outer wall)

Run: python projects/bedside-lamps/fit_test_4_ring.py -> build/bedside-lamps/fit_test_4_plate.3mf
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import lamp_coupons as lc  # noqa: E402
import marks  # noqa: E402
import ring_mount as rm  # noqa: E402
from plate_3mf import write_plate  # noqa: E402

OUT = ROOT / "build" / "bedside-lamps"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    top = rm.seat_z + rm.wall_h
    t = rm.make().union(marks.cq_dots(1, 0, -(rm.ro + rm.wall / 2), top, d=1.8))
    m = lc.to_mesh(t)
    assert m.is_watertight
    m.export(OUT / "fit4_ring_tray_raised.stl")
    name = f"1 dot - ring tray raised {rm.standoff:g}"
    write_plate(OUT / "fit_test_4_plate.3mf", {name: m})
    print(f"{name}: {m.extents.round(1)}  {m.volume / 1000:.2f} cm3, ring seat {rm.seat_z:.1f} above the bed")
