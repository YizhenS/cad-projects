"""Bedside lamps fit test 3: thread ring at three looser clearances, plus
fresh copies of the tripod hub slice and locking ring to test them against.

Fit test 1's ring (loose = 0) was very hard to screw in and then seized.
Each ring here is looser than that one:
  1 dot   loose 0.10
  2 dots  loose 0.20
  3 dots  loose 0.30
  4 dots  hub slice     (from the licensed Tripod.3mf: build/ only, never commit)
  5 dots  locking ring  (same)

`loose` pulls the crests in and narrows the ridge, so every flank gets that
much more room. The script measures the real play against both parts.

Run: python projects/bedside-lamps/fit_test_3_thread.py -> build/bedside-lamps/fit_test_3_plate.3mf
"""
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import lamp_coupons as lc  # noqa: E402
from plate_3mf import write_plate  # noqa: E402

OUT = ROOT / "build" / "bedside-lamps"
LOOSE = (0.10, 0.20, 0.30)
dot_d, dot_depth, dot_gap = 1.2, 0.6, 2.4


def engrave_dots(m, count, r, z_top):
    """Dots in a short arc at radius r on the flat top face at z_top."""
    cut = []
    for i in range(count):
        a = (i - (count - 1) / 2) * dot_gap / r - np.pi / 2
        c = trimesh.creation.cylinder(dot_d / 2, 2 * dot_depth, sections=32)
        c.apply_translation([r * np.cos(a), r * np.sin(a), z_top])
        cut.append(c)
    out = trimesh.boolean.difference([m, trimesh.util.concatenate(cut)], engine="manifold")
    assert out.is_watertight and out.volume < m.volume
    return out


def play(ring, other, step=0.02):
    """Axial shift up and down before the ring touches `other` (no rotation)."""
    res = []
    for sgn in (1, -1):
        d = step
        while d < 1.5 and lc.common(lc.moved(ring, z=sgn * d), other) < 0.05:
            d += step
        res.append(round(d - step, 2))
    return res


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    assert lc.TRIPOD.exists(), "needs projects/bedside-lamps/Tripod.3mf (licensed, local only)"
    hub, lock = lc.licensed_parts()
    hub_in = lc.moved(hub, z=lc.hub_cut_z - lc.hub_offset)
    lz = lc.hub_top + lc.shade_floor_t + 0.05
    turn = ((lz + 0.5 - lc.phase_z) % lc.pitch) / lc.pitch * 360
    lock_in = lc.moved(lock, z=lz, deg=turn)
    back = 1.0                                  # away from the seat cone, for the hub
    hub_back = lc.moved(hub_in, z=-back, deg=-back / lc.pitch * 360)

    top_r = (lc.bore_r + lc.base_r - 0.4) / 2   # middle of the ring's flat top
    placed = {}
    print("loose | play vs hub (up, down) | play vs lock | engagement hub/lock mm3")
    for i, loose in enumerate([0.0, *LOOSE]):
        ring = lc.thread_ring(loose)
        ph, pl = play(ring, hub_back), play(ring, lock_in)
        eng = (lc.common(ring, lc.moved(hub_in, deg=180)), lc.common(ring, lc.moved(lock_in, deg=180)))
        print(f"{loose:.2f}  | {ph} | {pl} | {eng[0]:.0f} / {eng[1]:.0f}" + ("   (fit test 1)" if i == 0 else ""))
        if i == 0:
            continue
        assert min(eng) > 20, "thread no longer engages"
        m = engrave_dots(lc.moved(ring, z=-lc.seat_z), i, top_r, lc.tube_top - lc.seat_z)
        placed[f"{i} dot{'s' * (i > 1)} - thread ring loose {loose:.2f}"] = lc.moved(m, (i - 2) * 72, 0)
    placed["4 dots - LOCAL hub slice"] = lc.moved(engrave_dots(hub, 4, 35.0, hub.bounds[1, 2]), -40, 78)
    placed["5 dots - LOCAL locking ring"] = lc.moved(engrave_dots(lock, 5, 33.45, lock.bounds[1, 2]), 40, 78)

    names = list(placed)
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            assert lc.common(placed[names[a]], placed[names[b]]) == 0, (names[a], names[b])
    for n, m in placed.items():
        m.export(OUT / ("fit3_" + n.split(" - ")[1].replace(" ", "_") + ".stl"))
    write_plate(OUT / "fit_test_3_plate.3mf", placed)
