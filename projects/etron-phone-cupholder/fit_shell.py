"""Fast fit-test shells for model.py: same outside dimensions, no supports.

  fit_lower.stl  in-bin part, z 0..100: open thin-wall tube + 2 cross ribs
  fit_upper.stl  z 100..top, exported upside down (top deck on the bed):
                 deck with the real openings, outer skirt down to the wing
                 underside (z 122) and the rim (z 100), full-depth phone slot,
                 fins that trace the 45 deg brace, tabs that plug into fit_lower.

Not represented: the wing underside is open (only its outline is there), the
tray and cups have no floor, and top edges/rims are square instead of rounded.

Run:  ~/.claude/skills/parametric-3d-printing/.venv/bin/python fit_shell.py
"""
import os

import manifold3d as mf
import numpy as np

import model as M

CS, MF = mf.CrossSection, mf.Manifold

# ============================================================
# PARAMETERS (mm)
# ============================================================
t = 0.86                 # wall = 2 extrusion lines (0.4 nozzle)
deck_t = 1.2             # 5 layers at 0.24
rib_x = (-33.0, 33.0)    # cross ribs in the lower tube
tab_len, tab_w, tab_t = 8.0, 24.0, 1.7
tab_clear = 0.4          # tabs to the inside of the lower tube
fin_x = (-84.0, -45.0, -8.56, 30.0, 84.0)
dz = 0.5                 # slice pitch when tracing the plug
zj = M.bin_depth         # joint height (rim)


# ============================================================
# HELPERS
# ============================================================
def rr(xa, xb, ya, yb, r):
    pts = []
    for cx, cy, a0 in ((xb - r, yb - r, 0), (xa + r, yb - r, 90),
                       (xa + r, ya + r, 180), (xb - r, ya + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 17)):
            pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return CS([np.array(pts)])


def inset(cs, d):
    return cs.offset(-d, mf.JoinType.Round, 2.0, 64)


def ext(cs, za, zb):
    return cs.extrude(zb - za).translate((0, 0, za))


def ring(cs, za, zb):
    return ext(cs - inset(cs, t), za, zb)


def prism_yz(pts, xa, xb):
    """Extrude a convex YZ polygon along X."""
    p = [(x, y, z) for x in (xa, xb) for y, z in pts]
    return MF.hull_points(np.array(p, float))


def prism_xz(pts, ya, yb):
    p = [(x, y, z) for y in (ya, yb) for x, z in pts]
    return MF.hull_points(np.array(p, float))


# ============================================================
# LOWER: solid outside surface minus an inset cavity
# ============================================================
low = M.result.trim_by_plane((0, 0, -1), -zj)


def outline(z):
    return low.slice(float(np.clip(z, 0.01, zj - 0.01))).hull()


zs = np.append(np.arange(0, zj, dz), zj)
outer = [outline(z) for z in zs]
# at each height stay a wall away from the surface above and below too
k = int(np.ceil(t / dz))
cav = []
for i in range(len(zs)):
    c = outer[i]
    for j in range(max(0, i - k), min(len(zs), i + k + 1)):
        c = c ^ outer[j]
    cav.append(inset(c, t))
th = 0.002


def stack(sections):
    return MF.batch_boolean(
        [MF.batch_hull([ext(sections[i], zs[i], zs[i] + th),
                        ext(sections[i + 1], zs[i + 1], zs[i + 1] + th)])
         for i in range(len(zs) - 1)], mf.OpType.Add)


solid, cavity = stack(outer), stack(cav)
cavity = cavity + ext(cav[0], -1, 0.01) + ext(cav[-1], zj - 0.01, zj + 1)
ribs = MF()
for x in rib_x:
    ribs += MF.cube((t, 200, zj - tab_len - 2)).translate((x - t / 2, -100, 0))
lower = (solid - cavity) + (ribs ^ solid)
lower = lower.trim_by_plane((0, 0, -1), -zj)

# ============================================================
# UPPER
# ============================================================
col = rr(M.x0, M.x1, M.y_min, M.H, M.corner_r)
top = rr(M.x0, M.x1, M.y_min, M.y_max, M.corner_r)
slot = rr(M.px0, M.px1, M.pyc - M.phone_slot_t / 2, M.pyc + M.phone_slot_t / 2, M.phone_slot_r)
tray = rr(M.tx0, M.tx1, M.wy0, M.wy1, M.pocket_r)
cups = CS.circle(M.bore_d / 2, 180)
cups = cups.translate((-M.cup_center_x, 0)) + cups.translate((M.cup_center_x, 0))
openings = cups + slot + tray

upper = ext(top - openings, M.top_z - deck_t, M.top_z)
upper += ring(top, M.wing_under_z, M.top_z)
upper += ring(col, zj, M.top_z)
# phone slot: walls + floor (18 mm bridge when printed upside down)
slot_out = slot.offset(t, mf.JoinType.Round, 2.0, 64)
upper += ext(slot_out, M.phone_floor_z - deck_t, M.top_z) - ext(slot, M.phone_floor_z, M.top_z + 1)
# fins: widen at 45 deg, then follow the real 45 deg brace
ya, yg, zu, g = M.H - t / 2, M.H + M.gusset, M.wing_under_z, M.gusset
yw = M.wy0 - 0.3
for x in fin_x:
    fin = prism_yz([(ya, M.top_z - 0.5), (yw, M.top_z - 0.5), (yw, zu + yg - yw),
                    (ya, zu + yg - yw)], x - t / 2, x + t / 2)
    fin += prism_yz([(ya, zu + yg - yw), (yw, zu + yg - yw), (yg, zu),
                     (M.H, zu - g), (ya, zu - g)], x - t / 2, x + t / 2)
    upper += fin
# tabs: corbel in at 45 deg from the skin, then drop into the lower tube
in_y = outer[-1].bounds()[3] - t - tab_clear
in_x = outer[-1].bounds()[2] - t - tab_clear
for x in (-66.0, 0.0, 66.0):
    for s, skin in ((+1, M.H - t / 2), (-1, -M.y_min - t / 2)):
        step = skin - (in_y - tab_t)
        pts = [(s * skin, zj + 0.3 + step), (s * skin, zj + 0.3), (s * in_y, zj + 0.3),
               (s * in_y, zj - tab_len), (s * (in_y - tab_t), zj - tab_len),
               (s * (in_y - tab_t), zj + 0.3)]
        a = prism_yz([pts[0], pts[1], pts[5]], x - tab_w / 2, x + tab_w / 2)
        b = prism_yz([(s * in_y, zj + 0.8), pts[3], pts[4], (s * (in_y - tab_t), zj + 0.3)],
                     x - tab_w / 2, x + tab_w / 2)
        upper += a + b
for s in (-1, 1):
    skin = M.x1 - t / 2
    step = skin - (in_x - tab_t)
    a = prism_xz([(s * skin, zj + 0.3 + step), (s * skin, zj + 0.3),
                  (s * (in_x - tab_t), zj + 0.3)], -tab_w / 2, tab_w / 2)
    b = prism_xz([(s * in_x, zj + 0.8), (s * in_x, zj - tab_len),
                  (s * (in_x - tab_t), zj - tab_len), (s * (in_x - tab_t), zj + 0.3)],
                 -tab_w / 2, tab_w / 2)
    upper += a + b

# ============================================================
# CHECKS
# ============================================================
full = M.result
assert (lower ^ upper).volume() < 1e-3, "the two halves collide"
for z in (1, 30, 58, 64, 68, 75, 95):
    d = lower.slice(z).hull() - full.slice(z).hull()
    e = full.slice(z).hull() - lower.slice(z).hull()
    print(f"z={z:5.1f} lower outline vs real part: +{d.area():.2f} / -{e.area():.2f} mm2")
    assert d.area() < 5 and e.area() < 5
for z in (101, 106, 125, 150, 165):
    a, b = upper.slice(z).hull(), full.slice(z).hull()
    print(f"z={z:5.1f} upper outline vs real part: +{(a - b).area():.2f} / -{(b - a).area():.2f} mm2")
    assert (a - b).area() < 5 and (b - a).area() < 5

# ============================================================
# EXPORT (print orientation)
# ============================================================
upper_print = upper.rotate((180, 0, 0)).translate((0, 0, M.top_z))
total = 0
for name, m in (("fit_lower", lower), ("fit_upper", upper_print)):
    tm = M.manifold_to_trimesh(m.simplify(0.002))
    tm.export(os.path.join(M.OUT_DIR, name + ".stl"))
    n, c, ar = tm.face_normals, tm.triangles_center, tm.area_faces
    bad = (n[:, 2] < -np.sin(np.radians(50))) & (c[:, 2] > tm.bounds[0][2] + 0.3)
    grams = tm.volume * 1.24e-3
    total += grams
    print(f"{name}: {tm.extents.round(1)} mm, watertight={tm.is_watertight}, "
          f"bodies={len(m.decompose())}, {grams:.0f} g PLA, "
          f"steep overhang {ar[bad].sum() / 100:.1f} cm2")
    for lo in np.unique(np.floor(c[bad, 2] / 2) * 2):
        q = bad & (np.floor(c[:, 2] / 2) * 2 == lo)
        print(f"    overhang at print z {lo:.0f}-{lo + 2:.0f}: {ar[q].sum():.0f} mm2")
    assert tm.is_watertight
print(f"total {total:.0f} g")
