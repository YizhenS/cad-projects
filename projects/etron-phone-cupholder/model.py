"""Audi e-tron (2023) cupholder insert with a left phone + key/AirPods wing (v2).

Remix of "2023 Audi E-Tron Cup Holder Tapered Version v2" (MakerWorld 585346).
https://makerworld.com/en/models/585346 - CC BY-NC (Attribution-NonCommercial).
This remix is shared under the same terms; see base/ATTRIBUTION.md.

What is kept from the original: only the tapered plug below z = 70 that drops
into the car's bin (proven fit). Everything above is rebuilt here as one soft,
closed body (Japandi: big corner radii, rounded rims, no side windows):
  - two enclosed cup bores, 80 mm (cups 75-78 mm)
  - a wing on the left (+Y) that sits above the console, with
      rear: phone slot (phone stands in portrait, screen faces sideways)
      front: tray for the key fob + AirPods Pro case

Frame (car): +X forward (dash), +Y left (driver side, LHD), Z up,
Z = 0 = bottom of the plug = floor of the car's bin.

Print orientation: as modeled (plug down). The wing underside needs tree
supports beyond the 45 deg gusset.

Outputs (build/etron-phone-cupholder/):
  etron_phone_cupholder.stl  full part
  fit_top_band.stl           top band only: quick check of cups / phone / tray sizes

Run:  ~/.claude/skills/parametric-3d-printing/.venv/bin/python model.py
"""
import os
import re
import zipfile

import cadquery as cq
import manifold3d as mf
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "..", "build", "etron-phone-cupholder")
BASE_3MF = os.path.join(HERE, "base", "audi-e-tron-cup-holder-tapered-version-v2.3mf")

# ============================================================
# PARAMETERS (mm)
# ============================================================
# --- Car (user measurements) ---
bin_depth = 100.0            # bin floor -> bin rim / left wall top
charger_clear = 20.0         # extra height for the plug in the left channel
wing_margin = 2.0
total_width_max = 150.0      # free width incl. the cupholder bin

# --- Original base (measured from the 3MF) ---
L = 198.12                   # length (x)
H = 41.91                    # half-width of the in-bin upper body (y)
plug_keep_z = 70.0           # keep the original mesh below this
cup_center_x = 49.53
cup_floor_z = {-1: 78.74, +1: 74.93}   # floor heights of the -X / +X cup

# --- Overall shape ---
top_z = 171.45               # same height as the original
wing_w = 56.0                # wing width beyond the body (+Y)
right_flare = 4.0            # above the rim the body grows this much on -Y
corner_r = 14.0              # vertical corner radius above the rim
corner_r_bin = 10.0          # vertical corner radius inside the bin
top_fillet = 3.0             # soft top edge
rim_r = 2.0                  # rounded rims on every opening
gusset = 15.0                # 45 deg gusset under the wing, against the body

# --- Cups ---
bore_d = 80.0
cup_floor_fillet = 3.0

# --- Phone (Apple specs: 17 Pro Max 163.4 x 78.0 x 8.75; 17 149.6 x 71.5 x 7.95) ---
phone_slot_len = 86.0        # x: Pro Max + case (~83) + clearance
phone_slot_t = 18.0          # y: up to 14 mm cased + 4 clearance
phone_slot_r = 5.0
phone_at_rear = True

# --- Small-items tray (key fob ~76 x 37, keychain stack 22-29;
#     AirPods Pro case 60.6 x 45.2 x 21.7) ---
tray_depth = 35.0
tray_floor_r = 6.0

# --- Walls ---
wall = 3.0                   # outer / end walls of the wing
cup_to_wing_wall = 5.5       # between a cup bore and the wing pockets
divider_t = 3.0
floor_t = 2.4

# --- Fit-test band ---
band_h = 20.0

eps = 0.01

# --- Derived ---
wing_under_z = bin_depth + charger_clear + wing_margin        # 122
y_min = -H - right_flare
y_max = H + wing_w
wy0 = bore_d / 2 + cup_to_wing_wall                            # wing pockets start
wy1 = y_max - wall
x0, x1 = -L / 2, L / 2
pocket_r = corner_r - wall                                     # concentric with outer corners
assert y_max - y_min <= total_width_max - 5, "too wide for the console"

if phone_at_rear:
    px0 = x0 + wall
    px1 = px0 + phone_slot_len
    tx0, tx1 = px1 + divider_t, x1 - wall
else:
    px1 = x1 - wall
    px0 = px1 - phone_slot_len
    tx0, tx1 = x0 + wall, px0 - divider_t
pyc = (wy0 + wy1) / 2                                          # phone slot centered in the wing
phone_floor_z = wing_under_z + floor_t
tray_floor_z = top_z - tray_depth

# ============================================================
# HELPERS
# ============================================================

def rrect(xa, xb, ya, yb, za, zb, r):
    """Rounded-rectangle prism (vertical edges filleted)."""
    w = (cq.Workplane("XY").box(xb - xa, yb - ya, zb - za, centered=False)
         .translate((xa, ya, za)))
    return w.edges("|Z").fillet(r) if r > 0 else w


def pocket(xa, xb, ya, yb, z_floor, r, r_floor):
    p = rrect(xa, xb, ya, yb, z_floor, top_z + 5, r)
    if r_floor > 0:
        p = p.faces("<Z").edges().fillet(r_floor)
    return p


def cup_cutter(cx, z_floor):
    r, f = bore_d / 2, cup_floor_fillet
    prof = (cq.Workplane("XZ").moveTo(0, z_floor).lineTo(r - f, z_floor)
            .threePointArc((r - f + f * np.sin(np.pi / 4), z_floor + f - f * np.cos(np.pi / 4)),
                           (r, z_floor + f))
            .lineTo(r, top_z + 5).lineTo(0, top_z + 5).close())
    return prof.revolve(360, (0, 0, 0), (0, 1, 0)).translate((cx, 0, 0))


def load_3mf(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("3D/3dmodel.model").decode()
    v = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', xml), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml), int)
    return trimesh.Trimesh(v, f, process=True)


def to_manifold(tm):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                               tri_verts=np.asarray(tm.faces, np.uint32)))


def cq_to_manifold(wp, tmp_name="_cq_part.stl"):
    """CadQuery's STL writer gives a closed mesh; merge its vertices and convert."""
    shape = wp.val()
    assert shape.isValid(), "CadQuery solid is invalid"
    path = os.path.join(OUT_DIR, tmp_name)
    cq.exporters.export(wp, path, tolerance=0.01, angularTolerance=0.1)
    tm = trimesh.load(path)
    tm.merge_vertices(digits_vertex=4)
    assert tm.is_watertight, f"{tmp_name} not watertight"
    return to_manifold(tm)


def manifold_to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=True)


# ============================================================
# MODEL
# ============================================================
# 1. body inside the bin (same footprint as the original, softer corners)
body = rrect(x0 + 0.2, x1 - 0.2, -H, H, plug_keep_z - 0.5, bin_depth + 0.5, corner_r_bin)  # 0.2 inset: no coplanar end faces
# 2. column above the rim + wing, as one soft block
column = rrect(x0, x1, y_min, H, bin_depth, wing_under_z + 1, corner_r)
top_block = rrect(x0, x1, y_min, y_max, wing_under_z, top_z, corner_r)
body = body.union(column).union(top_block)
# 45 deg gusset under the wing (prints without supports, stiffens the wing)
g = (cq.Workplane("YZ").workplane(offset=x0 + corner_r)
     .polyline([(H - 1, wing_under_z - gusset), (H + gusset, wing_under_z), (H + gusset, wing_under_z + 2),
                (H - 1, wing_under_z + 2)]).close()
     .extrude(L - 2 * corner_r))
body = body.union(g)
# soft top edge, applied while the block is still clean
body = body.faces(">Z").edges().fillet(top_fillet)

# 3. openings
for s in (-1, +1):
    body = body.cut(cup_cutter(s * cup_center_x, cup_floor_z[s]))
body = body.cut(pocket(px0, px1, pyc - phone_slot_t / 2, pyc + phone_slot_t / 2,
                       phone_floor_z, phone_slot_r, 2.0))
body = body.cut(pocket(tx0, tx1, wy0, wy1, tray_floor_z, pocket_r, tray_floor_r))

# 4. round every rim (inner wires of the top face)
top_face = body.faces(">Z").val()
rim_edges = [e for w in top_face.innerWires() for e in w.Edges()]
body = body.newObject(rim_edges).fillet(rim_r)

# 5. join with the original plug (mesh)
os.makedirs(OUT_DIR, exist_ok=True)
plug = to_manifold(load_3mf(BASE_3MF)).trim_by_plane((0, 0, -1), -plug_keep_z)
result = plug + cq_to_manifold(body)

# ============================================================
# EXPORT
# ============================================================
os.makedirs(OUT_DIR, exist_ok=True)
full = manifold_to_trimesh(result)
full.export(os.path.join(OUT_DIR, "etron_phone_cupholder.stl"))
band = manifold_to_trimesh(result.trim_by_plane((0, 0, 1), top_z - band_h))
band.apply_translation((0, 0, -band.bounds[0][2]))
band.export(os.path.join(OUT_DIR, "fit_top_band.stl"))

e = full.extents
print(f"full: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm, watertight={full.is_watertight}, "
      f"vol {full.volume / 1000:.0f} cm3")
print(f"band: {band.extents.round(1)}, watertight={band.is_watertight}")
print(f"wing underside z={wing_under_z}, wing {wing_w} wide (total {y_max - y_min:.1f})")
print(f"phone slot {px1 - px0:.0f} x {phone_slot_t:.0f}, depth {top_z - phone_floor_z:.0f}")
print(f"tray {tx1 - tx0:.0f} x {wy1 - wy0:.1f} x {tray_depth:.0f} deep")
