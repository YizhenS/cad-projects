"""Bedside lamps fit test 3: thread ring at three looser clearances, plus
fresh copies of the tripod hub slice and locking ring to test them against.

Fit test 1's ring (loose = 0) was very hard to screw in and then seized.
Each ring here is looser than that one:
  1 dot   loose 0.10
  2 dots  loose 0.20
  3 dots  loose 0.30
  4 dots  hub slice, on the outside wall (its top face takes the locking ring)  (from the licensed Tripod.3mf: build/ only, never commit)
  5 dots  locking ring  (same)

`loose` pulls the crests in and narrows the ridge, so every flank gets that
much more room. Dots are raised (lib/marks.py), on the top face unless noted. The script measures the real play against both parts.

Pieces are slimmed to print faster: rings hollowed to a 2 mm wall, hub
slice thinner and trimmed below the ring. Two plates:
  3a  ring 2 + hub slice + locking ring   (print first)
  3b  rings 1 and 3                       (only if ring 2 is too tight/loose)

Run: python projects/bedside-lamps/fit_test_3_thread.py -> build/bedside-lamps/fit_test_3a_plate.3mf, 3b
"""
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import lamp_coupons as lc  # noqa: E402
from plate_3mf import write_plate  # noqa: E402
import marks  # noqa: E402

OUT = ROOT / "build" / "bedside-lamps"
LOOSE = (0.10, 0.20, 0.30)
# Slim test pieces (print faster; thread, clearances and seat unchanged)
SLIM_BORE_R = lc.base_r - 2.0      # 2 mm wall under the thread root
SLIM_KEEP_BOTTOM = 1.5             # seat cone keeps the full wall
SLIM_KEEP_TOP = 1.0                # top lip for the dots
SLIM_HUB_R = 35.6                  # hub slice outer radius (was 36.5)
def play(ring, other, step=0.02):
    """Axial shift up and down before the ring touches `other` (no rotation)."""
    res = []
    for sgn in (1, -1):
        d = step
        while d < 1.5 and lc.common(lc.moved(ring, z=sgn * d), other) < 0.05:
            d += step
        res.append(round(d - step, 2))
    return res


def slim_ring(ring):
    """Hollow out the ring's inside to a 2 mm wall under the thread root. The
    bottom (seat cone) and a top lip for the dots keep the full wall."""
    cut = trimesh.creation.cylinder(SLIM_BORE_R, 1, sections=240)
    z0, z1 = lc.seat_z + SLIM_KEEP_BOTTOM, lc.tube_top - SLIM_KEEP_TOP
    cut.apply_scale([1, 1, z1 - z0])
    cut.apply_translation([0, 0, (z0 + z1) / 2])
    out = trimesh.boolean.difference([ring, cut], engine="manifold")
    assert out.is_watertight
    return out


def slim_hub(hub_in):
    """Outer wall in to SLIM_HUB_R, and the hub below the ring's bottom trimmed off."""
    keep = trimesh.creation.cylinder(SLIM_HUB_R, 1, sections=240)
    z0, z1 = lc.seat_z - 0.3, hub_in.bounds[1, 2] + 1
    keep.apply_scale([1, 1, z1 - z0])
    keep.apply_translation([0, 0, (z0 + z1) / 2])
    out = trimesh.boolean.intersection([hub_in, keep], engine="manifold")
    assert out.is_watertight
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    assert lc.TRIPOD.exists(), "needs projects/bedside-lamps/Tripod.3mf (licensed, local only)"
    hub, lock = lc.licensed_parts()
    hub_in = slim_hub(lc.moved(hub, z=lc.hub_cut_z - lc.hub_offset))
    lz = lc.hub_top + lc.shade_floor_t + 0.05
    turn = ((lz + 0.5 - lc.phase_z) % lc.pitch) / lc.pitch * 360
    lock_in = lc.moved(lock, z=lz, deg=turn)
    back = 1.0                                  # away from the seat cone, for the hub
    hub_back = lc.moved(hub_in, z=-back, deg=-back / lc.pitch * 360)

    top_r = (lc.bore_r + lc.base_r - 0.4) / 2   # middle of the ring's flat top
    rings = {}
    print("loose | play vs hub (up, down) | play vs lock | engagement hub/lock mm3")
    for i, loose in enumerate([0.0, *LOOSE]):  # explicit values, independent of THREAD_LOOSE
        ring = slim_ring(lc.thread_ring(loose))
        ph, pl = play(ring, hub_back), play(ring, lock_in)
        eng = (lc.common(ring, lc.moved(hub_in, deg=180)), lc.common(ring, lc.moved(lock_in, deg=180)))
        print(f"{loose:.2f}  | {ph} | {pl} | {eng[0]:.0f} / {eng[1]:.0f}" + ("   (fit test 1)" if i == 0 else ""))
        if i == 0:
            # the trimmed hub must still stop the ring on its seat
            assert lc.common(lc.moved(ring, z=-0.1), hub_in) > 0.05, "seat lost in the trimmed hub"
            continue
        assert min(eng) > 20, "thread no longer engages"
        m = marks.mesh_dots_top(lc.moved(ring, z=-lc.seat_z), i, top_r, lc.tube_top - lc.seat_z)
        rings[i] = (f"{i} dot{'s' * (i > 1)} - thread ring loose {loose:.2f}", m)
    hub_p = lc.moved(hub_in, z=-hub_in.bounds[0, 2])
    hub_p = marks.mesh_dots_side(hub_p, 4, SLIM_HUB_R, hub_p.bounds[1, 2] / 2)
    lock_p = marks.mesh_dots_top(lock, 5, 33.45, lock.bounds[1, 2], d=1.8)

    plates = {
        "fit_test_3a_plate.3mf": {rings[2][0]: lc.moved(rings[2][1], -72, 0),
                                  "4 dots - LOCAL hub slice": lc.moved(hub_p, 2, 0),
                                  "5 dots - LOCAL locking ring": lc.moved(lock_p, 78, 0)},
        "fit_test_3b_plate.3mf": {rings[1][0]: lc.moved(rings[1][1], -36, 0),
                                  rings[3][0]: lc.moved(rings[3][1], 36, 0)},
    }
    for fname, placed in plates.items():
        names = list(placed)
        for a in range(len(names)):
            for b in range(a + 1, len(names)):
                assert lc.common(placed[names[a]], placed[names[b]]) == 0, (names[a], names[b])
        for n, m in placed.items():
            m.export(OUT / ("fit3_" + n.split(" - ")[1].replace(" ", "_") + ".stl"))
        vol = sum(m.volume for m in placed.values()) / 1000
        write_plate(OUT / fname, placed)
        print(f"{fname}: {vol:.1f} cm3")
