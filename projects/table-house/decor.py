"""Windows, door and awnings taken from the original model, enlarged for our house.

Needs the licensed file at build/table-house/source/original_house.3mf (local
only, never commit it or the pieces). Run after table_house.py. Writes
decor_<colour>.stl (assembled, for the render) and decor_plate.3mf (to print).
"""
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import trimesh

import table_house as t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from plate_3mf import write_plate  # noqa: E402

SRC = t.OUT / "source" / "original_house.3mf"
N = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
# piece: (file in the 3MF, object id, thin axis)
PIECES = {"round_pane": (26, 13, 1), "round_frame": (38, 24, 1), "door_pane": (28, 15, 1), "door_frame": (29, 17, 1),
          "side_pane": (5, 3, 0), "side_frame": (38, 25, 0), "awning": (7, 5, 0), "knob": (3, 1, 1)}
COLOUR = {"round_pane": "blue", "round_frame": "white", "door_pane": "blue", "door_frame": "brown",
          "side_pane": "blue", "side_frame": "white", "awning": "red", "knob": "black"}


def load(name):
    f, oid, thin = PIECES[name]
    root = ET.fromstring(zipfile.ZipFile(SRC).read(f"3D/Objects/object_{f}.model"))
    o = next(o for o in root.iter(N + "object") if o.get("id") == str(oid))
    v = [[float(p.get(k)) for k in "xyz"] for p in o.iter(N + "vertex")]
    q = [[int(p.get(k)) for k in ("v1", "v2", "v3")] for p in o.iter(N + "triangle")]
    m = trimesh.Trimesh(v, q)
    m.apply_translation(-m.bounds.mean(axis=0))
    s = np.full(3, t.decor_scale)
    s[thin] = 1.0
    m.apply_scale(s)
    assert m.is_watertight, name
    return m


def place():
    """[(piece, mesh in assembled position)]; layers stack outwards from the recess floor."""
    P = {n: load(n) for n in PIECES}
    T = {n: P[n].extents[PIECES[n][2]] for n in PIECES}
    out, e, k = [], 0.01, t.decor_scale

    def front(name, x, z, depth):              # depth: outward distance of the piece's back from the wall
        m = P[name].copy()
        m.apply_translation((x, -depth - T[name] / 2, z))
        out.append((name, m))

    def side(name, sign, wall_x, y, z, depth):
        m = P[name].copy()
        if sign < 0:                           # original faces +X
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, (0, 0, 1)))
        m.apply_translation((wall_x + sign * (depth + T[name] / 2), y, z))
        out.append((name, m))
    d0 = -t.recess + e
    for x, z in t.ROUND:
        front("round_pane", x, z, d0)
        front("round_frame", x, z, d0 + T["round_pane"] + e)
    x, z = t.DOOR
    front("door_pane", x, z, d0)
    front("door_frame", x, z, d0 + T["door_pane"] + e)
    front("knob", x + 9.0 * k, z - 6.15 * k, d0 + T["door_pane"] + T["door_frame"] + 2 * e)
    for sign, wx, (y, z) in [(-1, 0, c) for c in t.SIDE_LEFT] + [(1, t.TW + t.HW, t.SIDE_RIGHT)]:
        side("side_pane", sign, wx, y, z, d0)
        side("side_frame", sign, wx, y, z, d0 + T["side_pane"] + e)
        side("awning", sign, wx, y, z + 7.87 * k, d0 + T["side_pane"] + T["side_frame"] + 2 * e)
    return P, out


def common(a, b):
    return trimesh.boolean.intersection([a, b], engine="manifold").volume


if __name__ == "__main__":
    P, placed = place()
    body = {n: trimesh.load(t.OUT / f"asm_{n}.stl") for n in
            ("tower_lower", "tower_upper", "roof", "trivet_house", "porch", "trim")}
    body |= {n: trimesh.load(t.OUT / f"item_{n}.stl") for n in ("tissue_box", "shaker_1", "shaker_2")}
    bad = [(n, b, round(v, 2)) for n, m in placed for b, w in body.items() if (v := common(m, w)) > 0.05]
    bad += [(a[0], b[0]) for i, a in enumerate(placed) for b in placed[i + 1:] if common(a[1], b[1]) > 0.05]
    assert not bad, f"collisions: {bad}"
    # every pane must sit in its pocket: nudged sideways it has to hit the pocket's edge
    for n, m in placed:
        if n.endswith("pane"):
            q = m.copy()
            q.apply_translation((0, 0.5, 0) if n == "side_pane" else (0.5, 0, 0))
            assert sum(common(q, body[b]) for b in ("tower_upper", "trivet_house")) > 0.05, f"{n} has no pocket"
    print(f"decor checks passed ({len(placed)} pieces)")
    for old in t.OUT.glob("decor_*.stl"):
        old.unlink()
    for c in set(COLOUR.values()):
        g = [(m, m.bounds[0][2] > t.z_split) for n, m in placed if COLOUR[n] == c]
        for tag, ms in (("", [m for m, _ in g]), ("_up", [m for m, u in g if u]), ("_low", [m for m, u in g if not u])):
            if ms:
                trimesh.util.concatenate(ms).export(t.OUT / f"decor_{c}{tag}.stl")
    # flat on the bed, one row per colour
    plate, y = {}, 0.0
    for c in ("blue", "white", "brown", "black", "red"):
        x = depth = 0.0
        for n in PIECES:
            if COLOUR[n] != c:
                continue
            for i in range(sum(1 for q, _ in placed if q == n)):
                m = P[n].copy()
                # fronts down for the round panes (their back has a socket), otherwise either way works
                ax, ang = ((1, 0, 0), np.pi / 2) if PIECES[n][2] == 1 else ((0, 1, 0), -np.pi / 2)
                m.apply_transform(trimesh.transformations.rotation_matrix(ang, ax))
                m.apply_translation(np.array((x, y, 0)) - m.bounds[0])
                plate[f"{c} - {n} {i + 1}"] = m
                x += m.extents[0] + 5
                depth = max(depth, m.extents[1])
        y += depth + 5
    write_plate(t.OUT / "decor_plate.3mf", plate)
