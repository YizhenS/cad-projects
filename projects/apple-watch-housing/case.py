"""Pocket music-player case for an Apple Watch Series 7, 45 mm.

Parts (print each separately):
  tray        front frame: screen window, crown cutout, finger ring, lanyard
  back_plate  snaps in behind the watch; open over the sensor dome so the
              charger puck still attaches
  presser     side-button push button (accent colour), fitted from inside
  trim_ring   finger-ring liner (accent colour), pushed in from the back

The watch sits rotated 180 degrees: crown on the left, side button above it.
Set watchOS to Settings > General > Orientation > Digital Crown: Left.

Assembled frame: X = width, Y = length (screen end at +Y, top of case at
Y = 0), Z = thickness with Z = 0 at the outside of the back.
Print: tray front face down; back plate, presser and trim ring as exported.
"""
import os
from pathlib import Path
import sys
import cadquery as cq

sys.path.insert(0, os.path.expanduser("~/.claude/skills/parametric-3d-printing"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "../.."))
from mating import check_mating  # noqa: E402
from lib.plate_3mf import write_plate  # noqa: E402

# ============================================================
# PARAMETERS
# ============================================================
# Apple Watch Series 7 45 mm (source: Apple dimensional drawing
# "Apple Watch Series 7, 45 mm", developer.apple.com/accessories;
# thickness confirmed with calipers: 10.5-10.7 at the band, 13.1 to dome)
watch_w = 38.22        # mm - enclosure width
watch_h = 45.08        # mm - enclosure height
watch_corner_r = 10.0  # mm - plan-view corner radius (estimate; pocket is
                       #      squarer than the watch, so corners never bind)
watch_edge_t = 10.9    # mm - thickness where the front lip lands (~2 mm in;
                       #      band 10.65, glass top 11.54)
dome_d = 26.6          # mm - rear sensor dome diameter
dome_h = 1.6           # mm - dome height past the case back
display_w = 34.59      # mm - glass display area width
display_h = 41.45      # mm - glass display area height
crown_off = 8.63       # mm - crown centre from the watch's mid-height
crown_d = 9.5          # mm - crown diameter
button_from = 1.47     # mm - side button extent from mid-height, on the
button_to = 12.47      # mm   other side of the middle from the crown
side_zc = 5.3          # mm - crown/button centre above the case back
                       #      (estimate: middle of the 10.65 band)

# Case
clr = 0.3              # mm - clearance watch to pocket, per side
z_clr = 0.1            # mm - front-to-back play (lip to back plate)
wall = 2.6             # mm - side wall
front_t = 1.6          # mm - front face over the watch
window_r = 8.0         # mm - window corner radius
window_chamfer = 1.0   # mm - outer window chamfer, for edge swipes

# Back plate and snaps
back_t = 1.6           # mm - back plate
ledge = 1.2            # mm - back plate overlap into the walls
plate_clr = 0.15       # mm - back plate to recess, per side
snap_h = 0.6           # mm - snap lip height (the plate sits this deep)
snap_d = 0.35          # mm - snap lip overhang onto the plate
snap_len = 10.0        # mm - length of each snap lip
dome_hole_d = 30.0     # mm - back plate opening (dome + charger puck)
pry_w = 8.0            # mm - pry notch for opening the back

# Crown access
crown_slot = 13.0      # mm - crown cutout length (crown 9.5 + finger room)
scoop_r = 8.0          # mm - thumb scoop radius around the crown
scoop_depth = 2.5      # mm - how far the scoop cuts into the side

# Side button presser
pr_cap_len = 9.0       # mm - outside cap length (along Y)
pr_cap_h = 3.6         # mm - outside cap height (along Z)
pr_proud = 1.2         # mm - cap sticks out this far past the case side
pr_flange_t = 1.0      # mm - inside flange thickness (along X)
pr_flange_m = 1.2      # mm - flange margin around the cap
pr_nub = 0.4           # mm - nub on the flange that pushes the button
pr_clr = 0.2           # mm - presser to slot/recess, per side
pr_travel = 0.4        # mm - free play before the flange hits the wall

# Finger ring and lanyard
ring_id = 26.0         # mm - finger hole (inside of the trim ring)
ring_od = 31.0         # mm - trim ring outside = hole in the case
ring_fit = 0.1         # mm - press-fit interference on the diameter
ring_flange = 1.5      # mm - trim ring back flange, radial
ring_flange_t = 0.8    # mm - trim ring back flange thickness
ring_gap = 3.0         # mm - solid web between pocket and ring hole
lanyard_w = 8.0        # mm - lanyard slot length (along X)
lanyard_slot = 3.2     # mm - lanyard slot width (along Y)
ring_to_slot = 3.0     # mm - web between ring hole and lanyard slot
bottom_bar = 3.5       # mm - bar below the lanyard slot

# Fit test: screen end of the tray only, front face + a band of wall
fit_band = 2.5         # mm - wall kept below the front face
# Fit test 2: side wall section with the presser, ring press-fit slices
fit_ring_h = 4.0       # mm - ring hole slice and trim slice height
fit_ring_fits = (0.0, 0.1, 0.2)  # mm - trim interference options to try

# Edges
edge_fillet = 2.0      # mm - back outer edge (top when printing the tray)
bed_chamfer = 0.8      # mm - front outer edge (on the bed)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "../../build/apple-watch-housing")

# ============================================================
# DERIVED LAYOUT
# ============================================================
pocket_w = watch_w + 2 * clr
pocket_h = watch_h + 2 * clr
pocket_r = watch_corner_r + clr
case_w = pocket_w + 2 * wall
outer_r = pocket_r + wall

z_watch_back = snap_h + back_t
z_watch_front = z_watch_back + watch_edge_t
z_lip = z_watch_front + z_clr          # underside of the front face
case_t = z_lip + front_t

# Y positions, top of the case at y = 0, going down
pocket_cy = -(wall + pocket_h / 2)
ring_cy = -(wall + pocket_h + ring_gap + ring_od / 2)
slot_cy = ring_cy - ring_od / 2 - ring_to_slot - lanyard_slot / 2
case_len = -(slot_cy - lanyard_slot / 2 - bottom_bar)
case_cy = -case_len / 2

# Watch is rotated 180 degrees: crown below mid-height, button above
crown_y = pocket_cy - crown_off
button_y0, button_y1 = pocket_cy + button_from, pocket_cy + button_to
button_yc = (button_y0 + button_y1) / 2
side_z = z_watch_back + side_zc
x_pocket = -pocket_w / 2               # left pocket wall (crown side)
x_outer = -case_w / 2
x_watch = -watch_w / 2

plate_w, plate_len = pocket_w + 2 * ledge, pocket_h + 2 * ledge
plate_r = pocket_r + ledge

# Presser: flange sits in a recess in the pocket wall, cap pokes out
pr_flange_len = pr_cap_len + 2 * pr_flange_m
pr_flange_h = pr_cap_h + 2 * pr_flange_m
pr_recess = pr_flange_t + pr_travel    # recess depth into the wall
x_recess = x_pocket - pr_recess        # outer face of the recess
assert wall - pr_recess >= 1.2, "wall behind the presser recess too thin"


def rrect(w, h, r, t, cy=0.0, z0=0.0, cx=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .rect(w, h).extrude(t).edges("|Z").fillet(r))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False) \
        .translate((x0, y0, z0))


def through(wp, z0=-1.0, z1=None):
    return wp.extrude((z1 if z1 is not None else case_t + 1) - z0) \
        .translate((0, 0, z0))


# ============================================================
# TRAY
# ============================================================
body = rrect(case_w, case_len, outer_r, case_t, case_cy)
body = body.faces("<Z").edges().fillet(edge_fillet)
body = body.faces(">Z").edges().chamfer(bed_chamfer)

pocket = rrect(pocket_w, pocket_h, pocket_r, z_lip + 0.01, pocket_cy, -0.01)
recess = rrect(plate_w, plate_len, plate_r, z_watch_back + 0.01, pocket_cy,
               -0.01)
tray = body.cut(pocket).cut(recess)

# Screen window with an outside chamfer
window = rrect(display_w, display_h, window_r, front_t + 1, pocket_cy,
               z_lip - 0.5)
tray = tray.cut(window)
tray = tray.faces(">Z").edges(cq.selectors.BoxSelector(
    (-display_w / 2 - 0.1, pocket_cy - display_h / 2 - 0.1, case_t - 0.1),
    (display_w / 2 + 0.1, pocket_cy + display_h / 2 + 0.1, case_t + 0.1))
).chamfer(window_chamfer)

# Crown: open the side wall over the pocket depth, plus a thumb scoop
tray = tray.cut(box(x_outer - 1, x_pocket + 1.0,   # into the corner fillet
                    crown_y - crown_slot / 2, crown_y + crown_slot / 2,
                    -1, z_lip))
scoop_cx = x_outer - scoop_r + scoop_depth
scoop = through(cq.Workplane("XY").center(scoop_cx, crown_y).circle(scoop_r))
tray = tray.cut(scoop)

# Presser: recess in the pocket wall for the flange, slot through for the cap
tray = tray.cut(box(x_recess, x_pocket + 0.01,
                    button_yc - pr_flange_len / 2 - pr_clr,
                    button_yc + pr_flange_len / 2 + pr_clr,
                    side_z - pr_flange_h / 2 - pr_clr,
                    side_z + pr_flange_h / 2 + pr_clr))
tray = tray.cut(box(x_outer - 1, x_recess + 0.01,
                    button_yc - pr_cap_len / 2 - pr_clr,
                    button_yc + pr_cap_len / 2 + pr_clr,
                    side_z - pr_cap_h / 2 - pr_clr,
                    side_z + pr_cap_h / 2 + pr_clr))

# Finger ring hole (with a counterbore at the back for the trim flange)
ring_hole = through(cq.Workplane("XY").center(0, ring_cy).circle(ring_od / 2))
ring_cbore = (cq.Workplane("XY").center(0, ring_cy)
              .circle(ring_od / 2 + ring_flange + pr_clr)
              .extrude(ring_flange_t + 1).translate((0, 0, -1)))
slot = through(cq.Workplane("XY").center(0, slot_cy)
               .slot2D(lanyard_w, lanyard_slot))
tray = tray.cut(ring_hole).cut(ring_cbore).cut(slot)

# Pry notch at the bottom edge of the back plate
tray = tray.cut(box(-pry_w / 2, pry_w / 2,
                    pocket_cy - plate_len / 2 - 1.0, pocket_cy - plate_len / 2 + 0.01,
                    -1, snap_h + back_t * 0.6))

# Snap lips: overhang onto the back plate at z 0..snap_h, lead-in chamfer
# on the outside so the plate pushes past them
def snap_lip(x_edge, y_c, inward):
    """Lip on the recess wall at x_edge, sticking inward (sign)."""
    s = inward
    pts = [(x_edge, 0), (x_edge + s * snap_d * 0.3, 0),
           (x_edge + s * snap_d, snap_h * 0.6), (x_edge + s * snap_d, snap_h),
           (x_edge, snap_h)]
    return (cq.Workplane("XZ").polyline(pts).close()
            .extrude(snap_len / 2, both=True).translate((0, y_c, 0)))


lips = None
for y in (pocket_cy + 12, pocket_cy - 12):
    for sx in (1, -1):
        if sx == -1 and abs(y - crown_y) < crown_slot / 2 + snap_len / 2:
            continue   # crown cutout is here
        lip = snap_lip(sx * plate_w / 2, y, -sx)
        lips = lip if lips is None else lips.union(lip)
# one lip on the top edge
top_lip = (snap_lip(plate_len / 2, 0, -1).rotate((0, 0, 0), (0, 0, 1), 90)
           .translate((0, pocket_cy, 0)))
lips = lips.union(top_lip)
tray = tray.union(lips)

# ============================================================
# BACK PLATE
# ============================================================
plate = rrect(plate_w - 2 * plate_clr, plate_len - 2 * plate_clr,
              plate_r - plate_clr, back_t, pocket_cy, snap_h)
plate = plate.cut(through(cq.Workplane("XY").center(0, pocket_cy)
                          .circle(dome_hole_d / 2)))

# ============================================================
# PRESSER (side button)
# ============================================================
pr_x_flange_out = x_recess                      # rests against the wall
pr_x_flange_in = x_recess + pr_flange_t
flange = box(pr_x_flange_out, pr_x_flange_in,
             button_yc - pr_flange_len / 2, button_yc + pr_flange_len / 2,
             side_z - pr_flange_h / 2, side_z + pr_flange_h / 2)
cap = box(x_outer - pr_proud, pr_x_flange_out + 0.01,
          button_yc - pr_cap_len / 2, button_yc + pr_cap_len / 2,
          side_z - pr_cap_h / 2, side_z + pr_cap_h / 2)
cap = cap.faces("<X").edges().fillet(1.0)
nub = box(pr_x_flange_in - 0.01, pr_x_flange_in + pr_nub,
          button_yc - 3, button_yc + 3, side_z - 1, side_z + 1)
presser = flange.union(cap).union(nub)

# ============================================================
# TRIM RING
# ============================================================
trim = (cq.Workplane("XY").center(0, ring_cy)
        .circle((ring_od + ring_fit) / 2).circle(ring_id / 2)
        .extrude(case_t))
trim = trim.union(cq.Workplane("XY").center(0, ring_cy)
                  .circle(ring_od / 2 + ring_flange).circle(ring_id / 2)
                  .extrude(ring_flange_t))
trim = trim.faces(">Z").edges().chamfer(0.4)

# ============================================================
# STAND-IN WATCH (checks only, never printed)
# ============================================================
watch = rrect(watch_w, watch_h, watch_corner_r, watch_edge_t, pocket_cy,
              z_watch_back)
watch = watch.union(cq.Workplane("XY").workplane(offset=z_watch_back - dome_h)
                    .center(0, pocket_cy).circle(dome_d / 2).extrude(dome_h))
crown = (cq.Workplane("YZ").workplane(offset=x_watch - 3.0)
         .center(crown_y, side_z).circle(crown_d / 2).extrude(3.0))
button = box(x_watch - 0.2, x_watch + 0.01, button_y0, button_y1,
             side_z - 1.5, side_z + 1.5)
watch = watch.union(crown).union(button)

# ============================================================
# CHECKS
# ============================================================
def vol(a, b):
    return a.intersect(b).val().Volume()


for name, part in (("tray", tray), ("back plate", plate),
                   ("presser", presser)):
    assert vol(part, watch) < 1e-3, f"watch hits the {name}"
assert vol(plate, tray) < 1e-3, "back plate hits the tray"
assert vol(presser, tray) < 1e-3, "presser hits the tray"
assert vol(presser, plate) < 1e-3, "presser hits the back plate"
gap = (x_watch - 0.2) - (pr_x_flange_in + pr_nub)
assert 0.0 < gap < 0.4, f"presser nub gap to the button is {gap:.2f}"
# plate locates in X and Y within its clearance
check_mating(tray, plate, clearance=plate_clr, axes=("x", "y"))
# snap lips overlap the plate (it can't drop out the back)
assert vol(plate.translate((0, 0, -snap_h)), tray) > 1.0, "no snap capture"
# trim ring: press fit in the hole (interference is intended)
trim_overlap = vol(trim, tray)
assert trim_overlap > 0, "trim ring is loose"

# ============================================================
# EXPORT
# ============================================================
os.makedirs(OUT, exist_ok=True)
kw = dict(tolerance=0.01, angularTolerance=0.1)
flip = ((0, 0, 0), (0, 1, 0), 180)
cq.exporters.export(tray.rotate(*flip), f"{OUT}/tray.stl", **kw)
cq.exporters.export(plate.translate((0, 0, -snap_h)), f"{OUT}/back_plate.stl",
                    **kw)
# presser printed lying on its side (cap length along the bed)
cq.exporters.export(presser.rotate((0, 0, 0), (0, 1, 0), 90),
                    f"{OUT}/presser.stl", **kw)
cq.exporters.export(trim, f"{OUT}/trim_ring.stl", **kw)
assembly = tray.union(plate).union(presser).union(trim)
cq.exporters.export(assembly, f"{OUT}/assembled_preview.stl", **kw)
cq.exporters.export(assembly.union(watch), f"{OUT}/with_watch_preview.stl",
                    **kw)
# Fit test frame (printed front face down, like the tray)
fit_y0 = pocket_cy - pocket_h / 2 - wall - 0.01
fit = tray.intersect(box(-case_w, case_w, fit_y0, 1, z_lip - fit_band,
                         case_t + 1))
cq.exporters.export(fit.rotate(*flip), f"{OUT}/fit_test_frame.stl", **kw)

# ------------------------------------------------------------
# Fit test 2, on one plate with fit test 1
# ------------------------------------------------------------
# a) left side wall from below the crown to above the button, full depth,
#    with a strip of the front lip so it hooks over the watch's screen edge
side_y0 = crown_y - crown_slot / 2 - 4
side_y1 = button_yc + pr_flange_len / 2 + 4
side = tray.intersect(box(x_outer - 2, -12, side_y0, side_y1, -1, case_t + 1))

# b) slice of the ring hole (front side) and trim slices at 3 interferences;
#    each trim slice has a tab inside the finger hole with a raised label:
#    the interference in tenths of a mm (0 = 0.0, 1 = 0.1, 2 = 0.2)
rb = ring_od / 2 + 2.5
ring_slice = tray.intersect(box(-rb, rb, ring_cy - rb, ring_cy + rb,
                                case_t - fit_ring_h, case_t + 1))
tab_w, tab_d = 7.0, 6.5        # mm - label tab width, reach into the hole
label_h, label_raise = 4.5, 0.6  # mm - digit height, emboss height
trims = []
for i, f in enumerate(fit_ring_fits):
    t = (cq.Workplane("XY").circle((ring_od + f) / 2).circle(ring_id / 2)
         .extrude(fit_ring_h).faces("<Z").edges().chamfer(0.4))
    tab_y0 = ring_id / 2 - tab_d
    tab = box(-tab_w / 2, tab_w / 2, tab_y0, ring_id / 2 + 1.0, 0, fit_ring_h)
    tab = tab.edges("|Z and <Y").fillet(1.5)
    t = t.union(tab.intersect(cq.Workplane("XY").circle(ring_id / 2 + 1.0)
                              .extrude(fit_ring_h)))
    digit = (cq.Workplane("XY").workplane(offset=fit_ring_h)
             .center(0, tab_y0 + tab_d / 2 - 0.5)
             .text(f"{round(f * 10)}", label_h, label_raise, kind="bold",
                   halign="center", valign="center"))
    t = t.union(digit)
    trims.append((f"trim fit {f:.1f}", t))

import tempfile, trimesh  # noqa: E401,E402


def mesh(wp):
    with tempfile.NamedTemporaryFile(suffix=".stl") as f:
        cq.exporters.export(wp, f.name, **kw)
        m = trimesh.load(f.name)
    m.apply_translation(-m.bounds[0])          # min corner to the origin
    return m


plate_parts = [("fit 1 frame", fit.rotate(*flip)),
               ("fit 2 side wall", side.rotate(*flip)),
               ("fit 2 presser", presser.rotate((0, 0, 0), (0, 1, 0), 90)),
               ("fit 2 ring slice", ring_slice.rotate(*flip))] + trims
placed, x, y, row_h = {}, 0.0, 0.0, 0.0
for name, wp in plate_parts:                 # simple shelf packing
    m = mesh(wp)
    w, d = m.extents[:2]
    if x + w > 200:
        x, y, row_h = 0.0, y + row_h + 6, 0.0
    m.apply_translation((x, y, 0))
    placed[name] = m
    x, row_h = x + w + 6, max(row_h, d)
write_plate(Path(OUT) / "fit_test_plate.3mf", placed)

print(f"case {case_w:.1f} x {case_len:.1f} x {case_t:.2f} mm; "
      f"crown y {crown_y:.1f}; button {button_y0:.1f}..{button_y1:.1f}; "
      f"presser gap {gap:.2f}; trim press overlap {trim_overlap:.1f} mm3")
