"""Corner fit test: front cup hole + key/AirPods tray at real height over the 12V charger.

Plugs into the printed fit_lower. A notch in the passenger-side leg drops over the front
cross rib, so it can only sit in one place. Outline and tray come from layout_v3.py.
PRINT UPSIDE DOWN (exported that way): deck on the bed, no supports.
"""
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import box
import layout_v3 as L

# ===== PARAMETERS (mm) =====
top_z, rim_z = 171.4, 100.0
deck_t, wall, floor_t = 1.92, 0.86, 1.2
under_z = 124.0                   # underside of the tray; charger estimated at 109 (scan) to 120 (user)
rear_cut = -9.0                   # only the front part of the top is printed
floor_x = 35.0                    # tray floor stops here; open toward the dash to see the charger
floor_slope = 10.0                # 45 deg edges shorten the floor bridge
in_y, in_x, clear = 41.05, 98.2, 0.4      # inside faces of the lower tube
tab_t, leg_t, tab_len, leg_w = 1.8, 4.0, 8.0, 18.0
rib_x, rib_notch, rib_tab = 33.0, 1.9, 18.0

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/etron-phone-cupholder/fit_corner.stl"
MF, CS = mf.Manifold, mf.CrossSection


def cs(p): return CS([np.array(p.exterior.coords)[:-1][::1 if p.exterior.is_ccw else -1]])
def ext(p, a, b): return cs(p).extrude(b - a).translate((0, 0, a))
def cube(x0, x1, y0, y1, z0, z1): return MF.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


deck2 = L.body.intersection(box(rear_cut, -200, 200, 200))
pocket = L.body.buffer(-wall, join_style=2).intersection(box(L.split_x + L.wall / 2, L.left, 200, 200))
shell2 = L.body.intersection(pocket.buffer(wall, join_style=2))
cup = ext(L.cups[1], top_z - deck_t - 1, top_z + 1)
deck = ext(deck2, top_z - deck_t, top_z) - cup
walls = ext(shell2, under_z, top_z)
void = ext(pocket.buffer(0), under_z + floor_t + floor_slope, top_z + 1)
low = pocket.buffer(-floor_slope, join_style=2)
void += MF.batch_hull([ext(low, under_z + floor_t, under_z + floor_t + .01),
                       ext(pocket, under_z + floor_t + floor_slope, under_z + floor_t + floor_slope + .01)])
void += ext(pocket.intersection(box(floor_x, 0, 200, 200)), under_z - 1, top_z + 1)
# hollow under the sloped floor edges is left solid: only a few grams

yo = in_y - clear
def side_leg(x, s, drop=tab_len):
    a = cube(x - leg_w/2, x + leg_w/2, *sorted((s*(yo - tab_t), s*(yo - tab_t + leg_t))), rim_z, top_z - .5)
    return a + cube(x - leg_w/2, x + leg_w/2, *sorted((s*(yo - tab_t), s*yo)), rim_z - drop, rim_z + 1)


legs = side_leg(2.0, 1) + side_leg(82.0, 1) + side_leg(rib_x, -1, rib_tab)
legs -= cube(rib_x - rib_notch/2, rib_x + rib_notch/2, -60, 0, 0, 91)
xo = in_x - clear                 # front leg leans back from the rim to the deck
legs += MF.batch_hull([cube(xo - tab_t, xo - tab_t + leg_t - 1.2, -20, 20, rim_z, rim_z + 2),
                       cube(84.0, 87.0, -20, 20, top_z - 1, top_z - .5)])
legs += cube(xo - tab_t, xo, -20, 20, rim_z - tab_len, rim_z + 1)
legs = legs ^ (ext(L.body, rim_z + 2, top_z) + cube(-50, 100, -60, 60, 0, rim_z + 2) + cube(-50, 100, -30, 30, 0, top_z))
part = (deck + walls + legs) - void - cup

if __name__ == "__main__":
    lower = trimesh.load(HERE / "exports/fit_lower.stl")
    lowm = MF(mf.Mesh(np.asarray(lower.vertices, np.float32), np.asarray(lower.faces, np.uint32)))
    print("pieces", len(part.decompose()), "| overlap with lower part mm3", round((part ^ lowm).volume(), 3))
    for d in ((1.2, 0), (-1.2, 0), (0, 1), (0, -1)):
        print("  moved", d, "hits lower part:", round((part.translate((*d, 0)) ^ lowm).volume(), 1), "mm3")
    m = part.rotate((180, 0, 0)).translate((0, 0, top_z)).simplify(.002)
    g = m.to_mesh(); tm = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert tm.is_watertight and len(m.decompose()) == 1
    prev = m.slice(.1)
    for z in np.arange(.36, top_z, .24):
        s = m.slice(z)
        for r in s.decompose():
            if (r ^ prev).area() < .01 and r.area() > .2: print("  UNSUPPORTED at", round(z, 2), r.bounds())
        new = (s - prev.offset(.6, mf.JoinType.Round, 2., 24)).area()
        if new > 30: print("  bridge/overhang at print z", round(z, 2), round(new), "mm2")
        prev = s
    print("size", tm.extents.round(1), "g PLA", round(tm.volume * 1.24e-3), "| tray depth", round(top_z - under_z - floor_t, 1))
    scan = HERE.parents[1] / "build/etron-phone-cupholder/scan/al_scaled.npz"
    if scan.exists():             # rough: scan is 3-9 mm off
        d = np.load(scan); v = d["v"]; v = v[(v[:, 2] > 104) & (v[:, 0] > -9) & (v[:, 0] < 130) & (abs(v[:, 1]) < 130) & (v[:, 2] < 175)]
        up = trimesh.Trimesh(part.to_mesh().vert_properties[:, :3], part.to_mesh().tri_verts)
        sd = trimesh.proximity.signed_distance(up, v); i = np.argsort(-sd)[:6]
        print("nearest scan points (positive = inside part):", [(v[k].round().astype(int).tolist(), round(float(sd[k]), 1)) for k in i])
    tm.export(OUT)
    up = tm.copy(); up.apply_transform(trimesh.transformations.rotation_matrix(np.pi, (1, 0, 0))); up.apply_translation((0, 0, top_z)); up.export(OUT.with_name("_corner_in_place.stl"))
    (up + lower if False else trimesh.util.concatenate([up, lower])).export(OUT.with_name("_corner_on_lower.stl"))
