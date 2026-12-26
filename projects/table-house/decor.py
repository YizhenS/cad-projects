"""Windows, door and awnings taken from the original model, enlarged for our house.

Needs the licensed file at build/table-house/source/original_house.3mf (local
only, never commit it or the pieces). Run after table_house.py. Writes
decor_<colour>.stl (assembled, for the render) and two plates to print:
  windows_door_plate.3mf  panes, frames and knob merged into one-piece windows, AMS
  red_plate.3mf           awnings and the low house's trim
"""
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import trimesh

import table_house as t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from bambu_project import make_project  # noqa: E402
from plate_3mf import write_color_plate  # noqa: E402

SRC = t.OUT / "source" / "original_house.3mf"
N = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
# piece: (file in the 3MF, object id, thin axis)
PIECES = {"round_pane": (26, 13, 1), "round_frame": (38, 24, 1), "door_pane": (28, 15, 1), "door_frame": (29, 17, 1),
          "side_pane": (5, 3, 0), "side_frame": (38, 25, 0), "awning": (7, 5, 0), "knob": (3, 1, 1)}
COLOUR = {"round_pane": "blue", "round_frame": "white", "door_pane": "blue", "door_frame": "brown",
          "side_pane": "blue", "side_frame": "white", "awning": "red", "knob": "red"}

# thickness in whole 0.2 mm layers, so each colour starts on its own layer (originals are 1.5)
THICK = {"round_pane": 1.6, "door_pane": 1.6, "side_pane": 1.6, "round_frame": 1.4, "door_frame": 1.4,
         "side_frame": 1.4, "knob": 1.6}
FILAMENT = {"white": 1, "brown": 2, "red": 3, "blue": 4}      # same order as the user's AMS, keys in slot order
HEX = {"blue": "#2F6FB5", "white": "#FFFFFF", "brown": "#8A6242", "red": "#C12E1F"}
BASIC, MATTE = "Bambu PLA Basic @BBL P2S", "Bambu PLA Matte @BBL P2S"
PRESET = {"blue": BASIC, "white": MATTE, "brown": MATTE, "red": BASIC}       # the user's PLA
KNOB = (9.0, -8.3)       # from the door's centre, before scaling; original -6.15 overlapped the glass
MERGE = {"round window": ("round_pane", "round_frame"), "door": ("door_pane", "door_frame", "knob"),
         "side window": ("side_pane", "side_frame")}


def load(name):
    f, oid, thin = PIECES[name]
    root = ET.fromstring(zipfile.ZipFile(SRC).read(f"3D/Objects/object_{f}.model"))
    o = next(o for o in root.iter(N + "object") if o.get("id") == str(oid))
    v = [[float(p.get(k)) for k in "xyz"] for p in o.iter(N + "vertex")]
    q = [[int(p.get(k)) for k in ("v1", "v2", "v3")] for p in o.iter(N + "triangle")]
    m = trimesh.Trimesh(v, q)
    m.apply_translation(-m.bounds.mean(axis=0))
    s = np.full(3, t.decor_scale)
    if name == "round_pane":
        m = m.convex_hull                  # plain disc: closes the socket in its back, which is now on the bed
    s[thin] = THICK.get(name, m.extents[thin]) / m.extents[thin]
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
    front("knob", x + KNOB[0] * k, z + KNOB[1] * k, d0 + T["door_pane"] + T["door_frame"] + 2 * e)
    for sign, wx, (y, z) in [(-1, 0, c) for c in t.SIDE_LEFT] + [(1, t.TW + t.HW, t.SIDE_RIGHT)]:
        side("side_pane", sign, wx, y, z, d0)
        side("side_frame", sign, wx, y, z, d0 + T["side_pane"] + e)
        side("awning", sign, wx, y, z + 7.87 * k, d0 + T["side_pane"] + T["side_frame"] + 2 * e)
    return P, out


def common(a, b):
    return trimesh.boolean.intersection([a, b], engine="manifold").volume


if __name__ == "__main__":
    P, placed = place()
    # the knob must sit on solid door, below the glass opening
    kn = P["knob"].copy()
    kn.apply_translation((KNOB[0] * t.decor_scale, 0, KNOB[1] * t.decor_scale))
    kn.apply_scale((1, 0.5, 1))
    assert abs(common(kn, P["door_frame"]) / kn.volume - 1) < 0.01, "knob hangs over the glass"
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
    # one-piece windows and door: back on the bed, colours stacked upwards
    k, plate, x = t.decor_scale, {}, 0.0
    counts = {"round window": len(t.ROUND), "door": 1, "side window": len(t.SIDE_LEFT) + 1}
    for name, pieces in MERGE.items():
        for i in range(counts[name]):
            z, ps = 0.0, []
            for n in pieces:
                m, thin = P[n].copy(), PIECES[n][2]
                if n == "knob":
                    m.apply_translation((KNOB[0] * k, 0, KNOB[1] * k))
                # outside face up
                m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, (1, 0, 0) if thin == 1 else (0, 1, 0)))
                m.apply_translation((x, 0, z - m.bounds[0][2]))
                assert abs(z / 0.2 - round(z / 0.2)) < 1e-6, "colour change is not on a layer"
                z += THICK[n]
                ps.append((f"{COLOUR[n]} - {n}", m, FILAMENT[COLOUR[n]]))
            dx = x - min(m.bounds[0][0] for _, m, _ in ps)
            for _, m, _ in ps:
                m.apply_translation((dx, 0, 0))
            x = max(m.bounds[1][0] for _, m, _ in ps) + 5
            plate[f"{name} {i + 1}"] = ps
    # wrap into two rows
    names = list(plate)
    for n in names[3:]:
        dx = -min(m.bounds[0][0] for _, m, _ in plate[names[3]]) if n == names[3] else dx
        for _, m, _ in plate[n]:
            m.apply_translation((dx, 60, 0))
    raw = t.OUT / "windows_door_parts.3mf"
    write_color_plate(raw, plate)
    make_project(raw, t.OUT / "windows_door_plate.3mf", [HEX[c] for c in FILAMENT],
                 [PRESET[c] for c in FILAMENT], initial_layer_print_height="0.2")
    write_color_plate(raw, {"door": plate["door 1"]})         # reprint with the lowered knob; white stays as an empty slot
    make_project(raw, t.OUT / "door_plate.3mf", [HEX[c] for c in FILAMENT], [PRESET[c] for c in FILAMENT],
                 unused=(FILAMENT["white"],), initial_layer_print_height="0.2")
    raw.unlink()
    trimesh.util.concatenate([m for ps in plate.values() for _, m, _ in ps]).export(t.OUT / "windows_door_view.stl")

    red = {"red - trim": trimesh.load(t.OUT / "trim.stl")}
    for i in range(len(t.SIDE_LEFT) + 1):
        m = P["awning"].copy()
        m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, (0, 1, 0)))
        m.apply_translation(np.array((60 + 20 * i, -50, 0)) - m.bounds[0])
        red[f"red - awning {i + 1}"] = m
    write_color_plate(raw, {n: [(n, m, 1)] for n, m in red.items()})
    make_project(raw, t.OUT / "red_plate.3mf", [HEX["red"]], BASIC, initial_layer_print_height="0.2")
    raw.unlink()
    (t.OUT / "decor_plate.3mf").unlink(missing_ok=True)        # superseded
