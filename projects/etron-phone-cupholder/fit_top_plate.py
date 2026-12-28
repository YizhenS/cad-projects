"""Thin test of the new top: real outline and openings, sits on the printed black gauge (fit_gauge_onepiece.stl).

Tabs underneath drop into the gauge's windows, so it can't slide. A skirt stiffens the part past the gauge's front edge.
PRINTS UPSIDE DOWN (exported that way): visible face on the bed, tabs up, no supports.
"""
from pathlib import Path
import sys
import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import fit_gauge_onepiece as G
import layout_v4 as L

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))

# ===== PARAMETERS (mm) =====
deck_t = 2.4
tab_h, tab_t, clear = 5.0, 2.0, 0.35      # tabs below the deck, into the gauge windows
skirt_h, skirt_t, skirt_gap = 8.0, 2.0, 0.8
min_tab = 12.0                            # drop tab scraps smaller than this, mm2
foot = 0.2                                # first layer pulled in, so squish doesn't change the size

BUILD = HERE.parents[1] / "build/etron-phone-cupholder"
z0 = G.top_z                              # underside of the deck = top of the gauge
polys = lambda g: [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0]


def ext(g, a, b):
    out = mf.CrossSection()
    ring = lambda r, up: np.array(r.coords)[:-1] if r.is_ccw == up else np.array(r.coords)[:-1][::-1]
    for p in polys(g): out += mf.CrossSection([ring(p.exterior, True), *[ring(r, False) for r in p.interiors]])
    return out.extrude(b - a).translate((0, 0, a))


def section(z):                           # gauge cross-section at height z
    out = Polygon()
    for c in G.part.slice(z).to_polygons(): out = out.symmetric_difference(Polygon(c).buffer(0))
    return out


deck2 = L.top.difference(unary_union(L.parts))
near = unary_union([section(z) for z in np.arange(z0 - max(tab_h, skirt_h) - .3, z0, .8)])   # gauge where tabs and skirt go
tab_zone = unary_union([section(z) for z in np.arange(z0 - tab_h - .3, z0, .6)]).buffer(clear)
windows = [Polygon(r) for p in polys(section(z0 - 1)) for r in p.interiors]
tabs = unary_union([w.buffer(-clear, join_style=2).difference(w.buffer(-clear - tab_t, join_style=2)) for w in windows])
tabs = tabs.intersection(deck2.buffer(-.4)).difference(tab_zone.buffer(-.01)).buffer(-.55).buffer(.55)
tabs = unary_union([p for p in polys(tabs) if p.area > min_tab])
edge = deck2.difference(L.top.buffer(-skirt_t))
cup_rim = unary_union(L.parts).buffer(skirt_t).intersection(deck2)
skirt = unary_union([edge, cup_rim]).difference(near.buffer(skirt_gap)).difference(box(-300, -200, 60, 200)).buffer(-.55).buffer(.55)
skirt = unary_union([p for p in polys(skirt) if p.area > min_tab])
top_t = z0 + deck_t
part = (ext(deck2, z0, top_t - .2) + ext(deck2.buffer(-foot), top_t - .21, top_t)
        + ext(tabs, z0 - tab_h, z0 + .1) + ext(skirt, z0 - skirt_h, z0 + .1))

if __name__ == "__main__":
    gt = trimesh.load(BUILD / "fit_gauge_onepiece.stl")
    gauge = G.to_mf(gt).translate((0, 0, -z0)).rotate((180, 0, 0))
    hit = lambda *d: round((gauge ^ part.translate(d)).volume(), 2)
    print("overlap seated", hit(0, 0, .01), "| tabs", [(round(p.centroid.x), round(p.centroid.y), round(p.area)) for p in polys(tabs)], "| skirt pieces", len(polys(skirt)))
    for n, d in {"dash": (1, 0), "armrest": (-1, 0), "driver": (0, 1), "passenger": (0, -1)}.items():
        print("  play toward", n, next((round(k, 2) for k in np.arange(.05, 8, .05) if hit(d[0]*k, d[1]*k, .01) > .1), ">8"), "mm")
    print("  worst overlap while lowering:", max(hit(0, 0, h) for h in np.arange(.01, 10, .5)))
    m = part.translate((0, 0, -top_t)).rotate((180, 0, 0)).simplify(.002)
    g = m.to_mesh(); tm = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert tm.is_watertight and len(m.decompose()) == 1
    print("size", tm.extents.round(1), "g", round(tm.volume * 1.24e-3))
    print("narrowest deck strip >= 1.9 mm:", deck2.buffer(-.95).geom_type == "Polygon")
    tm.export(BUILD / "fit_top_plate.stl")
    up = part.to_mesh(); q = gauge.to_mesh()
    trimesh.util.concatenate([trimesh.Trimesh(v.vert_properties[:, :3], v.tri_verts) for v in (up, q)]).export(BUILD / "_top_on_gauge.stl")
    from bambu_project import make_project
    from plate_3mf import write_plate
    raw = BUILD / "_top_raw.3mf"
    write_plate(raw, {"top test plate": tm})
    make_project(raw, BUILD / "fit_top_plate.3mf", ["#FFFFFF"], wall_loops="3"); raw.unlink()
