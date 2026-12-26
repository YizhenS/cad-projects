"""Loose-fit cradle and lid for the Inland ESP32 (USB-C) board, pins down.

Layout follows a remixable ESP32 box (centre rail, open header slots, USB
notch, vented lid), redrawn because that box is too short for this board.
Z=0 is the bed. Cradle prints as modelled, lid prints outside face down.

Run: python lib/fit_tests/esp32_cradle.py   -> build/esp32/*.stl
"""
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]

# ============================================================
# PARAMETERS (mm)
# ============================================================
board_l = 54.5           # measured 2026-12-26, PCB only (USB-C shell adds 2.0)
board_w = 25.6           # measured
board_h = 13.3           # measured 2026-12-26, pin tips to tallest part
pcb_t = 1.6
# USB-C socket (user measured 2026-12-26): its shell sticks out 2 mm past the
# board's short edge, and its top is level with the other components
usb_overhang = 2.0
# 38-pin board (user counted 19 per side, 2026-12-26); rows 0.9 in apart on this 25.6 wide board
pins_per_side = 19
row_pitch = 22.86
header_l = pins_per_side * 2.54
usb_sock_w, usb_sock_h, usb_sock_l = 8.94, 3.2, 7.35   # standard mid-mount USB-C socket
pin_drop = 8.5           # header plastic + pins below the PCB (standard 2.54 header)
clear = 0.5              # per side around the board

wall = 2.0
floor_t = 1.6
rail_w = 17.0            # centre rail, clears header rows 22.86 or wider
end_ledge = 3.0          # board ends rest on these
usb_w = 15.0             # USB-C plug overmolds are at most 12.35 x 6.5 by spec
usb_h = 7.0
corner_r = 3.0

lid_t = 2.0
lip_h = 2.0
lip_t = 1.2
lip_clear = 0.15         # per side, friction fit
post = 2.5               # lid posts holding down the two corners away from USB
post_gap = 0.4

# ============================================================
# DERIVED
# ============================================================
cav_l, cav_w = board_l + 2 * clear, board_w + 2 * clear
out_l, out_w = cav_l + 2 * wall, cav_w + 2 * wall
seat = floor_t + pin_drop + 0.4
top = seat + usb_h
assert top - seat > board_h - pin_drop + 0.5, "lid would touch the components"
assert rail_w / 2 < 22.86 / 2 - 1.3, "rail hits the header plastic"


def block(l, w, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").box(l, w, z1 - z0, centered=(True, True, False)).translate((x, y, z0))


def make_cradle():
    c = block(out_l, out_w, 0, top).edges("|Z").fillet(corner_r)
    c = c.cut(block(cav_l, cav_w, seat, top + 1))
    slot_w = (cav_w - rail_w) / 2
    for s in (1, -1):                                   # header slots, open below for wires
        c = c.cut(block(cav_l - 2 * end_ledge, slot_w, -1, seat + 1, 0, s * (rail_w + slot_w) / 2))
    c = c.cut(block(cav_l - 2 * end_ledge, rail_w - 2 * wall, floor_t, seat + 1))   # hollow rail
    return c.cut(block(3 * wall, usb_w, seat - 0.5, top + 1, -out_l / 2, 0))


def make_lid():
    lid = block(out_l, out_w, top, top + lid_t).edges("|Z").fillet(corner_r)
    l, w = cav_l - 2 * lip_clear, cav_w - 2 * lip_clear
    lip = block(l, w, top - lip_h, top + 0.2).cut(block(l - 2 * lip_t, w - 2 * lip_t, top - lip_h - 1, top + 1))
    lip = lip.cut(block(4 * wall, usb_w, 0, top, -out_l / 2, 0))
    lid = lid.union(lip)
    for s in (1, -1):
        lid = lid.union(block(post, post, seat + pcb_t + post_gap, top + 0.2,
                              l / 2 - post / 2, s * (w - post) / 2))
    vents = (cq.Workplane("XY").workplane(offset=top - 1).pushPoints([(x, 0) for x in range(-12, 19, 5)])
             .slot2D(14, 2, 90).extrude(lid_t + 2))
    return lid.cut(vents)


def overlap(a, b):
    c = a.intersect(b)
    return c.val().Volume() if c.vals() else 0.0


if __name__ == "__main__":
    out = ROOT / "build" / "esp32"
    out.mkdir(parents=True, exist_ok=True)
    cradle, lid = make_cradle(), make_lid()
    board = block(board_l, board_w, seat + 0.01, seat + pcb_t)
    for s in (1, -1):                                   # widest and narrowest header rows
        for pitch in (22.86, board_w - 2.54):
            board = board.union(block(48.3, 2.54, seat - pin_drop, seat + 0.1, 0, s * pitch / 2))
    parts_top = block(board_l - 6, board_w - 6, seat + pcb_t, seat + board_h - pin_drop)
    plug = block(20, 12.35, seat + pcb_t + 1.6 - 3.25, seat + pcb_t + 1.6 + 3.25, -out_l / 2 - 9.5, 0)
    pairs = {"board/cradle": (board, cradle), "board/lid": (board, lid), "components/lid": (parts_top, lid),
             "plug/cradle": (plug, cradle), "plug/lid": (plug, lid), "lid/cradle": (lid, cradle)}
    bad = {k: round(v, 2) for k, p in pairs.items() if (v := overlap(*p)) > 1e-3}
    assert not bad, f"parts collide (mm3): {bad}"
    plate = {"cradle": cradle, "lid": lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, out_w + 6, top + lid_t))}
    for n, p in plate.items():
        assert p.solids().size() == 1 and p.val().isValid(), n
        cq.exporters.export(p, str(out / f"{n}.stl"), tolerance=0.01, angularTolerance=0.1)
    both = cq.Workplane(obj=cq.Compound.makeCompound([p.val() for p in plate.values()]))
    cq.exporters.export(both, str(out / "esp32_plate.stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"fit checks passed; cradle {out_l:.1f} x {out_w:.1f} x {top:.1f}, closed height {top + lid_t:.1f}")
