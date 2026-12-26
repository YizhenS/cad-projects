"""Bedside lamp, draft 1: every part we print ourselves.

Unmodified JANBERRY parts (licensed, local only, never commit): tripod with
cable management, locking ring, shade. They are only read here for checks.

Heights are above the adapter's own bottom; the tripod top face is at 12.0.
Load path of a press: button -> clicker body -> tower -> LED base -> adapter ->
tripod. The shade is never loaded: the top cap floats `rim_gap` above it.

The ESP32 stands upright inside the tower, USB-C port down, so the cable comes
up through the tripod and the LED base. Board: components face +Y (the door).

Screws: M3, self-tapping into 2.7 mm pilots.
  3x M3x10 LED base to adapter   1x M3x6 tower to LED base
  2x M3x8  clicker body to tower

Run: python projects/bedside-lamps/draft.py   -> build/draft/
"""
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lib"), str(ROOT / "lib" / "fit_tests")]
import esp32_cradle as esp  # noqa: E402  (board size)
import lamp_coupons as lc  # noqa: E402
import magnet_clicker as mc  # noqa: E402
import ring_mount as rm  # noqa: E402
from plate_3mf import write_plate  # noqa: E402

OUT = ROOT / "build" / "draft"
SHADE = ROOT / "projects" / "bedside-lamps" / "Lampshades_stls" / "obj_5_Hex Big.stl"

# ============================================================
# PARAMETERS (mm)
# ============================================================
shade_h = 150.0
rim_gap = 0.6            # top cap above the shade rim
cap_r = 48.5             # Hex Big rim corners reach 46.9; recheck for other shades
cap_choice = 2           # index into mc.gaps: 2.2 mm, lightest click

# 1000 uF capacitor (measured 2026-12-26: 10 dia x 16.9, leads bendable). Lies on
# its side in the hollow adapter under the LED ring, off-centre so the USB cable
# passes; leads bend up through the LED base slots to the ring's power pads.
capacitor_d, capacitor_l = 10.0, 16.9
capacitor_y = -13.0      # axis offset from the lamp axis (cable runs up the middle)
# USB-C cable: sized for Apple's cables (about 4-4.5 mm) plus margin; plug at the
# USB-C spec maximum overmold
usb_cable_d = 5.0
plug_w, plug_t = 12.35, 6.5
plug_sweep_r = float(np.hypot(plug_w / 2, plug_t / 2))   # plug turned any way while threading it through

pilot_d, screw_d, head_d = 2.7, 3.4, 6.4

ledge_z = 16.0           # post flange rests here, inside the adapter
adapter_bore_r = 21.0
flange_t = 3.0
flange_r = lc.bore_r - 0.3
flange_screw_r = 25.7

stub_r, stub_bore_r = 15.0, 12.2    # LED ring slides over; USB-C plug fits through
socket_clear = 0.2
tower_r = 18.5
sleeve_bot = 34.0        # tower starts here, clear of the LEDs
socket_depth = 10.0
funnel_h = 10.0          # socket narrows to the plug hole, prints without support
plug_hole_r, plug_hole_y = 9.0, 3.5
cup_wall = 2.0
cup_socket = 8.0         # clicker body sits this deep in the cup

# ESP32 chamber
cham_w = esp.board_w + 1.0
cham_y = 8.5             # half depth
pcb_y = 2.0              # PCB underside; pins point to -Y
floor_gap = 1.5          # chamber floor above the funnel
end_clear = 1.0
hold = 2.5               # board ends gripped over this length
front_y = 10.7           # flat face that takes the door
door_t, lip_d, lip_t = 2.0, 4.0, 1.2
snap_l, snap_h, snap_out = 24.0, 1.2, 0.5

# ============================================================
# DERIVED
# ============================================================
rim_z = lc.hub_top + shade_h
click_z = rim_z + rim_gap - mc.z_lid                     # clicker's own origin
cup_r = mc.body_ro + mc.foot_clear + cup_wall
cup_floor = click_z - mc.mx.BELOW_PLATE - mc.pin_room
cone_top = cup_floor - 2.0
cone_bot = cone_top - (cup_r - tower_r)                  # 45 degrees, prints without support
stub_top = sleeve_bot + socket_depth
board_z = stub_top + funnel_h + floor_gap                # board's lower (USB) edge
cham_top = board_z + esp.board_l + end_clear
plug_y = pcb_y + esp.pcb_t + 1.6                         # centre of the USB-C port
assert cham_top + 5 < cup_floor, "no room for the board"
assert np.hypot(12.35 / 2, plug_y + 3.25) < stub_bore_r, "USB plug does not pass the LED base"
assert np.hypot(12.35 / 2, plug_y + 3.25 - plug_hole_y) < plug_hole_r, "USB plug does not pass the funnel"
assert np.hypot(cham_w / 2, cham_y) + 1.6 < tower_r


def cyl(r, a, b, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=a).center(x, y).circle(r).extrude(b - a)


def holes(r, angles, d, a, b):
    return (cq.Workplane("XY").workplane(offset=a).pushPoints(lc_polar(r, angles)).circle(d / 2).extrude(b - a))


def lc_polar(r, angles):
    return mc.polar(r, angles)


def radial(d, r0, r1, z, deg):
    return (cq.Workplane("YZ").workplane(offset=r0).center(0, z).circle(d / 2).extrude(r1 - r0)
            .rotate((0, 0, 0), (0, 0, 1), deg))


def make_adapter():
    """Prints as modelled, cone side on the bed."""
    core = cyl(lc.bore_r + 0.8, lc.seat_z, ledge_z).cut(cyl(adapter_bore_r, 0, 30))
    cuts = [holes(flange_screw_r, (0, 120, 240), pilot_d, ledge_z - 8, ledge_z + 1)]
    m = trimesh.boolean.union([lc.thread_ring(), lc.to_mesh(core)], engine="manifold")
    for c in cuts:
        for s in c.solids().vals():
            m = trimesh.boolean.difference([m, lc.to_mesh(cq.Workplane(obj=s))], engine="manifold")
    return m


def make_base():
    """LED ring seat and the stub the tower plugs onto. Prints upright."""
    z0, z1 = ledge_z, ledge_z + flange_t
    p = cyl(flange_r, z0, z1).union(cyl(rm.ri, z0, z1 + 1.2)).union(cyl(stub_r, z0, stub_top))
    p = p.faces(">Z").edges().chamfer(0.6).cut(cyl(stub_bore_r, z0 - 1, stub_top + 1))
    slots = cyl(20.6, z0 - 1, z1 + 0.5).cut(cyl(17.4, z0 - 2, z1 + 1))
    for a in (0, 120, 240):
        slots = slots.cut(cq.Workplane("XY").workplane(offset=z0 - 2).center(19, 0).rect(12, 7).extrude(9)
                          .rotate((0, 0, 0), (0, 0, 1), a))
    p = p.cut(slots).cut(holes(flange_screw_r, (0, 120, 240), screw_d, z0 - 1, z1 + 1))
    return p.cut(radial(pilot_d, stub_bore_r - 1, stub_r + 1, sleeve_bot + 5, 270))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def make_tower():
    """Socket, ESP32 chamber, and the cup for the clicker. Prints upright."""
    t = cyl(tower_r, sleeve_bot, cone_bot + 0.01)
    t = t.union(cq.Workplane("XY").workplane(offset=cone_bot).circle(tower_r)
                .workplane(offset=cone_top - cone_bot).circle(cup_r).loft())
    # flat front for the door, running back out to round at 45 degrees
    d = tower_r - front_y + 1
    flat0, flat1 = stub_top + 2.0, cham_top + 2.5
    wedge = (cq.Workplane("YZ").workplane(offset=-40)
             .polyline([(front_y, flat0), (front_y + d, flat0), (front_y + d, flat1 + d), (front_y, flat1)])
             .close().extrude(80))
    t = t.cut(wedge)
    plate = click_z + mc.z_bed
    t = t.union(cyl(cup_r, cone_top - 0.01, plate + cup_socket))
    t = t.cut(cyl(mc.body_ri - 2, cup_floor, plate + 1))
    t = t.cut(cyl(mc.body_ro + mc.foot_clear, plate, plate + cup_socket + 1))
    # socket and funnel
    t = t.cut(cyl(stub_r + socket_clear, sleeve_bot - 1, stub_top + 0.1))
    t = t.cut(cq.Workplane("XY").workplane(offset=stub_top).circle(stub_r + socket_clear)
              .workplane(offset=funnel_h).center(0, plug_hole_y).circle(plug_hole_r).loft())
    t = t.cut(cyl(plug_hole_r, stub_top + funnel_h - 0.01, board_z + 1, 0, plug_hole_y))
    # chamber, narrowing at the top into a wire passage to the switch
    w = cham_w / 2
    t = t.cut(box(-w, w, -cham_y, cham_y, board_z, cham_top))
    t = t.cut(cq.Workplane("XY").workplane(offset=cham_top - 0.01).rect(2 * w, 2 * cham_y).extrude(5, taper=45))
    t = t.cut(cyl(3.4, cham_top, cup_floor + 1))
    t = t.cut(box(-w, w, 0, front_y + 1, board_z, cham_top))                  # door opening
    # board ends: back stops at both ends, a low front lip at the USB end
    for x0, x1 in ((-w - 0.5, -9.5), (9.5, w + 0.5)):
        t = t.union(box(x0, x1, -cham_y - 0.5, pcb_y - 0.2, board_z - 0.5, board_z + hold))
        t = t.union(box(x0, x1, pcb_y + esp.pcb_t + 0.3, pcb_y + esp.pcb_t + 1.8, board_z - 0.5, board_z + 1.5))
        stop = box(x0, x1, -cham_y - 0.5, pcb_y - 0.2, board_z + esp.board_l - hold, cham_top + 0.5)
        ramp = (cq.Workplane("YZ").workplane(offset=x0)                        # 45 degree underside
                .polyline([(-cham_y - 0.5, board_z + esp.board_l - hold - 10.8),
                           (pcb_y - 0.2, board_z + esp.board_l - hold), (-cham_y - 0.5, board_z + esp.board_l - hold)])
                .close().extrude(x1 - x0))
        t = t.union(stop)
        # the 19-pin header rows end about 3.1 mm from the board ends, so keep the ramp behind the pins
        t = t.union(ramp.intersect(box(-40, 40, -cham_y - 1, pcb_y - 9.2, 0, 300)))
    z = (board_z + cham_top) / 2
    for s in (1, -1):                                                          # door snap grooves
        t = t.cut(box(min(s * w, s * (w + 0.7)), max(s * w, s * (w + 0.7)), front_y - 3.2, front_y - 1.6,
                      z - snap_l / 2 - 0.5, z + snap_l / 2 + 0.5))
    t = t.cut(radial(screw_d, stub_r, tower_r + 1, sleeve_bot + 5, 270))
    for a in (90, 270):
        t = t.cut(radial(screw_d, mc.body_ro - 1, cup_r + 1, click_z + 3, a))
    return t


def make_door():
    """Snap-in door. Prints outside face down."""
    w = cham_w / 2 - esp.lip_clear
    z0, z1 = board_z + esp.lip_clear, cham_top - esp.lip_clear
    d = box(-15, 15, front_y, front_y + door_t, board_z - 2, cham_top + 2)
    lip = box(-w, w, front_y - lip_d, front_y + 0.2, z0, z1)
    lip = lip.cut(box(-w + lip_t, w - lip_t, 0, 30, z0 + lip_t, z1 - lip_t))
    lip = lip.cut(box(-8.5, 8.5, 0, front_y, z0 - 1, z0 + 8))                  # USB-C shell
    d = d.union(lip)
    z = (board_z + cham_top) / 2
    for s in (1, -1):
        d = d.union(box(min(s * (w - 0.5), s * (w + snap_out)), max(s * (w - 0.5), s * (w + snap_out)),
                        front_y - 3.0, front_y - 3.0 + snap_h, z - snap_l / 2, z + snap_l / 2)
                    .edges("|Z").chamfer(0.25))
        x = s * (w - 1.5)                                                      # posts hold the board's top end
        d = d.union(box(x - 1.5, x + 1.5, pcb_y + esp.pcb_t + 0.4, front_y + 0.2,
                        board_z + esp.board_l - hold, cham_top - esp.lip_clear))
    vents = (cq.Workplane("XZ").workplane(offset=-front_y - 10)
             .pushPoints([(0, z + i * 6) for i in range(-3, 4)]).slot2D(16, 2).extrude(20))
    return d.cut(vents)


def make_board():
    """Stand-in for the real board: PCB, header rows, parts, USB-C plug."""
    w, b = esp.board_w / 2, board_z + 0.1
    t = b + esp.board_l
    y1 = pcb_y + esp.pcb_t
    m = box(-w, w, pcb_y, y1, b, t).union(box(-w + 3, w - 3, y1 - 0.1, pcb_y + esp.board_h - esp.pin_drop, b + 3, t - 3))
    h0 = b + (esp.board_l - esp.header_l) / 2                                # 19-pin rows, centred
    for s in (1, -1):
        x = s * esp.row_pitch / 2
        m = m.union(box(x - 1.27, x + 1.27, pcb_y - esp.pin_drop, pcb_y + 0.1, h0, h0 + esp.header_l))
    # USB-C socket shell sticks out past the board edge; the plug meets its face
    face = b - esp.usb_overhang
    m = m.union(box(-esp.usb_sock_w / 2, esp.usb_sock_w / 2, y1, y1 + esp.usb_sock_h,
                    face, face + esp.usb_sock_l))
    plug = box(-12.35 / 2, 12.35 / 2, plug_y - 3.25, plug_y + 3.25, face - 28, face - 0.3)
    return m, plug


def make_capacitor():
    """Stand-in for the capacitor can, lying along X inside the adapter."""
    z = lc.seat_z + 0.5 + capacitor_d / 2
    return (cq.Workplane("YZ").workplane(offset=-capacitor_l / 2).center(capacitor_y, z)
            .circle(capacitor_d / 2).extrude(capacitor_l))


def make_body():
    b = mc.make_body().translate((0, 0, click_z))
    for a in (90, 270):
        b = b.cut(radial(pilot_d, mc.body_ro - 7, mc.body_ro + 1, click_z + 3, a))
    return b


def make_top():
    """Top cap: clicker lid widened to cover the shade. Prints outside face down."""
    disc = cyl(cap_r, mc.z_lid, mc.z_lid + mc.lid_t).faces(">Z").edges().chamfer(0.8)
    disc = disc.cut(cyl(mc.outer_r - 1.0, mc.z_lid - 1, mc.z_lid + mc.lid_t + 1))
    return mc.make_lid().union(disc).translate((0, 0, click_z))


def licensed(origin=0.0):
    """Tripod, locking ring and shade in place, for checks and pictures."""
    tri = lc.moved(lc.load_3mf_object(lc.TRIPOD, 5), -lc.hub_axis[0], -lc.hub_axis[1], -lc.hub_offset)
    lock = lc.load_3mf_object(lc.TRIPOD, 1)
    lz = lc.hub_top + lc.shade_floor_t + 0.05
    turn = ((lz + 0.5 - lc.phase_z) % lc.pitch) / lc.pitch * 360
    lock = lc.moved(lc.moved(lock, *-lock.bounds.mean(0)[:2]), z=lz, deg=turn)
    shade = trimesh.load(SHADE)
    shade.apply_translation([*-shade.bounds.mean(0)[:2], lc.hub_top - shade.bounds[0, 2]])
    return {"tripod": tri, "lock": lock, "shade": shade}


def build():
    cap = mc.make_cap(mc.gaps[cap_choice], cap_choice + 1).translate((0, 0, click_z + mc.z_cap - 0.01))
    cad = {"led_base": make_base(), "tower": make_tower(), "tower_door": make_door(),
           "clicker_body": make_body(), "button": cap, "top_cap": make_top()}
    return {"adapter": make_adapter()} | {n: lc.to_mesh(p) for n, p in cad.items()}


def check(parts, lic):
    names, bad = list(parts), {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = lc.common(parts[a], parts[b])
            if v > (3.0 if {a, b} == {"clicker_body", "top_cap"} else 0.3):     # crush ribs
                bad[f"{a}/{b}"] = round(v, 2)
    for n, m in parts.items():
        for k in ("tripod", "lock"):
            # back the tripod off its cone seat by 0.05 mm, along the thread
            t = lc.moved(lic[k], z=-0.05, deg=-0.05 / lc.pitch * 360) if k == "tripod" else lic[k]
            if (v := lc.common(m, t)) > 0.3:
                bad[f"{n}/{k}"] = round(v, 2)
    capacitor = lc.to_mesh(make_capacitor())
    for k in ("tripod", "lock"):
        if (v := lc.common(capacitor, lic[k])) > 0.01:
            bad[f"capacitor/{k}"] = round(v, 2)
    assert np.hypot(abs(capacitor_y) + capacitor_d / 2, capacitor_l / 2) < adapter_bore_r - 0.5, "capacitor too big for the adapter"
    assert lc.seat_z + 0.5 + capacitor_d < ledge_z - 0.5, "capacitor hits the LED base"
    assert abs(capacitor_y) - capacitor_d / 2 > plug_sweep_r + 0.5, "capacitor blocks the USB plug path"
    assert usb_cable_d / 2 + 1.0 < abs(capacitor_y) - capacitor_d / 2, "cable rubs the capacitor"
    for nm, dummy in zip(("ESP32 board", "USB plug", "capacitor"), [*make_board(), make_capacitor()]):
        for n, m in parts.items():
            if (v := lc.common(m, lc.to_mesh(dummy))) > 0.01:
                bad[f"{nm}/{n}"] = round(v, 2)
    pressed = lc.moved(parts["button"], z=-mc.travel + 0.02)
    for n in ("clicker_body", "top_cap"):
        if (v := lc.common(pressed, parts[n])) > 0.01:
            bad[f"pressed button/{n}"] = round(v, 2)
    skin = lic["shade"].section([0, 0, 1], [0, 0, rim_z - 0.3]).vertices
    rim = np.hypot(*skin[:, :2].T)
    core = trimesh.creation.cylinder(rim.min() - 3, 400, sections=120)      # the shade file is a solid block
    shell = trimesh.boolean.difference([lic["shade"], core], engine="manifold")
    for n, m in parts.items():
        if (v := lc.common(m, shell)) > 0:
            bad[f"{n}/shade"] = round(v, 2)
    assert not bad, f"parts collide (mm3): {bad}"
    # the LED ring goes over the post; locking ring and shade go over the cup
    assert stub_r < rm.ring_id / 2 - 0.5 and cup_r < 32.45 - 1 and cup_r < lc.shade_hole_d / 2
    assert cap_r > rim.max() + 0.5, f"top cap does not cover the rim ({rim.max():.1f})"
    print(f"draft fits: {len(names)} parts, height above table {parts['button'].bounds[1, 2] + lc.hub_offset:.1f}, "
          f"shade rim radius {rim.min():.1f}-{rim.max():.1f}, "
          f"ESP32 is inside the tower")


def flat(m, flip=False, door=False):
    m = m.copy()
    if door:
        m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    if flip:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    m.apply_translation([*-m.bounds.mean(0)[:2], -m.bounds[0, 2]])
    return m


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    parts = build()
    for n, m in parts.items():
        assert m.is_watertight and m.body_count == 1, f"{n}: watertight {m.is_watertight}, bodies {m.body_count}"
        m.export(OUT / f"{n}.stl")
    if lc.TRIPOD.exists() and SHADE.exists():
        check(parts, licensed())
    else:
        print("JANBERRY files not found: fit against tripod and shade NOT checked")
    rows = [["top_cap", "adapter", "tower"], ["led_base", "clicker_body", "button", "tower_door"]]
    assert sorted(sum(rows, [])) == sorted(parts)
    placed, y = {}, 0.0
    for row in rows:
        ms = {n: flat(parts[n], flip=n == "top_cap", door=n == "tower_door") for n in row}
        x, h = 0.0, max(m.extents[1] for m in ms.values())
        for n, m in ms.items():
            placed[n] = lc.moved(m, x + m.extents[0] / 2, y + h / 2)
            x += m.extents[0] + 5
        y += h + 5
    write_plate(OUT / "draft_plate.3mf", placed)
    plate = trimesh.util.concatenate(list(placed.values()))
    plate.export(OUT / "plate_preview.stl")
    print("plate", plate.extents.round(1), f"volume {sum(m.volume for m in placed.values()) / 1000:.0f} cm3")
