"""Travel towel hanger, two-hook version. Frame (prints folded, hinges in place) + 2 snap-in swivel hooks.

Open frame: arms along +-X, Z up. All parts print flat, no supports, 0.2 mm layers. Units mm.
"""
from math import sin, cos, radians
from pathlib import Path
import cadquery as cq
HERE = Path(__file__).resolve().parents[2]/"build/travel-towel-hanger"   # generated files
HERE.mkdir(parents=True, exist_ok=True)
# ============================ PARAMETERS ============================
T = 12.0            # frame thickness
arm_len = 200.0     # hinge axis to arm tip
arm_w = 30.0        # outer width over both rails = gap between towel halves
rail = 6.0          # rail width
hx = 22.5           # hinge axis from centre
plate_y = 20.0      # centre plate half depth
cham = 1.2
# hinge
z_lug, z_arm = 5.0, 5.2      # one empty 0.2 layer between lug and arm
pin_r, pin_slope = 5.5, 0.5  # cone keeps the arm captive
pin_gap, side_gap, lug_gap = 0.32, 0.45, 0.6   # pin_gap was 0.25: tight on the first test print
stop_gap = 0.3
# swivel hook
hook_t = 7.0        # hook thickness
neck_r = 4.75       # round neck, flattened to hook_t, split into two springy prongs
neck_gap = 0.25
barb = 1.3          # each prong catches this far outside the neck
foot_h = 7.0        # foot below the plate; pinch here to release
split_w = 3.2       # slit between the prongs (must exceed 2x barb - clearance)
neck_free = 8.0     # extra neck above the plate so the prongs bend easily
hook_ri, hook_band = 18.0, 8.0   # fits rods up to ~35
hook_straight = 14.0
tip_angle = 165.0
# click-lock: bump on the lug, notches under the arm (open and folded). Towel weight seats it.
lock_h, lock_w, lock_gap = 0.4, 3.0, 0.5
# raised arm ends keep the towel from sliding off
end_h, end_w = 4.0, 5.0
# hook storage: two pegs snap into clips in the folded arms and latch them shut
peg_angle, clip_s, clip_s2 = 25.0, 75.0, 111.0   # second hook is stored pointing the other way
cord_r, cord_s, cord_y = 1.75, 181.0, -9.0   # backup cord holes; offset so the pull holds the arms open
hole_s = 187.0      # hook hole near each arm tip, from the hinge
peg_r, bead_r, peg_len = 2.45, 2.8, 6.0
clip_r, clip_wall, clip_slit = 2.65, 1.8, 1.6
# door bracket
door_t = 46.0       # opening, for doors up to 45
strap = 2.6         # over the door top
stand = 65.0        # door face to hook seat
br_w = 16.0         # bracket width

R = arm_w/2
def cyl(r, z0, z1, x=0, y=0): return cq.Workplane("XY").center(x, y).circle(r).extrude(z1-z0).translate((0, 0, z0))
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def rev(pts, x=0): return (cq.Workplane("XZ").polyline([(0, pts[0][1])]+pts+[(0, pts[-1][1])]).close()
                           .revolve(360, (0, 0, 0), (0, 1, 0)).translate((x, 0, 0)))
def pr(z): return pin_r + pin_slope*(z - z_lug)

def lock_bar(h, gap):   # radial ramped bar along +X, from just below z=0 up to h
    w = lock_w/2 + gap
    return (cq.Workplane("YZ").polyline([(-w, -.2), (w, -.2), (w, 0), (w - h, h), (h - w, h), (-w, 0)]).close()
            .extrude(4.5 + 2*gap).translate((10 - gap, 0, 0)))

def make_center():
    ex, inner = hx + R, hx - R - stop_gap
    low = box(-ex, ex, -plate_y, -R - stop_gap, 0, z_lug).union(box(-inner, inner, -plate_y, plate_y, 0, z_lug))
    low = low.union(box(-hx, hx, -R - stop_gap, 3.5, 0, z_lug))   # web; above y=3.5 the arms sweep past
    up = box(-ex, ex, -plate_y, -R - stop_gap, 0, T).union(box(-inner, inner, -plate_y, plate_y, 0, T))
    for s in (-1, 1):
        low = low.union(cyl(R, 0, z_lug, s*hx))
        up = up.cut(cyl(R + side_gap, -1, T + 1, s*hx))
    c = low.union(up).clean()
    c = c.edges("|Z and (<X or >X) and <Y").chamfer(2)
    c = c.faces("<Z").edges().chamfer(0.6)
    # shallow grooves so the arm disc breaks free easily
    for s in (-1, 1):
        for r in (8.4, 10.9, 13.3):
            c = c.cut(cyl(r + .95, z_lug - .4, z_lug + .01, s*hx).cut(cyl(r - .95, 0, T, s*hx))
                      .intersect(box(s*hx - R, s*hx + R, -R, R, 0, T).cut(box(-inner, inner, -R, R, 0, T))))
        c = c.union(rev([(pr(z_lug), z_lug - 1), (pr(z_lug), z_lug), (pr(T), T)], s*hx))
    for s in (-1, 1):
        bump = lock_bar(lock_h, 0).mirror("YZ").translate((hx, 0, z_lug))   # inner side: sagging in the middle seats it
        c = c.union(bump if s > 0 else bump.mirror("YZ"))
    return c

def make_arm():   # right arm, open position
    end = hx + arm_len
    def outline(z0, z1):
        return (box(hx, end - R, -R, R, z0, z1).union(cyl(R, z0, z1, end - R)))
    a = outline(0, T).cut(cyl(R + lug_gap, -1, z_arm, hx)).cut(box(0, hx + 1, -R-1, R+1, -1, z_arm))
    a = a.union(cyl(R, z_arm, T, hx)).clean()
    a = a.faces(">Z").edges().chamfer(cham)
    a = a.faces("<Z").edges().chamfer(cham)
    # windows between the rails, with ribs at these distances from the hinge
    edges = [(R + 6, clip_s - 8.5), (clip_s - 4.5, clip_s2 - 8.5), (clip_s2 - 4.5, 143), (149, hole_s - 12)]
    for i, (s0, s1) in enumerate(edges):
        w = box(hx + s0, hx + s1, -R + rail, R - rail, -1, T + 1).edges("|Z").fillet(2.5)
        a = a.cut(w)
    # spring clip for the hook peg (folded: inner side faces the other arm)
    lat = hx - (hook_ri + hook_band/2)*cos(radians(peg_angle))
    for cs in (clip_s, clip_s2):
        cx, ro = hx + cs, clip_r + clip_wall
        clip = cyl(ro, 0, T, cx, lat).union(box(cx - 5.5, cx, lat - 2.5, lat + 2.5, 0, T))
        bore = (cq.Workplane("XZ").polyline([(0, -.01), (3.1, -.01), (3.1, 8.3), (clip_r, 8.3 + 3.1 - clip_r), (clip_r, T - .5),
                (clip_r + .5, T + .01), (0, T + .01)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((cx, lat, 0)))
        a = a.union(clip.cut(bore).cut(box(cx, cx + 9, lat - clip_slit/2, lat + clip_slit/2, -1, T + 1)))
    a = a.cut(cyl(cord_r, -1, T + 1, hx + cord_s, cord_y))
    b = neck_r + neck_gap
    a = a.cut(cyl(b, -1, T + 1, hx + hole_s)).cut(rev([(b, T - .8), (b + .8, T + .01)], hx + hole_s))
    for ang in (180, 90):   # notch over the bump when open / when folded
        n = lock_bar(lock_h, lock_gap/2).rotate((0, 0, 0), (0, 0, 1), ang)
        a = a.cut(n.translate((hx, 0, z_arm)))
    h = lambda z: pr(z) + pin_gap
    return a.cut(rev([(h(z_arm), z_arm - .1), (h(z_arm), z_arm), (h(T), T), (h(T) + .5, T + .01)], hx))

def make_hook():  # flat: X across, Y up the neck (hook lies on z=0..hook_t)
    ro = hook_ri + hook_band
    rm = hook_ri + hook_band/2
    top_neck = foot_h + T + 0.5 + neck_free
    yl = top_neck + 8 + ro
    yu = yl + hook_straight
    P = lambda cy, r, a: (r*cos(radians(a)), cy + r*sin(radians(a)))
    tc = P(yu, rm, tip_angle)
    h = (cq.Workplane("XY").moveTo(*P(yl, ro, 270)).threePointArc(P(yl, ro, 315), (ro, yl)).lineTo(ro, yu)
         .threePointArc(P(yu, ro, 80), P(yu, ro, tip_angle))
         .threePointArc((tc[0] + hook_band/2*cos(radians(tip_angle+90)), tc[1] + hook_band/2*sin(radians(tip_angle+90))), P(yu, hook_ri, tip_angle))
         .threePointArc(P(yu, hook_ri, 80), (hook_ri, yu)).lineTo(hook_ri, yl)
         .threePointArc(P(yl, hook_ri, 315), P(yl, hook_ri, 270)).close().extrude(hook_t))
    # shank: blends from the neck into the bottom of the ring
    h = h.union(cq.Workplane("XY").polyline([(-neck_r, top_neck), (neck_r, top_neck), (9, top_neck + 9), (9, yl - hook_ri - 3),
              (0, yl - hook_ri), (-6, yl - hook_ri - 2), (-7, top_neck + 9)]).close().extrude(hook_t))
    h = h.clean().faces("<Z or >Z").edges().chamfer(0.8)
    col = foot_h + T + 0.5       # collar that rests on top of the plate
    neck = (cq.Workplane("XY").polyline([(0, 0), (3.7, 0), (neck_r + barb, foot_h - 1), (neck_r + barb, foot_h), (neck_r, foot_h),
              (neck_r, col), (7, col), (7, col + 2), (neck_r, col + 4.2), (neck_r, top_neck + 1), (0, top_neck + 1)]).close()
            .revolve(360, (0, 0, 0), (0, 1, 0))
            .intersect(box(-20, 20, -1, 60, -hook_t/2, hook_t/2)).translate((0, 0, hook_t/2)))
    h = h.union(neck)
    slit = box(-split_w/2, split_w/2, -1, top_neck, -1, hook_t + 1).union(cyl(split_w/2, -1, hook_t + 1, 0, top_neck))
    h = h.cut(slit)
    for x in (-1, 1):
        px, py = x*rm*cos(radians(peg_angle)), yu + rm*sin(radians(peg_angle))
        h = h.union(cq.Workplane("XZ").polyline([(0, -1), (peg_r, -1), (peg_r, 3.3), (bead_r, 3.65), (bead_r, 4.3), (1.9, peg_len), (0, peg_len)])
             .close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((px, py, hook_t)))
    return h, yu + hook_ri    # y of the point that rests on the rod

def make_bracket():  # drawn in XY: X out from the door face, Y up (door top at 0); prints flat
    W = lambda: cq.Workplane("XY")
    b = W().polyline([(-door_t - 4, strap), (-door_t - 4, -28), (-door_t - 1.5, -30), (-door_t, -28), (-door_t, 0),
         (0, 0), (0, -75), (5, -75), (stand - 14, -14), (stand + 9, -14), (stand + 9, 2), (stand + 5, 2),
         (stand + 4, -4), (stand - 4, -4), (stand - 9, 2), (5, strap)]).close().extrude(br_w)
    hole = W().polyline([(6, -8), (6, -60), (stand - 24, -14), (stand - 24, -8)]).close().extrude(br_w)
    return b.cut(hole).edges("|Z").edges(cq.selectors.BoxSelector((1, -70, -1), (stand - 20, -5, br_w+1))).fillet(2)

center, arm = make_center(), make_arm()
hook, rest_y = make_hook()
bracket = make_bracket()
def swing(a):  # degrees from open towards folded (+Y)
    r = arm.rotate((hx, 0, 0), (hx, 0, 1), a)
    return r, r.mirror("YZ")
def place_hook(ang, dz=0):
    return (hook.translate((0, 0, -hook_t/2)).rotate((0, 0, 0), (1, 0, 0), 90)
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((0, 0, -foot_h - 0.02 + dz)))

def stowed():   # upside down on the folded arms, pegs in the clips
    py = rest_y - hook_ri + (hook_ri + hook_band/2)*sin(radians(peg_angle))
    return hook.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, clip_s - py, T + hook_t + 0.05))

def stowed2():
    py = rest_y - hook_ri + (hook_ri + hook_band/2)*sin(radians(peg_angle))
    return hook.rotate((0, 0, 0), (0, 1, 0), 180).rotate((0, 0, 0), (0, 0, 1), 180).translate((0, clip_s2 + py, T + hook_t + 0.05))

def vol(a, b):
    c = a.intersect(b); return c.val().Volume() if c.vals() else 0
if __name__ == "__main__":
    import trimesh
    from plate_3mf import write_plate
    for n, p in dict(center=center, arm=arm, hook=hook).items():
        assert p.val().isValid() and len(p.solids().vals()) == 1, n
    up = lambda a, dz: swing(a)[0].translate((0, 0, dz))
    for a in (0, 90): assert vol(center, swing(a)[0]) < .01 and vol(center, up(a, -.15)) < .01, a
    for a in (2, 5, 10, 20, 30, 45, 60, 70, 80, 85, 88):
        r, l = (p.translate((0, 0, .3)) for p in swing(a)); assert vol(center, r) < .01 and vol(r, l) < .01, a
    print("swing clear; click engages:", [round(vol(center, up(a, -.15)), 2) for a in (4, 8, 82, 86)])
    st = [vol(center, up(-3, .3)), vol(center, up(93, .3))]; print("stops", st); assert min(st) > 1
    for z in (.4, .6, .7, .8): print("axial play", z, round(vol(center, up(0, z)), 2))
    for a in range(0, 181, 15):
        v = vol(arm, place_hook(a).translate((hx + hole_s, 0, 0))); assert v < .01, (a, v)
    for dz in (.6, -.8): assert vol(arm, place_hook(90, dz).translate((hx + hole_s, 0, 0))) > 1
    h1, h2 = stowed(), stowed2()
    assert max(vol(h, p) for h in (h1, h2) for p in (*swing(90), center)) < .01 and vol(h1, h2) < .01
    assert all(vol(h.translate((0, 0, 2.5)), p) > .3 for h in (h1, h2) for p in swing(90)), "clips do not hold"
    print("hooks captive, stored hooks clear and clipped")
    def mesh(w, n):
        cq.exporters.export(w, str(HERE/n), tolerance=.01, angularTolerance=.1)
        m = trimesh.load(HERE/n); assert m.is_watertight; return m
    f = swing(90)
    fr = mesh(cq.Workplane(obj=cq.Compound.makeCompound([center.val(), f[0].val(), f[1].val()])), "towel_hanger_frame.stl")
    hk = mesh(hook, "towel_hanger_hook_x2.stl")
    def beside(a, b, dy=0, gap=8):
        b = b.copy(); b.apply_translation([a.bounds[1][0] + gap - b.bounds[0][0], a.bounds[0][1] + dy - b.bounds[0][1], -b.bounds[0][2]]); return b
    write_plate(HERE/"TOWEL_HANGER_print.3mf", {"frame": fr, "hook_1": beside(fr, hk), "hook_2": beside(fr, hk, hk.extents[1] + 8)})
    mc, ma = center.intersect(box(0, 60, -30, 60, -1, 30)), f[0].intersect(box(0, 60, -30, 38, -1, 30))
    mi = mesh(cq.Workplane(obj=cq.Compound.makeCompound([mc.val(), ma.val()])), "_mini_click.stl")
    write_plate(HERE/"MINI_click_test.3mf", {"hinge": mi})
    print("frame", fr.extents.round(1), "shells", fr.body_count, "cm3 total", round((fr.volume + 2*hk.volume)/1000, 1), "| mini", mi.extents.round(1), mi.body_count, round(mi.volume/1000, 1))
    trimesh.util.concatenate([fr, beside(fr, hk), beside(fr, hk, hk.extents[1] + 8)]).export(HERE/"_final_plate.stl")
