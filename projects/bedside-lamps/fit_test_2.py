"""Bedside lamps fit test 2: magnet pocket gauge + NeoRing-16 tray with a 46 mm pocket.

ID dots raised on top (match the README table):
  1 dot   magnet gauge, right edge
  2 dots  ring tray, top of the outer wall

Run: python projects/bedside-lamps/fit_test_2.py   -> build/bedside-lamps/fit_test_2_plate.3mf
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import lamp_coupons as lc  # noqa: E402
import magnet_gauge  # noqa: E402
import ring_mount as rm  # noqa: E402
from plate_3mf import write_plate  # noqa: E402
import marks  # noqa: E402

OUT = ROOT / "build" / "bedside-lamps"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    g = magnet_gauge.make()
    gx = g.val().BoundingBox().xmax - 2.2
    g = g.union(marks.cq_dots(1, gx, 0, magnet_gauge.thick))
    tray_top = rm.floor_t + rm.wall_h
    t = rm.make().union(marks.cq_dots(2, 0, -(rm.ro + rm.wall / 2), tray_top, d=1.8))
    gauge, tray = lc.to_mesh(g), lc.to_mesh(t)
    placed = {"1 dot - magnet gauge 4.3-5.2": lc.moved(gauge, 0, -42),
              "2 dots - ring tray 46": lc.moved(tray, 0, 0)}
    names = list(placed)
    for n, m in placed.items():
        assert m.is_watertight, n
        m.export(OUT / f"fit2_{n.split(' - ')[1].split()[0]}_{n.split(' - ')[1].split()[1]}.stl")
        print(f"{n}: {m.extents.round(1)}  {m.volume / 1000:.2f} cm3")
    assert lc.common(*placed.values()) == 0, "parts overlap on the plate"
    print(f"ring pocket {2 * rm.ro:.1f} dia, inner post {2 * rm.ri:.2f}")
    write_plate(OUT / "fit_test_2_plate.3mf", placed)
