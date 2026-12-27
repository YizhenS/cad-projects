"""Dining-table house: tissue tower, trivet/coaster house, salt & pepper porch.

Own parametric rebuild, sized for our items, in the style of the MakerWorld
"House tissue box" (Standard Digital File License: its files stay local).

X = left to right, Y = front (0) to back, Z = up. Three separate modules stand
side by side; their touching walls are flat, so they can be glued or left loose.

Print orientation, all without supports:
  tower_lower, trivet_house, porch   as modelled, floor on the bed
  tower_upper                        as modelled, joint edge on the bed
  roof                               stood on its front end

Run: python projects/table-house/table_house.py   -> build/table-house/
"""
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parents[2] / "build" / "table-house"

# ============================================================
# PARAMETERS (mm)
# ============================================================
# Items (user, 2026-12-26)
box_w, box_d, box_h = 124.0, 121.0, 228.0   # tissue box standing up, opening on the 228 x 124 side
trivet_d, trivet_stack = 180.0, 50.0        # round, widest one; 8 pieces of about 5 (user), 50 leaves room
coaster, coaster_stack = 120.0, 70.0        # square, "about"
shaker_d = 60.0                             # salt / pepper base, widest; 2 of them

clear = 3.0              # total, item in its bay
wall = 2.4
floor = 2.4
divider = 2.0

# Tissue tower
tower_slope = 0.914      # gable rise per mm of half width, as the original
z_split = 122.0          # colour / glue seam
lap_h = 5.0              # half-lap joint
lap_t = 1.0              # with lap_gap: exactly base 2 of fit test 1 against the same top
lap_gap = 0.25           # fit test 1: 0.15 very tight, 0.25 goes on easily (glued anyway)
slot_w = 18.0
slot_len = 110.0         # user; centred on the tissue box
slot_z = (floor + box_h / 2 - slot_len / 2, floor + box_h / 2 + slot_len / 2)

# Roof
roof_t = 4.5
roof_over_y = 3.0        # overhang front and back
roof_over_x = 7.0
liner_t = 2.0            # step under the roof that drops between the gables
liner_gap = 0.5          # per end

# Trivet house
eave = 85.0
house_slope = 0.77

# Porch
fence_h = 34.0
rail_h = 14.0
picket, picket_gap = 10.0, 4.0

connectors = False       # the user superglues the modules together (2026-12-27); True brings back the parts below
# Connectors, all on tower_lower. Right: dovetail rails, the low house slides down onto them; only its
# slots carry the clearance. Left: hooks that drop over the wall of the porch, which was printed plain.
rail_y = 12.8            # centre, from the front and from the back
rail_neck, rail_depth, rail_h_z = 8.0, 3.0, 26.0
rail_gap = 0.25          # per side, square to the faces
boss_t = 3.0             # extra wall thickness inside, behind a slot
boss_w = 20.8
hook_w, hook_t = 12.0, 2.4
hook_drop = 6.0          # reach down inside the porch wall
hook_gap = 0.5           # total, porch wall inside the hook
hook_end = 0.4           # to the porch's front and back walls, which stop it sliding
post_gap = 0.2           # one layer of air on the break-away post under each hook

# Windows and door: the original pieces, enlarged in the wall plane only (decor.py)
decor_scale = 1.35
recess = 0.6             # pocket in the wall that locates each piece for gluing
recess_gap = 0.3         # per side
round_d = 28.97          # original sizes
door_w, door_h, door_side = 28.0, 36.29, 24.75   # door_side: straight part below the arch
side_w, side_h, side_r = 25.0, 20.0, 3.0
trim_t, trim_h = 2.0, 5.0                         # red strip along the low house's gable

# ============================================================
# DERIVED
# ============================================================
bay_trivet = trivet_stack + clear
bay_coaster = coaster_stack + clear
in_d = bay_trivet + divider + bay_coaster     # shared inside depth
assert in_d >= box_d + clear and in_d >= 2 * shaker_d + clear
D = in_d + 2 * wall
tower_in = box_w + clear
TW = tower_in + 2 * wall
z_eave = floor + box_h + 2.0
z_peak = z_eave + tower_slope * TW / 2
house_in = trivet_d + clear + 1
HW = house_in + 2 * wall
h_peak = eave + house_slope * HW / 2
porch_in = shaker_d + clear + 1
PW = porch_in + 2 * wall
x_house, x_porch = TW, -PW
# centres on the assembled house: (x or y, z)
ROUND = [(TW / 2, 240.0), (x_house + HW / 2, 108.0)]          # front walls
DOOR = (x_house + 40.0, door_h * decor_scale / 2)             # stands on the table line
SIDE_LEFT = [(D / 2, 160.0), (D / 2, 205.0)]                  # tower, above the shakers
SIDE_RIGHT = (D / 2, 50.0)                                    # low house


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def prism(pts, y0, y1):
    """Extrude an XZ outline from y0 to y1."""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))


def gable(w, z_e, z_p):
    return [(0, 0), (w, 0), (w, z_e), (w / 2, z_p), (0, z_e)]


def make_tower():
    t = prism(gable(TW, z_eave, z_peak), 0, D)
    t = t.cut(box(wall, TW - wall, wall, D - wall, floor, z_peak + 1))
    slot = (cq.Workplane("XZ").center(TW / 2, sum(slot_z) / 2)
            .slot2D(slot_z[1] - slot_z[0], slot_w, 90).extrude(-(wall + 2)).translate((0, -1, 0)))
    t = t.cut(slot)
    lower = t.intersect(box(-1, TW + 1, -1, D + 1, -1, z_split + lap_h))
    o = wall - lap_t                                      # outer half left on the upper part
    keep = box(o, TW - o, o, D - o, -1, z_split + lap_h)
    lower = lower.intersect(box(-1, TW + 1, -1, D + 1, -1, z_split).union(keep))
    upper = t.intersect(box(-1, TW + 1, -1, D + 1, z_split, z_peak + 1))
    r = o - lap_gap
    h = lap_h + 0.3
    rec = box(r, TW - r, r, D - r, z_split - 1, z_split + h)
    # 45 degree ceiling, so the step prints without supports
    rec = rec.union(cq.Workplane("XY").workplane(offset=z_split + h).center(TW / 2, D / 2)
                    .rect(TW - 2 * r, D - 2 * r).extrude(lap_t + lap_gap, taper=45))
    return lower, upper.cut(rec)


def make_roof():
    """Chevron on the gables, with a liner that locates it between them."""
    n = math.hypot(1, tower_slope)
    dz = roof_t * n
    x0, x1 = -roof_over_x, TW + roof_over_x
    ze = z_eave - tower_slope * roof_over_x
    r = prism([(x0, ze), (TW / 2, z_peak), (x1, ze), (x1, ze + dz), (TW / 2, z_peak + dz), (x0, ze + dz)],
              -roof_over_y, D + roof_over_y)
    a = wall + 1.0
    za, dl = z_eave + tower_slope * a, liner_t * n
    y0, y1 = wall + liner_gap, D - wall - liner_gap
    # in two steps, a stair of about 45 degrees when printed on end
    for i, k in enumerate((0.5, 1.0)):
        d = dl * k
        r = r.union(prism([(a, za + 0.01), (TW / 2, z_peak + 0.01), (TW - a, za + 0.01),
                           (TW - a, za - d), (TW / 2, z_peak - d), (a, za - d)], y0 + i * 1.0, y1 - i * 1.0))
    return r


def make_house():
    h = prism(gable(HW, eave, h_peak), 0, D)
    h = h.cut(box(wall, HW - wall, wall, D - wall, floor, h_peak + 1))
    yd = wall + bay_coaster
    h = h.union(box(wall - 0.1, HW - wall + 0.1, yd, yd + divider, 0, eave))
    xc = wall + (boss_t if connectors else 0) + coaster + clear                          # coasters left, spare pocket right
    return h.union(box(xc, xc + divider, wall - 0.1, yd + 0.1, 0, eave))


def make_porch():
    p = box(0, PW, 0, D, 0, fence_h).cut(box(wall, PW - wall, wall, D - wall, floor, fence_h + 1))
    pitch = picket + picket_gap

    def gaps(length):
        n = int((length - picket) // pitch)
        s = (length - n * pitch) / 2
        return [s + i * pitch for i in range(n + 1)]
    for x in gaps(PW):                                   # front and back
        p = p.cut(box(x - picket_gap / 2, x + picket_gap / 2, -1, D + 1, rail_h, fence_h + 1))
    for y in gaps(D):                                    # outer side only; the tower side stays closed
        p = p.cut(box(-1, wall + 1, y - picket_gap / 2, y + picket_gap / 2, rail_h, fence_h + 1))
    return p.union(box(wall - 0.1, PW - wall + 0.1, D / 2 - divider / 2, D / 2 + divider / 2, 0, rail_h))


def cyl_y(d, x, z, y0, y1):
    return cq.Workplane("XZ").center(x, z).circle(d / 2).extrude(-(y1 - y0)).translate((0, y0, 0))


def dovetail(x, sign, y, z0, z1, g=0.0):
    """Rail outline growing from the wall plane x towards sign; g enlarges it into its slot."""
    n, d = rail_neck / 2 + g * math.sqrt(2), rail_depth + g
    tip = n + rail_depth - 0.5                       # blunt tips
    e = 0.01 if g else 0.3                           # slot: just through the face; rail: rooted in the wall
    pts = [(-e, n), (0, n), (rail_depth - 0.5, tip), (d, tip)]
    pts += [(a, -b) for a, b in reversed(pts)]
    return (cq.Workplane("XY").polyline([(x + sign * a, y + b) for a, b in pts]).close()
            .extrude(z1 - z0).translate((0, 0, z0)))


def add_rails(p):
    for y in (rail_y, D - rail_y):
        p = p.union(dovetail(TW, 1, y, 0, rail_h_z))
    return p


def hook_ys():
    return wall + hook_end, D - wall - hook_end - hook_w


def add_hooks(p):
    xi = -(wall + hook_gap)                          # inner face of the hook
    xo, zu = xi - hook_t, fence_h + 0.6              # clear of the wall top, so both stand on the table
    for y in hook_ys():
        p = p.union(prism([(0.3, zu), (xi, zu), (xi, zu - hook_drop), (xo, zu - hook_drop), (xo, zu + 2.5),
                           (0, zu + 2.5 - xo), (0.3, zu + 2.5 - xo)], y, y + hook_w))
    return p


def make_posts():
    """Print-only posts under the hook tips; they snap off."""
    xi = -(wall + hook_gap)
    zt = fence_h + 0.6 - hook_drop - post_gap
    out = []
    for y in hook_ys():
        out.append(box(xi - hook_t, xi, y, y + hook_w, 0, zt).union(box(xi - hook_t - 5, xi + 1.2, y, y + hook_w, 0, 0.6)))
    return out


def add_slots(p, x, sign, ys=None, g=None):
    """p's wall face is at x, its inside lies towards sign. Assembled position."""
    g = rail_gap if g is None else g
    top = rail_h_z + 1.0                             # 1 mm spare, so everything stands on the table
    for y in ys or (rail_y, D - rail_y):
        a, b = x + sign * (wall - 0.1), x + sign * (wall + boss_t)
        z = top + 2.0
        # 45 degree top, so coasters slide past it
        p = p.union(cq.Workplane("XZ").polyline([(a, 0), (b, 0), (b, z), (a, z + boss_t + 0.1)]).close()
                    .extrude(-boss_w).translate((0, y - boss_w / 2, 0)))
        p = p.cut(dovetail(x, sign, y, -1, top, g))
        p = p.cut(dovetail(x, sign, y, -1, 0.6, g + 0.3))     # room for the squashed first layers
    return p


def cut_recesses(p):
    """Shallow pockets for the windows and door, in assembled position."""
    k, g = decor_scale, recess_gap
    front = cq.Workplane("XZ")                       # normal is -Y, so extrude(-recess) goes into the wall
    for x, z in ROUND:
        p = p.cut(front.center(x, z).circle(round_d * k / 2 + g).extrude(-recess))
    w, zs, zt = door_w * k / 2 + g, door_side * k, door_h * k + g
    p = p.cut(front.center(DOOR[0], 0).moveTo(-w, -1).lineTo(w, -1).lineTo(w, zs)
              .threePointArc((0, zt), (-w, zs)).close().extrude(-recess))
    for x, y, z in [(0, *c) for c in SIDE_LEFT] + [(TW + HW, *SIDE_RIGHT)]:
        p = p.cut(cq.Workplane("XY").box(2 * recess, side_w * k + 2 * g, side_h * k + 2 * g)
                  .edges("|X").fillet(side_r * k).translate((x, y, z)))
    return p


def make_trim():
    t = trim_h
    return prism([(0, eave - t), (0, eave), (HW / 2, h_peak), (HW, eave), (HW, eave - t), (HW / 2, h_peak - t)],
                 -trim_t, 0).translate((x_house, 0, 0))


def make_items():
    yb = wall + bay_coaster + divider
    return {
        "tissue_box": box(0, box_w, 0, box_d, 0, box_h).translate((wall + clear / 2, wall + clear / 2, floor + .01)),
        "trivets": cyl_y(trivet_d, x_house + HW / 2, floor + trivet_d / 2 + .01, yb + 1, yb + 1 + trivet_stack),
        "coasters": box(0, coaster, 0, coaster_stack, 0, coaster)
        .translate((x_house + wall + (boss_t if connectors else 0) + clear / 2, wall + clear / 2, floor + .01)),
        "shaker_1": cq.Workplane("XY").circle(shaker_d / 2).extrude(110)
        .translate((x_porch + PW / 2, D / 4 + wall / 2, floor + .01)),
        "shaker_2": cq.Workplane("XY").circle(shaker_d / 2).extrude(110)
        .translate((x_porch + PW / 2, D * 3 / 4 - wall / 2, floor + .01)),
    }


def overlap(a, b):
    c = a.intersect(b)
    return c.val().Volume() if c.vals() else 0.0


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    lower, upper = make_tower()
    parts = {"tower_lower": lower, "tower_upper": upper, "roof": make_roof(),
             "trivet_house": make_house().translate((x_house, 0, 0)),
             "porch": make_porch().translate((x_porch, 0, 0))}
    for n in ("tower_lower", "tower_upper", "trivet_house"):
        parts[n] = cut_recesses(parts[n])
    if connectors:
        parts["tower_lower"] = lower = add_hooks(add_rails(parts["tower_lower"]))
        parts["trivet_house"] = add_slots(parts["trivet_house"], x_house, 1)
    parts["trim"] = make_trim()
    items = make_items()
    names = list(parts)
    bad = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (v := overlap(parts[a], parts[b])) > 0.01:
                bad[a, b] = round(v, 2)
        for k, it in items.items():
            if (v := overlap(parts[a], it)) > 0.01:
                bad[a, k] = round(v, 2)
    assert not bad, f"collisions (mm3): {bad}"
    # the tissue box must lift straight out with the roof off
    sweep = box(0, box_w, 0, box_d, 0, 330).translate((wall + clear / 2, wall + clear / 2, floor + .01))
    assert overlap(sweep, lower) + overlap(sweep, upper) < 0.01, "box cannot be loaded from the top"
    # joints must really locate
    assert overlap(upper.translate((0.4, 0, 0)), lower) > 1 and overlap(upper.translate((0, 0.4, 0)), lower) > 1
    assert overlap(parts["roof"].translate((0, 1, 0)), upper) > 1 and overlap(parts["roof"].translate((1, 0, 0)), upper) > 1
    for n, out in (("trivet_house", 1), ("porch", -1)) if connectors else ():
        m = parts[n]
        for dz in (5, 15, 30):
            assert overlap(m.translate((0, 0, dz * out)), lower) < 0.01, f"{n} does not come off"   # the tower lifts off the porch
        assert overlap(m.translate((out * 0.7, 0, 0)), lower) > 1, f"{n} can be pulled away"
        assert min(overlap(m.translate((0, dy, 0)), lower) for dy in (-0.6, 0.6)) > 1, f"{n} slides front to back"
    print("fit checks passed")
    total = 0
    for n, p in parts.items():
        assert p.solids().size() == 1 and p.val().isValid(), n
        cq.exporters.export(p, str(OUT / f"asm_{n}.stl"), tolerance=0.01, angularTolerance=0.1)
        q = p.rotate((0, 0, 0), (1, 0, 0), 90) if n in ("roof", "trim") else p
        b = q.val().BoundingBox()
        assert max(b.xlen, b.ylen) < 246 and b.zlen < 250, f"{n} does not fit the P2S"
        if n == "tower_lower" and connectors:
            posts = make_posts()
            assert all(overlap(o, p) < 0.01 and o.solids().size() == 1 for o in posts)
            for i, o in enumerate(posts):
                cq.exporters.export(o.translate((-b.xmin, -b.ymin, -b.zmin)), str(OUT / f"post_{i + 1}.stl"))
        cq.exporters.export(q.translate((-b.xmin, -b.ymin, -b.zmin)), str(OUT / f"{n}.stl"),
                            tolerance=0.01, angularTolerance=0.1)
        v = p.val().Volume() / 1000
        total += v
        print(f"{n}: {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}, {v:.0f} cm3")
    for n, p in items.items():
        cq.exporters.export(p, str(OUT / f"item_{n}.stl"))
    print(f"assembled: {PW + TW + HW:.0f} wide x {D + 2 * roof_over_y:.0f} deep x "
          f"{z_peak + roof_t * math.hypot(1, tower_slope):.0f} tall, {total:.0f} cm3 (solid PLA {total * 1.24:.0f} g)")
