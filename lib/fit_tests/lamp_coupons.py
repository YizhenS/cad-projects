"""One small plate of fit coupons to print before any full lamp part.

  thread_ring   our thread, screws into the tripod hub and takes the locking ring
  shade_washer  stands in for the shade floor clamped between them
  board_frame   outline check for the ESP32 board
  switch_card   MX cutout at 3 clearances (1, 2, 3 dots: tight -> loose)
  magnet_gauge  front row 4.1/4.2/4.3 bores, back row 1/2/3 mm deep pockets
  ring_mount    the real NeoRing-16 tray

If the licensed Tripod.3mf is present, its locking ring and a slice of its hub
are added to the plate. Those are written to build/ only: never commit them.

Run: python lib/fit_tests/lamp_coupons.py   -> build/coupons/coupon_plate.3mf and *.stl
"""
import re
import sys
import zipfile
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import esp32_cradle as esp  # noqa: E402
import mx_switch as mx  # noqa: E402
import ring_mount  # noqa: E402
from plate_3mf import write_plate  # noqa: E402
from screw_thread import threaded_tube  # noqa: E402

TRIPOD = ROOT / "projects" / "bedside-lamps" / "Tripod.3mf"
OUT = ROOT / "build" / "coupons"
SKIP = {"switch_card", "magnet_gauge"}    # exported, but left off the plate: no longer needed

# ============================================================
# PARAMETERS (mm)
# ============================================================
# Thread interface, measured. Heights are above the adapter's own bottom.
pitch = 2.5
base_r = 32.15           # tripod bore is 32.50, locking ring 32.45
crest_hub = 33.40        # into tripod grooves of 33.85
crest_lock = 33.08       # into locking ring grooves of 33.55
phase_z = 8.0
hub_top = 12.0           # tripod top face when the adapter is seated
seat_z, seat_r, seat_slope = 3.6, 30.4, 1.5
tube_top = 20.0
bore_r = 28.5

shade_hole_d = 67.0
shade_floor_t = 1.4      # 7 bottom layers at 0.2
washer_d = 75.0

frame_wall, frame_h = 1.6, 3.0
switch_clear = (0.0, 0.05, 0.10)     # per side
magnet_bores = (4.1, 4.2, 4.3)
magnet_depths = (1.0, 2.0, 3.0)

# Tripod file: hub axis and the height matching the adapter's bottom
hub_axis = (-17.871, 0.0)
hub_offset = 70.0
hub_cut_r = 36.5
hub_cut_z = 71.8


RIDGE_W = 1.74            # thread ridge width at the root (screw_thread default)


THREAD_LOOSE = 0.20       # fit test 3: ring 2 (0.20) works; 0.0 seized in fit test 1


def thread_ring(loose=THREAD_LOOSE):
    """loose: extra clearance in mm. Crests come in by `loose` and each flank
    moves back by `loose` (ridge narrower by 2 x loose)."""
    return threaded_tube(
        seat_z, tube_top, bore_r, base_r,
        crest_r=lambda z: (crest_hub if z < hub_top else crest_lock) - loose,
        ridge_w=RIDGE_W - 2 * loose,
        pitch=pitch, phase_z=phase_z, start_z=6.5,
        limit_r=lambda z: min(seat_r + seat_slope * (z - seat_z), base_r - 0.4 + (tube_top - z)))


def dots(count, x, y, z, d=1.4, gap=2.4):
    return (cq.Workplane("XY").workplane(offset=z - 0.6)
            .pushPoints([(x + (i - (count - 1) / 2) * gap, y) for i in range(count)])
            .circle(d / 2).extrude(1))


def board_frame():
    l, w = esp.cav_l, esp.cav_w
    return (cq.Workplane("XY").rect(l + 2 * frame_wall, w + 2 * frame_wall).extrude(frame_h)
            .cut(cq.Workplane("XY").rect(l, w).extrude(frame_h)))


def switch_card():
    step, h = 19.5, 23.0
    c = cq.Workplane("XY").workplane(offset=-mx.PLATE_T).rect(3 * step + 2, h).extrude(mx.PLATE_T)
    for i, clr in enumerate(switch_clear):
        x = (i - 1) * step
        c = c.cut(mx.cutout(clr).translate((x, -1.5, 0))).cut(dots(i + 1, x, 8.5, 0))
    return c.translate((0, 0, mx.PLATE_T))


def magnet_gauge():
    t = max(magnet_depths) + 1.2
    g = cq.Workplane("XY").rect(34, 22).extrude(t)
    for i in range(3):
        x = (i - 1) * 10
        for y, d, depth in ((-5, magnet_bores[i], 2.0), (3, 4.4, magnet_depths[i])):
            g = g.cut(cq.Workplane("XY").workplane(offset=t - depth).center(x, y).circle(d / 2).extrude(depth + 1))
            g = g.cut(cq.Workplane("XY").center(x, y).circle(0.9).extrude(t))      # push-out hole
        g = g.cut(dots(i + 1, x, 8.5, t))
    return g


def to_mesh(part):
    assert part.solids().size() == 1 and part.val().isValid()
    v, f = part.val().tessellate(0.01, 0.1)
    m = trimesh.Trimesh([p.toTuple() for p in v], f)
    m.merge_vertices()
    return m


def load_3mf_object(path, n):
    t = zipfile.ZipFile(path).read(f"3D/Objects/object_{n}.model").decode()
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', t), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', t), int)
    m = trimesh.Trimesh(v, f)
    m.apply_translation([0, 0, -m.bounds[0, 2]])
    return m


def moved(m, x=0.0, y=0.0, z=0.0, deg=0.0):
    m = m.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), [0, 0, 1]))
    m.apply_translation([x, y, z])
    return m


def common(a, b):
    c = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if c.is_empty else abs(c.volume)


def licensed_parts():
    tripod = moved(load_3mf_object(TRIPOD, 3), -hub_axis[0], -hub_axis[1], -hub_cut_z)
    cutter = trimesh.creation.cylinder(hub_cut_r, 40, sections=240)
    cutter.apply_translation([0, 0, 20])
    hub = trimesh.boolean.intersection([tripod, cutter], engine="manifold")
    lock = load_3mf_object(TRIPOD, 1)
    lock.apply_translation([*-lock.bounds.mean(0)[:2], 0])
    return hub, lock


def check_thread(ring, washer, hub, lock):
    """Screwed together the threads must clear; out of phase they must clash."""
    hub_in = moved(hub, z=hub_cut_z - hub_offset)
    assert abs(hub_in.bounds[1, 2] - hub_top) < 0.1, hub_in.bounds
    lz = hub_top + shade_floor_t + 0.05
    turn = ((lz + 0.5 - phase_z) % pitch) / pitch * 360      # lock has a groove at z=0.5, angle 0
    lock_in = moved(lock, z=lz, deg=turn)
    wash_in = moved(washer, z=hub_top + 0.02)
    # the cone seats touch when fully tight, so test the ring backed off by 0.05 mm
    v = {"ring/hub": common(ring, moved(hub_in, z=-0.05, deg=-0.05 / pitch * 360)),
         "ring/lock": common(ring, lock_in), "ring/washer": common(ring, wash_in),
         "washer/lock": common(wash_in, lock_in), "washer/hub": common(wash_in, hub_in)}
    assert max(v.values()) < 0.5, f"collision mm3: {v}"
    e = {"hub": common(ring, moved(hub_in, deg=180)), "lock": common(ring, moved(lock_in, deg=180))}
    assert min(e.values()) > 20, f"threads do not engage: {e}"
    print("thread clears hub and locking ring:", {k: round(x, 3) for k, x in v.items()},
          "| engagement mm3:", {k: round(x) for k, x in e.items()})
    half = trimesh.creation.box([200, 100, 100])
    half.apply_translation([0, 50, 0])
    return trimesh.util.concatenate(
        [trimesh.boolean.intersection([m, half], engine="manifold") for m in (ring, hub_in, lock_in, wash_in)])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    washer = to_mesh(cq.Workplane("XY").circle(washer_d / 2).circle(shade_hole_d / 2).extrude(shade_floor_t))
    ring = thread_ring()
    parts = {"thread_ring": (moved(ring, z=-seat_z), 0, 0), "shade_washer": (washer, 78, 0),
             "ring_mount": (to_mesh(ring_mount.make()), 78, 0),       # nests inside the washer
             "board_frame": (to_mesh(board_frame()), 0, 58), "switch_card": (to_mesh(switch_card()), 0, 92),
             "magnet_gauge": (to_mesh(magnet_gauge()), 62, 58)}
    if TRIPOD.exists():
        hub, lock = licensed_parts()
        check_thread(ring, washer, hub, lock).export(OUT / "section.stl")
        parts |= {"LOCAL_hub_slice": (hub, 156, 0), "LOCAL_locking_ring": (lock, 156, 78)}
    else:
        print("Tripod.3mf not found: thread not checked, hub slice and locking ring left out")
    placed = []
    for name, (m, x, y) in parts.items():
        assert m.is_watertight, name
        assert abs(m.bounds[0, 2]) < 0.02, (name, m.bounds)
        m.export(OUT / f"{name}.stl")
        if name not in SKIP:
            placed.append((name, moved(m, x, y)))
        print(f"{name}: {m.extents.round(1)}  {m.volume / 1000:.1f} cm3")
    for i, (n1, a) in enumerate(placed):
        for n2, b in placed[i + 1:]:
            assert common(a, b) == 0, f"{n1} overlaps {n2} on the plate"
    write_plate(OUT / "coupon_plate.3mf", dict(placed))
