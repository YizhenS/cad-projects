"""Key/AirPods tray that clips under fit_gauge_onepiece.stl exactly as printed on 2026-12-28.

Goes on straight up from below, before the gauge goes in the car, held toward the driver's side with the
two springy posts bent ~3 mm inward; then slide it to the middle strip (inner lips hook) and let the posts go. A slot clears the gauge's front brace.
Front/back: both hooks and both posts, plus two tall fins, sit tight against the gauge's front crossbar.
PRINTS RIGHT SIDE UP, floor on the bed, no supports.
"""
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import Polygon, box
import fit_gauge_onepiece as G
import layout_v3 as L

# ===== PARAMETERS (mm) =====
under_z, floor_t = 124.0, 1.2     # tray underside; charger estimated at 109 (scan) to 120 (user)
wall, clear = 1.28, 0.3
floor_x = 56.0                    # floor stops here, open toward the dash
rim_gap = 0.2                     # tray rim to the underside of the plate
lip, lip_h, post_t = 1.3, 2.4, 2.4
bar_gap = 0.25                    # front/back play per side against the front crossbar
bar_a, bar_b = G.rib_x[1] - G.bar_w / 2 - bar_gap, G.rib_x[1] + G.bar_w / 2 + bar_gap
posts_x = ((bar_a - 14, bar_a), (bar_b, bar_b + 12))     # outer spring posts, one per window
hooks_x = ((-5.0, bar_a), (bar_b, 60.0))                 # inner hooks, either side of the crossbar
fin_t, fin_l = 2.0, 16.0          # stop fins along the crossbar, floor to plate top
slot_w = 2.6                      # for the brace at x = 33

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/etron-phone-cupholder"
MF, top = mf.Manifold, G.top_z
plate_z = top - G.plate_t
lip_z = top + clear


def ext(p, a, b):
    c = np.array(p.exterior.coords)[:-1]
    return mf.CrossSection([c if p.exterior.is_ccw else c[::-1]]).extrude(b - a).translate((0, 0, a))


outer = Polygon(G.scan).buffer(-G.inset, join_style=2).intersection(box(G.rear_x, -200, 200, 200))
frame_in = Polygon(G.scan).buffer(-G.inset - G.frame_w, join_style=2)     # inner edge of the frame
y0 = G.spine_y + G.spine_w / 2 + clear                                    # against the strip
foot = outer.intersection(box(L.split_x + 1 - wall, y0, 200, 200))
pocket = foot.buffer(-wall, join_style=2)
tray = ext(foot, under_z, plate_z - rim_gap) - ext(pocket, under_z + floor_t, top)
tray -= ext(pocket.intersection(box(floor_x, 0, 200, 200)), under_z - 1, top)


def hook(stem, full, tip):        # stem through the window, lip over the plate, sloped lead-in
    return ext(stem, under_z, lip_z + .01) + MF.batch_hull([ext(full, lip_z, lip_z + .6), ext(tip, lip_z + lip_h - .1, lip_z + lip_h)])


for a, b in hooks_x:
    stem = box(a, y0, b, y0 + wall)
    tray += hook(stem, box(a, y0 - clear - lip, b, y0 + wall), stem)
for a, b in posts_x:
    clip = lambda o0, o1: frame_in.buffer(o0, join_style=2).difference(frame_in.buffer(o1, join_style=2)).intersection(box(a, 70, b, 200))
    stem = clip(-clear, -clear - post_t)
    tray += hook(stem, clip(lip, -clear - post_t), clip(-clear - post_t + .8, -clear - post_t))
for x, d in ((bar_a, -1), (bar_b, 1)):    # stop fins, tops sloped so they find the gap
    a, b = sorted((x, x + d * fin_t)); c, e = sorted((x + d * .8, x + d * fin_t))
    tray += MF.batch_hull([ext(box(a, y0 + .1, b, y0 + fin_l), under_z + .1, top), ext(box(c, y0 + .1, e, y0 + fin_l - 2), lip_z + lip_h - .1, lip_z + lip_h)])
tray -= MF.cube((slot_w, 48, 80)).translate((G.rib_x[1] - slot_w / 2, 40, under_z + floor_t + 2))

if __name__ == "__main__":
    gt = trimesh.load(BUILD / "fit_gauge_onepiece.stl")       # the file actually being printed
    gauge = G.to_mf(gt).translate((0, 0, -top)).rotate((180, 0, 0))
    assert abs((gauge ^ G.part).volume() / G.part.volume() - 1) < 1e-3
    print("overlap when clipped on, mm3:", round((gauge ^ tray).volume(), 3))
    for n, d in {"+x": (.8, 0, 0), "-x": (-.8, 0, 0), "+y": (0, .6, 0), "-y": (0, -.6, 0), "down": (0, 0, -.6), "up": (0, 0, .5)}.items():
        print("  moved", n, "blocked by", round((gauge ^ tray.translate(d)).volume(), 2), "mm3")
    noclips = tray.trim_by_plane((0, 0, -1), -(plate_z - rim_gap))
    print("  body alone, coming up from below, worst overlap:", max(round((gauge ^ noclips.translate((0, 0, -h))).volume(), 3) for h in range(0, 60, 2)))
    past = ext(outer.buffer(.01), 100, 180)
    print("  sticks out past the gauge edge:", round((tray - past).volume(), 3))
    m = tray.translate((0, 0, -under_z)).simplify(.002)
    g = m.to_mesh(); tm = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert tm.is_watertight and len(m.decompose()) == 1, [round(q.volume(), 2) for q in m.decompose()]
    prev = m.slice(.1)
    for z in np.arange(.3, tm.extents[2], .2):
        s = m.slice(z)
        for r in s.decompose():
            if (r ^ prev).area() < .01 and r.area() > .05: print("  UNSUPPORTED", round(z, 2), r.bounds())
        prev = s
    L_ = plate_z - under_z; print("post strain when clicking in: %.2f %%" % (100 * 3 * post_t * (2 * lip + 2 * clear) / (2 * L_**2)))
    print("size", tm.extents.round(1), "g solid", round(tm.volume * 1.24e-3), "| rim to underside", round(top - under_z, 1), "from plate top")
    tm.export(BUILD / "tray_clip.stl")
    both = [tm.copy()]; both[0].apply_translation((0, 0, under_z)); q = gauge.to_mesh(); both.append(trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts))
    trimesh.util.concatenate(both).export(BUILD / "_gauge_tray_clip.stl")
