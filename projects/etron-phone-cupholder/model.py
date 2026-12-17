"""Audi e-tron (2023) cupholder insert + side phone/key pod.

Remix of "2023 Audi E-Tron Cup Holder Tapered Version v2" (MakerWorld 585346).
https://makerworld.com/en/models/585346 - CC BY-NC (Attribution-NonCommercial).
This remix is shared under the same terms; see base/ATTRIBUTION.md.

Changes to the base:
  1. Sleeve in each cup bore: base bore is 88.9 mm, cup is 78 mm -> bore 80 mm.
  2. Pod along one long side (+Y): phone slot (phone stands in portrait,
     screen facing sideways) + divider + shallower key well.

Frame (car): +X = forward (dash), +Y = left (driver side, LHD), Z up,
Z=0 = bottom of the plug that drops into the car's bin. The part is
symmetric in X, so turning it 180 deg in the bin moves the pod to the right
and the phone to the front.

Print orientation: as modeled (plug down). The pod underside is a 45 deg
chamfer, so no supports are needed.

Run:
  ~/.claude/skills/parametric-3d-printing/.venv/bin/python \
    ~/.claude/skills/parametric-3d-printing/run_cadquery_model.py model.py \
    --preview --strict --bed 256x256x256
"""
import os
import zipfile
import re

import cadquery as cq
import manifold3d as mf
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "..", "build", "etron-phone-cupholder")

# ============================================================
# PARAMETERS (mm)
# ============================================================
# --- Base mesh, measured from the 3MF (ray casts) ---
BASE_3MF = os.path.join(HERE, "base", "audi-e-tron-cup-holder-tapered-version-v2.3mf")
base_len_x = 198.12          # outer length (fore-aft)
base_half_y = 41.91          # outer half-width of the upper body (z >= 70)
base_top_z = 171.45          # top rim
base_full_width_z = 70.0     # below this the body tapers in to the plug
cup_center_x = 49.53         # cups at x = +/-49.53
base_bore_d = 88.90          # original bore
cup_floor_z = {-1: 78.74, +1: 74.93}  # floor height of the -X / +X cup
window_half_w = 20.0         # side handle windows: x = cup +/- 20
window_bottom_z = 88.84

# --- Cup ---
cup_d = 78.0                 # user's cup
bore_d = 80.0                # new bore (1 mm clearance per side)
sleeve_overlap = 0.6         # sleeve OD goes this far into the old bore wall
bore_lead_in = 1.5           # 45 deg chamfer at the top of the new bore

# --- Phone (Apple tech specs) ---
# iPhone 17 Pro Max 163.4 x 78.0 x 8.75; iPhone 17 149.6 x 71.5 x 7.95.
# Cases add ~2-3 mm per side on width, ~3-5 mm on thickness.
phone_max_w_cased = 84.0     # Pro Max + thick case
phone_max_t_cased = 14.0     # Pro Max + thick case
phone_clear_w = 4.0          # total extra length of slot (loose)
phone_clear_t = 4.0          # total extra thickness of slot (loose)
phone_at_rear = True         # phone slot at -X end (rear) when pod is on the left

# --- Pod ---
pod_inner_wall = 1.6         # added to the base wall between body and slot
pod_outer_wall = 2.4
pod_end_wall = 2.4
divider_t = 2.4
pod_bottom_z = base_full_width_z   # pod underside starts here at the body
floor_t = 2.4
key_well_depth = 50.0        # key well is shallower so the fob is easy to grab
top_lead_in = 1.5            # 45 deg chamfer on the slot/well openings
pod_corner_r = 3.0

eps = 0.01

# --- Derived ---
slot_t = phone_max_t_cased + phone_clear_t                  # 18
slot_len = phone_max_w_cased + phone_clear_w                # 88
slot_y0 = base_half_y + pod_inner_wall                      # inner face of slot
slot_y1 = slot_y0 + slot_t
pod_y1 = slot_y1 + pod_outer_wall                           # pod outer face
pod_overhang = pod_y1 - base_half_y
# 45 deg underside: the bottom rises 1:1 going outward from the body
pod_outer_bottom_z = pod_bottom_z + pod_overhang
slot_floor_z = pod_bottom_z + (slot_y1 - base_half_y) + floor_t
key_floor_z = base_top_z - key_well_depth
x0, x1 = -base_len_x / 2, base_len_x / 2

# ============================================================
# HELPERS
# ============================================================

def load_3mf(path):
    """Read the (single-object) 3MF mesh with only the stdlib + numpy."""
    with zipfile.ZipFile(path) as z:
        xml = z.read("3D/3dmodel.model").decode()
    v = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', xml), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml), int)
    return trimesh.Trimesh(v, f, process=True)


def to_manifold(tm):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                               tri_verts=np.asarray(tm.faces, np.uint32)))


def cq_to_manifold(wp):
    shape = wp.val() if isinstance(wp, cq.Workplane) else wp
    verts, tris = shape.tessellate(0.01, 0.1)
    v = np.array([(p.x, p.y, p.z) for p in verts], np.float32)
    t = np.array(tris, np.uint32)
    tm = trimesh.Trimesh(v, t, process=True)
    tm.merge_vertices()
    return to_manifold(tm)


def box(xa, xb, ya, yb, za, zb):
    return cq.Workplane("XY").box(xb - xa, yb - ya, zb - za, centered=False).translate((xa, ya, za))


# ============================================================
# MODEL
# ============================================================
base = to_manifold(load_3mf(BASE_3MF))

# --- 1. cup sleeves: ring from each floor to the top, cut where windows are
adds, cuts = [], []
for s in (-1, +1):
    cx = s * cup_center_x
    zf = cup_floor_z[s]
    h = base_top_z - zf
    ring_od = base_bore_d + 2 * sleeve_overlap
    ring = (cq.Workplane("XY").workplane(offset=zf - eps).center(cx, 0)
            .circle(ring_od / 2).extrude(h))
    # the ring is wider than the body is thick: clip it so it never pokes out
    # of the -Y wall (the +Y side is covered by the pod)
    ring = ring.intersect(box(cx - ring_od, cx + ring_od,
                              -base_half_y + 0.3, base_half_y + 10, zf - 1, base_top_z + 1))
    adds.append(ring)
    # new bore with a 45 deg lead-in at the rim
    bore = (cq.Workplane("XY").workplane(offset=zf).center(cx, 0)
            .circle(bore_d / 2).extrude(h + 1))
    lead = (cq.Workplane("XY").workplane(offset=base_top_z - bore_lead_in).center(cx, 0)
            .circle(bore_d / 2).workplane(offset=bore_lead_in + eps)
            .circle(bore_d / 2 + bore_lead_in + eps).loft())
    cuts += [bore, lead]
    # keep the handle window on the open (-Y) side only; the pod closes +Y
    cuts.append(box(cx - window_half_w, cx + window_half_w,
                    -base_half_y - 10, -bore_d / 2 + 5, window_bottom_z, base_top_z + 1))

# --- 2. pod body: extruded YZ profile with a 45 deg underside
pod_y0 = base_half_y - 3.5   # reaches into the body wall to fill the +Y windows
profile = [
    (pod_y0, pod_bottom_z),
    (base_half_y, pod_bottom_z),
    (pod_y1, pod_outer_bottom_z),
    (pod_y1, base_top_z),
    (pod_y0, base_top_z),
]
pod = (cq.Workplane("YZ").workplane(offset=x0).polyline(profile).close()
       .extrude(base_len_x))
pod = pod.edges("|Z and >Y").fillet(pod_corner_r)  # round the outer vertical corners
adds.append(pod)

# --- 3. pod cavities
if phone_at_rear:
    sx0 = x0 + pod_end_wall
    sx1 = sx0 + slot_len
    kx0, kx1 = sx1 + divider_t, x1 - pod_end_wall
else:
    sx1 = x1 - pod_end_wall
    sx0 = sx1 - slot_len
    kx0, kx1 = x0 + pod_end_wall, sx0 - divider_t
assert kx1 - kx0 > 60, f"key well too short: {kx1 - kx0:.1f}"


def well(xa, xb, z_floor):
    body = box(xa, xb, slot_y0, slot_y1, z_floor, base_top_z + 1)
    # 45 deg lead-in chamfer at the opening
    lead = (cq.Workplane("XY").workplane(offset=base_top_z - top_lead_in)
            .center((xa + xb) / 2, (slot_y0 + slot_y1) / 2)
            .rect(xb - xa, slot_y1 - slot_y0)
            .workplane(offset=top_lead_in + eps)
            .rect(xb - xa + 2 * top_lead_in, slot_y1 - slot_y0 + 2 * top_lead_in)
            .loft())
    return body.union(lead)


cuts.append(well(sx0, sx1, slot_floor_z))
cuts.append(well(kx0, kx1, key_floor_z))

# --- booleans in manifold (base is a mesh)
result = base
for a in adds:
    result = result + cq_to_manifold(a)
for c in cuts:
    result = result - cq_to_manifold(c)

# ============================================================
# EXPORT
# ============================================================
os.makedirs(OUT_DIR, exist_ok=True)
m = result.to_mesh()
out = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=True)
stl_path = os.path.join(OUT_DIR, "etron_phone_cupholder.stl")
out.export(stl_path)

ext = out.extents
print(f"Exported {stl_path}")
print(f"bbox {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm, watertight={out.is_watertight}")
print(f"bore {bore_d} (cup {cup_d}), phone slot {slot_len:.0f} x {slot_t:.0f}, floor z={slot_floor_z:.1f}"
      f" -> slot depth {base_top_z - slot_floor_z:.0f}; key well {kx1 - kx0:.0f} x {slot_t:.0f} x {key_well_depth:.0f}")
print(f"pod overhang {pod_overhang:.1f} mm beyond body, underside z {pod_bottom_z}->{pod_outer_bottom_z:.1f}")
