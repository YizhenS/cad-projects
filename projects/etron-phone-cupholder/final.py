"""Final two-piece cupholder: `top` (all five pockets, closed floors) on `lower` (hollow plug, same in-bin shape as fit_lower.stl).

Two tongues on the lower piece's end walls go up into slots under the top. They are tall and snug, so the
driver-side overhang can't tip the top; the joint is glued with two-part epoxy. The joint is hidden under the top.
Frame: +X dash, +Y driver side, Z=0 plug bottom. Both pieces PRINT AS MODELED (right side up), no supports.
Run: python final.py          geometry checks, STLs, assembly
     python final.py slice X  X = top | lower | joint: Bambu project + test slice (run these in parallel)
"""
from pathlib import Path
import sys
import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import layout_v4 as L

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/etron-phone-cupholder"
sys.path.insert(0, str(HERE.parents[1] / "lib"))

# ===== PARAMETERS (mm) =====
top_z, under_z = 171.4, 116.0     # charger top ~111, ridge and passenger ledge 108-113 (scan)
floor_t = 3.0                     # was 2; full cups are the heaviest load
edge_r, rim_r = 2.0, 0.8          # rounding: outside top edge, pocket rims (walls are only 2 mm)
floor_r = 3.0                     # pocket floor to wall
foot = 0.6                        # 45 deg chamfer on the bed edge
step = 0.1                        # slice pitch of the roundings
wall = 1.6                        # lower piece
rib_x, rib_t = (-62.0, -20.0, 20.0, 62.0), 1.3    # two cross ribs under each cup
spine_y = 13.6                    # lengthwise rib under both cup centers
tongue_w, tongue_t, tongue_h = 56.0, 2.6, 28.0
tongue_x = 98.6                   # outer face, just inside the end wall's outer face
clear, crush = 0.2, 0.30          # joint gap per side; small ribs that take it up (0.30 was the better one in the test; the final is also glued with epoxy)
lead, lead_gap = 0.8, 0.25        # 45 deg slope at the slot's mouth; matching slope at the tongue's root stays this far off it, so the flat faces touch first
corner_relief = 20.0
rim_z = 100.0                     # fit_lower.stl ends here
filament, colour = "Bambu PETG Matte @BBL P2S 0.4 nozzle", "#A3D8E1"

MF = mf.Manifold
polys = lambda g: [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > .01]


def cs(g):
    out = mf.CrossSection()
    ring = lambda r, up: np.array(r.coords)[:-1][::1 if r.is_ccw == up else -1]
    for p in polys(g): out += mf.CrossSection([ring(p.exterior, True), *[ring(r, False) for r in p.interiors]])
    return out


def ext(g, a, b): return (g if isinstance(g, mf.CrossSection) else cs(g)).extrude(b - a).translate((0, 0, a))
def add(ms): return MF.batch_boolean(ms, mf.OpType.Add)
def xz(p, ya, yb): return MF.hull_points(np.array([(x, y, z) for y in (ya, yb) for x, z in p], float))
def arc(r, h): return r - np.sqrt(max(r * r - (r - h) ** 2, 0))     # inset at height h above the start of a rounding
def to_mf(tm): return MF(mf.Mesh(np.asarray(tm.vertices, np.float32), np.asarray(tm.faces, np.uint32)))


def to_tm(m):
    g = m.simplify(.002).to_mesh()
    return trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)


def soft_block(outline, z0, z1, pockets=()):
    """Block with rounded top edge and rims, chamfered bed edge, pockets with rounded floors."""
    outline, zr = outline.simplify(.01), z1 - edge_r
    holes = unary_union(pockets) if pockets else Polygon()
    ms = [ext(outline.buffer(-(foot - h)), z0 + h, z0 + h + step + .001) for h in np.arange(0, foot, step)]
    ms.append(ext(outline, z0 + foot, zr + .001))
    for h in np.arange(0, edge_r - 1e-6, step):
        z = zr + h
        rim = arc(rim_r, z1 - z - step / 2) if z > z1 - rim_r - 1e-6 else 0
        a = outline.buffer(-arc(edge_r, edge_r - h - step / 2)).difference(holes.buffer(rim))
        ms.append(ext(a.buffer(-.2).buffer(.2), z, z + step + (.001 if h < edge_r - 1.5 * step else 0)))
    m = add(ms)
    if pockets:
        zf = z0 + floor_t
        cut = [ext(holes, zf + floor_r, z1 + 1)]
        cut += [ext(unary_union([p.buffer(-arc(floor_r, h + step / 2)) for p in pockets]), zf + h, zf + h + step + .001)
                for h in np.arange(0, floor_r - 1e-6, step)]
        m -= add(cut)
    return m


def tongue(w, h, x1, z, s=1, crush=crush):     # outer face at s*x1, crush ribs on both faces and both ends; crush=0: no ribs
    x0 = x1 - tongue_t
    m = xz([(x0, z - 1), (x1, z - 1), (x1, z + h - 1), (x1 - .8, z + h), (x0 + .8, z + h), (x0, z + h - 1)], -w / 2 + .5, w / 2 - .5)
    m += xz([(x0 + .5, z - 1), (x1 - .5, z - 1), (x1 - .5, z + h - 1), (x1 - 1, z + h), (x0 + 1, z + h), (x0 + .5, z + h - 1)], -w / 2, w / 2)
    e = lead - lead_gap + clear                                      # sloped root, with the same slope mirrored below so it prints without supports
    ring = lambda e, zz: ext(box(x0 - e, -w / 2 - e, x1 + e, w / 2 + e), zz, zz + .01)
    m += MF.batch_hull([ring(e, z - .01), ring(0, z + e - .01)]) + MF.batch_hull([ring(0, z - e), ring(e, z - .01)])
    if not crush: return m if s > 0 else m.mirror((1, 0, 0))
    r, d = .6, crush - .6
    pts = [(x, y) for y in (-w * .35, w * .35) for x in (x0 - d, x1 + d)] + [(x0 + tongue_t / 2, y) for y in (-w / 2 - d, w / 2 + d)]
    for x, y in pts:
        m += MF.cylinder(h - 4, r, r, 24).translate((x, y, z)) + MF.cylinder(2.5, r, .1, 24).translate((x, y, z + h - 4))
    return m if s > 0 else m.mirror((1, 0, 0))


def tongue_slot(w, h, x1, z, s=1):
    a, b, y = x1 - tongue_t - clear, x1 + clear, w / 2 + clear
    m = MF.cube((b - a, 2 * y, h + 1.6)).translate((a, -y, z - 1))
    ring = lambda e, zz: ext(box(a - e, -y - e, b + e, y + e), zz, zz + .01)
    m += MF.batch_hull([ring(lead, z - .01), ring(0, z + lead)])         # lead-in, also clears the squished first layer
    return m if s > 0 else m.mirror((1, 0, 0))


def make_top():
    m = soft_block(L.top, under_z, top_z, L.parts)
    for s in (-1, 1): m -= tongue_slot(tongue_w, tongue_h, tongue_x, under_z, s)
    x, y = L.top.bounds[:2]                                          # 45 deg relief under the rear passenger corner, where the console is closest
    c = corner_relief
    return m - MF.hull_points(np.array([(x - 1, y - 1, under_z - 1), (x + c, y - 1, under_z - 1), (x - 1, y + c, under_z - 1), (x - 1, y - 1, under_z + c)], float))


def make_lower(crush=crush):
    fit = to_mf(trimesh.load(HERE / "exports/fit_lower.stl"))
    zs = np.append(np.arange(0, rim_z, .5), rim_z)
    outer = [fit.slice(float(np.clip(z, .01, rim_z - .01))).hull() for z in zs]
    k, cav = int(np.ceil(wall / .5)), []
    for i in range(len(zs)):                                         # keep the wall on slopes too
        c = outer[i]
        for j in range(max(0, i - k), min(len(zs), i + k + 1)): c = c ^ outer[j]
        cav.append(c.offset(-wall, mf.JoinType.Round, 2., 64))
    st = lambda q: add([MF.batch_hull([ext(q[i], zs[i], zs[i] + .002), ext(q[i + 1], zs[i + 1], zs[i + 1] + .002)]) for i in range(len(zs) - 1)])
    solid = st(outer) + ext(outer[-1], rim_z - .01, under_z)
    cavity = st(cav) + ext(cav[0], -1, .01) + ext(cav[-1], rim_z - .01, under_z + 1)
    ribs = add([MF.cube((rib_t, 200, under_z)).translate((x - rib_t / 2, -100, 0)) for x in rib_x] + [MF.cube((400, rib_t, under_z)).translate((-200, spine_y - rib_t / 2, 0))])
    m = (solid - cavity) + (ribs ^ solid)
    for s in (-1, 1):
        x0, xo = tongue_x - tongue_t, tongue_x + .1                  # thicker root, 45 deg ramp below it
        root = xz([(xo, 100), (x0, 104), (x0, under_z), (xo, under_z)], -tongue_w / 2, tongue_w / 2)
        m += (root if s > 0 else root.mirror((1, 0, 0))) + tongue(tongue_w, tongue_h, tongue_x, under_z, s, crush)
    return m, fit, solid


def joint_test():
    """Small copy of the joint; its block has the final's rounding, so it's also the ironing and colour swatch."""
    import marks as K
    dots = lambda n, x, y, z, along=(1, 0): add([MF.cylinder(K.MARK_H + .01, K.DOT_D / 2, K.DOT_D / 2, 32).translate((x + along[0] * (i - (n - 1) / 2) * K.DOT_GAP, y + along[1] * (i - (n - 1) / 2) * K.DOT_GAP, z - .01)) for i in range(n)])
    w, h = 26.0, 16.0
    block = soft_block(box(-9, -19, 9, 19).buffer(-4).buffer(4), 0, 22) - tongue_slot(w, h, tongue_t / 2, 0)
    block += ext(box(7, -6, 18, 6), 0, 2) - tongue_slot(w, h, tongue_t / 2, 0)
    def base(n, crush):                                              # dots on a low tab outside the block: nothing on the mating face
        m = ext(box(-9, -19, 9, 19).buffer(-4).buffer(4), 0, 4) + ext(box(-18, -6, -7, 6), 0, 2)
        m += tongue(w, h, tongue_t / 2, 4, 1, crush)
        return m + dots(n, -13.5, 0, 2, (0, 1)) if n else m
    return block + dots(1, 13.5, 0, 2), base


def supported(m, z1):             # every new island must touch the layer below
    prev, bad = m.slice(.1), []
    for z in np.arange(.3, z1, .2):
        s = m.slice(float(z))
        bad += [(round(float(z), 1), [round(v) for v in r.bounds()]) for r in s.decompose() if r.area() > .05 and (r ^ prev).area() < .01]
        prev = s
    return bad


def slice_file(which):
    from bambu_project import make_project
    from plate_3mf import write_plate
    if which == "joint":
        parts = {n: trimesh.load(BUILD / f"joint_{k}.stl") for k, n in ((2, "2 dots - ridges 0.25"), (3, "3 dots - ridges 0.30"))}
    else:
        parts = {f"cupholder {which}": trimesh.load(BUILD / f"final_{which}.stl")}
    raw = BUILD / f"_raw_{which}.3mf"
    write_plate(raw, parts)
    opt = dict(wall_loops="4", sparse_infill_density="10%", sparse_infill_pattern="gyroid", enable_support="0")
    if which == "top": opt["ironing_type"] = "topmost"
    if which == "top": opt |= dict(bottom_shell_layers="10", top_shell_layers="5")     # 15 layers = the 3 mm floors print solid
    if which == "lower": opt |= dict(brim_type="outer_only", brim_width="4")
    make_project(raw, BUILD / f"final_{which}.3mf", [colour], filaments=filament, **opt)
    raw.unlink()


if __name__ == "__main__":
    if sys.argv[1:2] == ["slice"]:
        slice_file(sys.argv[2]); sys.exit()
    top, (lower, fit, solid) = make_top(), make_lower()
    # ---- in-bin shape unchanged ----
    for z in (1, 20, 40, 60, 66, 80, 98):
        a, b = lower.slice(z).hull(), fit.slice(z).hull()
        assert (a - b).area() + (b - a).area() < 1, z
    assert abs(L.cup_y - spine_y) < .1
    # ---- cup floors: thin plate resting on the lower piece, 1.5 kg cup at 3 g (pothole); worst cup ----
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    def sag(t, seat, h=1.0, E=1500., nu=.38, F=1.5 * 9.81 * 3):      # finite differences, floor edge held by the cup wall
        n = int(L.cup_d / h) + 5; c = (n - 1) / 2; worst = 0
        for cx in L.cup_x:
            X = cx + (np.arange(n) - c) * h; Y = L.cup_y + (np.arange(n) - c) * h
            free = np.array([[np.hypot(x - cx, y - L.cup_y) < L.cup_d / 2 - .5 and not seat(x, y) for y in Y] for x in X])
            idx = -np.ones((n, n), int); idx[free] = np.arange(free.sum()); A = lil_matrix((free.sum(),) * 2)
            for i, j in np.argwhere(free):
                for di, dj, w in ((0, 0, 20), (1, 0, -8), (-1, 0, -8), (0, 1, -8), (0, -1, -8), (1, 1, 2), (1, -1, 2), (-1, 1, 2), (-1, -1, 2), (2, 0, 1), (-2, 0, 1), (0, 2, 1), (0, -2, 1)):
                    k = idx[i + di, j + dj]
                    if k >= 0: A[idx[i, j], k] += w
            q = F / (np.pi * (L.cup_d / 2) ** 2) * h ** 4 / (E * t ** 3 / 12 / (1 - nu ** 2))
            worst = max(worst, spsolve(A.tocsr(), np.full(free.sum(), q)).max())
        return worst
    near = lambda xs, ys: lambda x, y: any(abs(x - a) <= .7 for a in xs) or any(abs(y - b) <= .7 for b in ys)
    print("cup floor sag, mm: before (2 mm, ribs at 33)", round(sag(2., near((-33, 33), (41.1,))), 3), "| now", round(sag(floor_t, near(rib_x, (spine_y, 41.1))), 3))
    # ---- joint ----
    crushv = (top ^ lower).volume()
    plain = lambda *d: (top.translate(d) ^ lower).volume() - crushv
    print("crush-rib overlap mm3", round(crushv, 2), "| extra when moved 0.5 mm:", {n: round(plain(*d), 1) for n, d in {"dash": (.5, 0, 0), "rear": (-.5, 0, 0), "driver": (0, .5, 0), "pass.": (0, -.5, 0)}.items()})
    for deg in (.5, 1, 2):
        t = top.translate((0, -41.9, -under_z)).rotate((-deg, 0, 0)).translate((0, 41.9, under_z))
        print(f"  tipped {deg} deg to the driver side: blocked by {(t ^ lower).volume() - crushv:.1f} mm3")
    block, base = joint_test()
    # flat faces meet, nothing else touches (ribs left out); print squish allowance: also with the block 0.15 mm off to any side
    for n, a, b, z in (("final", top, make_lower(0)[0], under_z), ("test", block.translate((0, 0, 4)), base(0, 0), 4)):
        hit = max((a.translate((x, y, .001)) ^ b).volume() for x, y in ((0, 0), (.15, 0), (-.15, 0), (0, .15), (0, -.15)))
        face = (a.slice(z + .005) ^ b.slice(z - .005)).area()
        print(f"  {n}: overlap without ribs {hit:.3f} mm3, flat contact {face:.0f} mm2"); assert hit < .01 and face > 100
    for n, c in ((2, .25), (3, .30)):
        t0 = block.translate((0, 0, 4)); b = base(n, c); v0 = (t0 ^ b).volume()
        # solid contact above the mating face must be the ribs only: dots and tab stay clear
        assert ((t0 ^ b) - tongue(26., 16., tongue_t / 2, 4, 1, c)).volume() < .001
        print(f"  test base, {n} dots, ridges {c}: ridge overlap {v0:.2f} mm3")
    # ---- car scan ----
    d = np.load(BUILD / "scan/al_scaled.npz")
    v = trimesh.sample.sample_surface(trimesh.Trimesh(d["v"], d["f"], process=False), 60000, seed=1)[0]
    import shapely
    for n, sel in {"underside, z 60-116": (v[:, 2] > 60) & (v[:, 2] < under_z), "body, z 116-155": (v[:, 2] >= under_z) & (v[:, 2] < 155)}.items():
        q = v[sel]; dist = shapely.distance(shapely.points(q[:, :2]), L.top)
        if "under" in n:
            q = q[dist < .1]; o = np.c_[q[:, :2], np.full(len(q), 90.)]
            body = to_tm(top); loc, i, _ = body.ray.intersects_location(o, np.tile([0, 0, 1.], (len(o), 1)), multiple_hits=False)
            g = loc[:, 2] - q[i, 2]; p = q[i]
            for name, s in {"driver": p[:, 1] > 60, "ridge": (p[:, 1] > 42) & (p[:, 1] <= 60), "passenger": p[:, 1] < -42, "rear": (p[:, 0] < -99) & (abs(p[:, 1]) <= 42), "dash": (p[:, 0] > 99) & (abs(p[:, 1]) <= 42)}.items():
                print("  gap under the top,", name, "min", round(g[s].min(), 1), "at", p[s][g[s].argmin()].round().tolist())
        else: print("scan", n, "| closest wall", round(dist.min(), 1), "at", q[dist.argmin()].round().tolist())
    # ---- export ----
    out = {"final_top": top.translate((0, 0, -under_z)), "final_lower": lower}
    out |= {"joint_1": block, "joint_2": base(2, .25), "joint_3": base(3, .30)}
    for n, m in out.items():
        tm = to_tm(m); assert tm.is_watertight and len(m.decompose()) == 1, (n, len(m.decompose()))
        tm.export(BUILD / f"{n}.stl")
        print(n, tm.extents.round(1), "cm3 solid", round(tm.volume / 1000, 1), "| unsupported islands:", supported(m, tm.extents[2]) or "none")
    trimesh.util.concatenate([to_tm(top), to_tm(lower)]).export(BUILD / "_final_assembled.stl")
    print("pocket depth", top_z - under_z - floor_t)
