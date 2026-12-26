"""Bedside lamps fit test 2: magnet pocket gauge + NeoRing-16 tray with a 46 mm pocket.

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

OUT = ROOT / "build" / "bedside-lamps"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    gauge = lc.to_mesh(magnet_gauge.make())
    tray = lc.to_mesh(rm.make())
    placed = {"magnet gauge 4.3-5.2": lc.moved(gauge, 0, -42),
              "ring tray 46": lc.moved(tray, 0, 0)}
    names = list(placed)
    for n, m in placed.items():
        assert m.is_watertight, n
        m.export(OUT / f"fit2_{n.split()[0]}_{n.split()[1]}.stl")
        print(f"{n}: {m.extents.round(1)}  {m.volume / 1000:.2f} cm3")
    assert lc.common(*placed.values()) == 0, "parts overlap on the plate"
    print(f"ring pocket {2 * rm.ro:.1f} dia, inner post {2 * rm.ri:.2f}")
    write_plate(OUT / "fit_test_2_plate.3mf", placed)
