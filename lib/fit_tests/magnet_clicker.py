"""Desk clicker: magnet-breakaway button over an MX switch.

Magnets in the cap's flange hang from magnets in the lid. A press breaks them
apart, the cap drops `travel` onto a hard stop and closes the switch; the
switch spring pushes it back until the magnets snap home.

Z=0 is the top of the switch plate. Every part prints without supports:
Fit-test plate ID dots (raised): caps 1-3 dots on the button, body 4, lid 5,
foot 6 on their outside walls.

  body  as modelled (plate underside on the bed)
  cap   as modelled (flange on the bed)
  lid   flipped, outside face on the bed, magnet pockets up
  foot  as modelled (pad recesses on the bed)

Run: python lib/fit_tests/magnet_clicker.py   -> build/clicker/*.stl
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))
import marks  # noqa: E402
import mx_switch as mx  # noqa: E402
from plate_3mf import write_plate  # noqa: E402

# ============================================================
# PARAMETERS (mm)
# ============================================================
# Magnets: MEASURE, the kit listing gives diameters only
magnet_d = 4.0
magnet_t = 2.0
magnet_fit = 0.3         # added to pocket diameter: 4.3 pocket, from the fit test 2 gauge (4.2 was too tight)
n_magnets = 3
magnet_r = 19.5          # pitch radius, outside the button so presses stay inside it

# Click
gaps = (1.2, 1.6, 2.2)   # magnet face to face at rest, one cap each (firm -> light)
travel = 2.7             # cap drop to the hard stop
stem_preload = 0.5       # stem held down this much at rest, removes rattle

# Button and flange
button_r = 15.0
button_clear = 0.4       # per side, button in lid
button_proud = 1.5       # button above the lid when fully pressed
flange_r = 24.5
flange_clear = 0.5       # per side, flange in body
flange_t = 5.2
key_w = 3.0              # anti-rotation ribs, keep magnets lined up
key_depth = 1.6
key_clear = 0.4

# Shell
wall = 2.4
lid_t = 3.4
skirt_t = 2.0
skirt_h = 6.0
skirt_clear = 0.2        # per side
crush = 0.1              # crush ribs reach this far past the body wall
foot_floor = 2.4
foot_clear = 0.2
socket_h = 3.0
pin_room = 5.0           # below the pin tips, for wires
wire_w = 5.0
pad_d = 10.0             # stick-on rubber bumper
pad_depth = 0.8

# ============================================================
# DERIVED
# ============================================================
z_bed = -mx.PLATE_T
z_cap = mx.STEM_ABOVE - stem_preload      # cap underside at rest
z_stop = z_cap - travel
z_lid = z_cap + flange_t                  # lid underside = flange top at rest
body_ri = flange_r + flange_clear
body_ro = body_ri + wall
skirt_ri = body_ro + skirt_clear
outer_r = skirt_ri + skirt_t
button_h = lid_t + travel + button_proud
foot_top = z_bed
foot_bottom = -mx.BELOW_PLATE - pin_room - foot_floor
magnet_angles = [i * 360 / n_magnets for i in range(n_magnets)]
key_angles = [60, 180, 300]

assert z_stop > mx.HOUSING_ABOVE + 0.3, "cap would hit the switch housing"
assert 2.6 < stem_preload + travel < mx.TRAVEL - 0.3, "switch not actuated, or bottoms out"
assert flange_t - magnet_t - max(gaps) >= 0.8, "flange too thin under the magnets"


def cyl(r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r).extrude(z1 - z0)


def ring(ro, ri, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0)


def polar(r, angles):
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in angles]


def keys(width, r_in, z0, z1):
    out = None
    for a in key_angles:
        k = (cq.Workplane("XY").workplane(offset=z0)
             .center((r_in + body_ro - 0.5) / 2, 0)
             .rect(body_ro - 0.5 - r_in, width).extrude(z1 - z0)
             .rotate((0, 0, 0), (0, 0, 1), a))
        out = k if out is None else out.union(k)
    return out


def make_body():
    b = cyl(body_ro, z_bed, z_lid).cut(cyl(body_ri, z_stop, z_lid + 1))
    b = b.cut(cyl(button_r, 0, z_stop + 1))            # well around the switch
    b = b.union(keys(key_w, body_ri - key_depth, z_stop - 0.5, z_lid))
    return b.cut(mx.cutout())


def make_cap(gap, dots):
    flange = cyl(flange_r, 0, flange_t).faces("<Z").edges().chamfer(0.4)
    flange = flange.cut(keys(key_w + 2 * key_clear, body_ri - key_depth - key_clear, -1, flange_t + 1))
    button = cyl(button_r, flange_t - 0.5, flange_t + button_h).faces(">Z").edges().fillet(1.2)
    c = flange.union(button)
    c = c.cut(cq.Workplane("XY").workplane(offset=flange_t - magnet_t - gap)
              .pushPoints(polar(magnet_r, magnet_angles))
              .circle((magnet_d + magnet_fit) / 2).extrude(magnet_t + gap + 1))
    return c.union(marks.cq_dots(dots, 0, 0, flange_t + button_h))


def make_lid():
    lid = cyl(outer_r, z_lid, z_lid + lid_t).faces(">Z").edges().chamfer(0.6)
    lid = lid.union(ring(outer_r, skirt_ri, z_lid - skirt_h, z_lid + 0.5))
    ribs = (cq.Workplane("XY").workplane(offset=z_lid - skirt_h)
            .pushPoints(polar(body_ro - crush + 0.6, [30 + 60 * i for i in range(6)]))
            .circle(0.6).extrude(skirt_h + 0.5))
    lid = lid.union(ribs)
    lid = lid.cut(cyl(button_r + button_clear, z_lid - 1, z_lid + lid_t + 1))
    return lid.cut(cq.Workplane("XY").workplane(offset=z_lid - 1)
                   .pushPoints(polar(magnet_r, magnet_angles))
                   .circle((magnet_d + magnet_fit) / 2).extrude(1 + magnet_t))


def make_foot():
    f = cyl(outer_r, foot_bottom, foot_top + socket_h).faces("<Z").edges().chamfer(0.6)
    f = f.cut(cyl(body_ri - 2, foot_bottom + foot_floor, foot_top + 1))
    f = f.cut(cyl(body_ro + foot_clear, foot_top, foot_top + socket_h + 1))
    f = f.cut(cq.Workplane("XY").workplane(offset=foot_bottom - 1)
              .pushPoints(polar(outer_r - pad_d / 2 - 2.5, [60, 180, 300]))
              .circle(pad_d / 2 + 0.25).extrude(1 + pad_depth))
    notch = (cq.Workplane("XY").workplane(offset=foot_bottom + foot_floor)
             .center(outer_r - 4, 0).rect(16, wire_w).extrude(wire_w))
    return f.cut(notch)


def overlap(a, b):
    c = a.intersect(b)
    return c.val().Volume() if c.vals() else 0.0


def check(body, caps, lid, foot):
    """Assembled, the parts must clear each other at rest and fully pressed."""
    eps = 0.01
    sw = mx.envelope
    pairs = {"body/switch": (body, sw()), "foot/switch": (foot, sw()), "body/foot": (body, foot)}
    for i, c in enumerate(caps, 1):
        rest = c.translate((0, 0, z_cap - eps))
        down = c.translate((0, 0, z_stop + eps))
        pairs |= {
            f"cap{i} rest/lid": (rest, lid), f"cap{i} rest/body": (rest, body),
            f"cap{i} down/lid": (down, lid), f"cap{i} down/body": (down, body),
            f"cap{i} down/switch": (down, sw(stem_preload + travel)),
        }
    bad = {k: round(v, 3) for k, p in pairs.items() if (v := overlap(*p)) > 1e-3}
    assert not bad, f"parts collide (mm3): {bad}"
    # the stops must really stop the cap
    c = caps[0]
    assert overlap(c.translate((0, 0, z_cap + 0.1)), lid) > 1, "lid does not retain cap"
    assert overlap(c.translate((0, 0, z_stop - 0.1)), body) > 1, "no hard stop"
    assert overlap(c.rotate((0, 0, 0), (0, 0, 1), 4).translate((0, 0, z_cap - eps)), body) > 0.1, \
        "keys do not stop rotation"
    v = overlap(lid, body)
    assert 0 < v < 20, f"crush ribs wrong: {v}"
    print(f"fit checks passed ({len(pairs)} pairs, crush ribs {v:.1f} mm3)")


def save(part, name, out):
    for s in part.vals():
        assert s.isValid(), name
    assert part.solids().size() >= 1, name
    cq.exporters.export(part, str(out / f"{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    b = part.val().BoundingBox()
    print(f"{name}: {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}, solids {part.solids().size()}")


if __name__ == "__main__":
    out = ROOT / "build" / "clicker"
    out.mkdir(parents=True, exist_ok=True)
    body, lid, foot = make_body(), make_lid(), make_foot()
    caps = [make_cap(g, i) for i, g in enumerate(gaps, 1)]
    check(body, caps, lid, foot)

    # ID dots for the fit-test plate only (draft.py reuses the plain parts):
    # caps 1-3 carry their own, body 4, lid 5, foot 6, raised on the outside walls
    body_z = (z_bed + socket_h + z_lid - skirt_h) / 2
    tags = {"body": marks.cq_dots_side(4, body_ro, body_z),
            "lid": marks.cq_dots_side(5, outer_r, z_lid - skirt_h / 2),
            "foot": marks.cq_dots_side(6, outer_r, (foot_bottom + foot_top + socket_h) / 2)}
    assert overlap(tags["body"], lid) < 1e-3 and overlap(tags["body"], foot) < 1e-3, "body dots hit lid or foot"
    body, lid, foot = body.union(tags["body"]), lid.union(tags["lid"]), foot.union(tags["foot"])

    flat = lambda p: p.translate((0, 0, -p.val().BoundingBox().zmin))  # noqa: E731
    parts = {f"cap_{i}_gap{g}": c for i, (g, c) in enumerate(zip(gaps, caps), 1)}
    parts |= {"body": flat(body), "lid": flat(lid.rotate((0, 0, 0), (1, 0, 0), 180)), "foot": flat(foot)}
    for name, p in parts.items():
        assert p.solids().size() == 1, f"{name} is in pieces"
        save(p, name, out)
    pitch = 2 * outer_r + 6
    plate = cq.Compound.makeCompound(
        [p.translate(((i % 3) * pitch, (i // 3) * pitch, 0)).val() for i, p in enumerate(parts.values())])
    save(cq.Workplane(obj=plate), "plate_all", out)
    label = {"cap_1_gap1.2": "1 dot - cap gap 1.2 (firm)", "cap_2_gap1.6": "2 dots - cap gap 1.6",
             "cap_3_gap2.2": "3 dots - cap gap 2.2 (light)", "body": "4 dots - body",
             "lid": "5 dots - lid", "foot": "6 dots - foot"}
    placed = {}
    for i, name in enumerate(parts):
        placed[label[name]] = m = trimesh.load(out / f"{name}.stl")
        m.apply_translation([(i % 3) * pitch, (i // 3) * pitch, 0])
    write_plate(out / "clicker_plate.3mf", placed)

    # section through a magnet, for checking by eye
    half = cq.Workplane("XY").box(200, 100, 200).translate((0, 50, 0))
    asm = [body, lid, foot, caps[1].translate((0, 0, z_cap)), mx.envelope(stem_preload)]
    save(cq.Workplane(obj=cq.Compound.makeCompound([s.intersect(half).val() for s in asm])), "section", out)
    print(f"assembled: {2 * outer_r:.1f} dia x {z_cap + flange_t + button_h - foot_bottom:.1f} tall")
