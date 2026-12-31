"""Side-entry snap clip for a thin round cable, tape or screw mounted.

    python cable_clip.py     -> build/cable-clips/*.3mf and preview.png

Profile axes: X along the wall, Y away from it, wall-side face at Y = -BASE_T.
Z is the cable direction and the print direction, so the arm bends along its
layers instead of across them.
"""
import sys
from math import asin, cos, sin, pi, degrees
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))
from marks import DOT_D, DOT_GAP, MARK_H  # noqa: E402
from plate_3mf import write_plate  # noqa: E402

OUT = ROOT / "build" / "cable-clips"

CABLE_D = 2.5        # mm, cable outside diameter
PLAY = 0.3           # bore = cable + play (small bores print undersize)
MOUTH = 1.9          # gap the cable snaps through; smaller = firmer
TEST_MOUTHS = (2.1, 1.9, 1.7)   # 1, 2, 3 dots
ARM_T = 1.2          # arm thickness, 3 lines with a 0.4 nozzle
BASE_T = 2.0
SINK = 0.4           # bore is sunk this far into the base, so the cable sits in a groove
WIDTH = 10.0         # along the cable; one strip of 10 mm tape
TAB = 1.8            # length of the lead-in / finger tab
TAB_DEG = 25.0       # tab angle away from the base
ROOT_FILLET = 1.0
FOOT = 0.3           # bottom-edge chamfer against elephant foot
TAPE_X = (-8.0, 8.0)
SCREW_X = (-11.5, 7.0)
SCREW_D = 3.4        # M3 or a 3 mm wood screw, pan head
SCREW_HEAD = 6.0
SCREW_AT = -7.0

BORE_R = (CABLE_D + PLAY) / 2
MID_R = BORE_R + ARM_T / 2
CY = BORE_R - SINK


def lip_angle(mouth):
    """Angle where the arm ends, so its rounded tip is `mouth` above the base."""
    return asin((mouth + ARM_T / 2 - CY) / MID_R)


def cyl(r, x, y):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(WIDTH)


def clip(mouth=MOUTH, screw=False, dots=0):
    x0, x1 = SCREW_X if screw else TAPE_X
    base = cq.Workplane("XY").box(x1 - x0, BASE_T, WIDTH, centered=False).translate((x0, -BASE_T, 0))
    a = lip_angle(mouth)
    far = 20.0
    # ring, keeping everything counter-clockwise from the lip round to the base
    pts = [(0, CY)] + [(far * cos(t), CY + far * sin(t)) for t in np.linspace(a, 1.5 * pi, 9)]
    sector = cq.Workplane("XY").polyline(pts).close().extrude(WIDTH)
    ring = cyl(BORE_R + ARM_T, 0, CY).intersect(sector)
    ring = ring.intersect(cq.Workplane("XY").box(40, 40, WIDTH, centered=(True, False, False))
                          .translate((0, -BASE_T / 2, 0)))
    body = base.union(ring)
    root = (-((BORE_R + ARM_T) ** 2 - CY ** 2) ** 0.5, 0, WIDTH / 2)
    body = body.edges(cq.selectors.NearestToPointSelector(root)).fillet(ROOT_FILLET)
    # rounded lip and the tab that guides the cable in
    lx, ly = MID_R * cos(a), CY + MID_R * sin(a)
    tx, ty = lx + TAB * cos(TAB_DEG * pi / 180), ly + TAB * sin(TAB_DEG * pi / 180)
    bar = (cq.Workplane("XY").box(TAB, ARM_T, WIDTH, centered=(False, True, False))
           .rotate((0, 0, 0), (0, 0, 1), TAB_DEG).translate((lx, ly, 0)))
    body = body.union(cyl(ARM_T / 2, lx, ly)).union(bar).union(cyl(ARM_T / 2, tx, ty))
    body = body.cut(cyl(BORE_R, 0, CY)).clean()
    body = body.faces("<Z").edges().chamfer(FOOT)
    front = cq.Workplane("XZ", origin=(0, 0, 0))      # normal is -Y
    if screw:
        body = body.cut(front.center(SCREW_AT, WIDTH / 2).circle(SCREW_D / 2).extrude(BASE_T + 1))
    if dots:                                                    # on the room side, clear of tape and cable
        d = (cq.Workplane("XZ", origin=(0, MARK_H, 0))
             .pushPoints([(-5.6, WIDTH / 2 + (i - (dots - 1) / 2) * DOT_GAP) for i in range(dots)])
             .circle(DOT_D / 2).extrude(MARK_H + 0.2))
        body = body.union(d)
    assert body.solids().size() == 1 and body.val().isValid()
    return body


def arm_strain(mouth):
    """Peak bending strain if a rigid cable opens the mouth to CABLE_D (soft jackets need less)."""
    a, end = lip_angle(mouth), pi + asin(CY / (BORE_R + ARM_T))
    t = np.linspace(a, end, 2000)
    lever = MID_R * (cos(a) - np.cos(t))
    y = lever ** 2 * MID_R
    flex = ((y[1:] + y[:-1]) / 2 * np.diff(t)).sum()
    return (CABLE_D - mouth) * lever.max() * ARM_T / 2 / flex


def check(body, mouth):
    """Measure the finished solid with cable-sized probes instead of trusting the parameters."""
    def hit(d, x, y):
        p = cq.Workplane("XY").workplane(offset=1).center(x, y).circle(d / 2).extrude(WIDTH - 2)
        return p.intersect(body).val().Volume() if p.intersect(body).solids().size() else 0.0
    assert hit(CABLE_D, 0, CY) < 1e-6, "cable does not fit the bore"
    lx = MID_R * cos(lip_angle(mouth))
    assert hit(mouth - 0.02, lx, mouth / 2) < 1e-6, "mouth narrower than asked"
    assert hit(mouth + 0.05, lx, mouth / 2) > 1e-6, "mouth wider than asked"
    assert hit(CABLE_D, 0, CY + 0.4) > 1e-3, "cable lifts straight out"
    # the cable must find no free way out at any height
    for x in np.arange(0, 5, 0.1):
        if all(hit(CABLE_D, x, y) > 1e-6 for y in np.arange(CABLE_D / 2 - SINK, 3.2, 0.05)):
            return
    raise AssertionError("cable falls out of the mouth")


def mesh(body):
    v, f = body.val().tessellate(0.01, 0.1)
    m = trimesh.Trimesh([p.toTuple() for p in v], f)
    assert m.is_watertight and abs(m.volume / body.val().Volume() - 1) < 5e-3
    return m


def grid(parts, dx, dy, cols):
    out = {}
    for i, (n, m) in enumerate(parts.items()):
        m = m.copy()
        m.apply_translation(((i % cols) * dx, -(i // cols) * dy, 0))
        out[n] = m
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    test = {}
    for i, mouth in enumerate(TEST_MOUTHS, 1):
        b = clip(mouth, dots=i)
        check(b, mouth)
        print(f"{i} dot(s): mouth {mouth}, lip at {degrees(lip_angle(mouth)):.0f} deg, "
              f"arm strain <= {arm_strain(mouth) * 100:.1f} %")
        test[f"{i} dot{'s' * (i > 1)} - mouth {mouth}"] = mesh(b)
    write_plate(OUT / "fit_test.3mf", grid(test, 24, 14, 3))
    tape, scr = clip(), clip(screw=True)
    check(tape, MOUTH), check(scr, MOUTH)
    head_gap = -(BORE_R + ARM_T + ROOT_FILLET) - (SCREW_AT + SCREW_HEAD / 2)
    assert head_gap > -0.3, "screw head hits the clip"
    write_plate(OUT / "tape_clips_x8.3mf", grid({f"tape clip {i}": mesh(tape) for i in range(1, 9)}, 24, 14, 4))
    write_plate(OUT / "screw_clips_x8.3mf", grid({f"screw clip {i}": mesh(scr) for i in range(1, 9)}, 27, 14, 4))
    preview(tape, scr, list(test.values()))


def preview(tape, scr, tests):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    fig, ax = plt.subplots(1, 3, figsize=(15, 5), dpi=130)
    m = mesh(tape)
    top = m.triangles[(m.triangles[:, :, 2] > WIDTH - 1e-3).all(1)][:, :, :2]
    ax[0].add_collection(PolyCollection(top, facecolor="#8fa3b5", edgecolor="#8fa3b5", lw=.3))
    ax[0].add_patch(plt.Circle((0, CABLE_D / 2 - SINK), CABLE_D / 2, fc="#e07b39"))
    lx = MID_R * cos(lip_angle(MOUTH))
    ax[0].annotate("", (lx, 0), (lx, MOUTH), arrowprops=dict(arrowstyle="<->", shrinkA=0, shrinkB=0))
    ax[0].text(lx + .3, .75, f"{MOUTH} mouth")
    ax[0].text(0, CABLE_D / 2 - SINK, f"{CABLE_D}", ha="center", va="center")
    ax[0].axhline(-BASE_T, color="k", lw=2)
    ax[0].text(-7.8, -BASE_T - .6, "wall / desk (tape side)")
    ax[0].set(xlim=(-8.5, 8.5), ylim=(-3.5, 5), aspect="equal", title="Profile (mm), cable enters from the right")

    def shade(a, meshes, title):
        light = np.array([.3, .8, .52])
        R = trimesh.transformations.rotation_matrix(0.65, [1, 0, 0]) @ \
            trimesh.transformations.rotation_matrix(-0.55, [0, 1, 0])
        tris, col, depth = [], [], []
        for i, q in enumerate(meshes):
            q = q.copy()
            for _ in range(2):
                q = q.subdivide()
            q.apply_transform(R)
            q.apply_translation((i * 21, 0, 0))
            k = q.face_normals[:, 2] > 0
            s = .35 + .6 * np.clip(q.face_normals[k] @ light, 0, 1)
            tris += list(q.triangles[k][:, :, :2]); depth += list(q.triangles_center[k][:, 2])
            col += [(.62 * v, .74 * v, .88 * v) for v in s]
        o = np.argsort(depth)
        a.add_collection(PolyCollection([tris[i] for i in o], facecolors=[col[i] for i in o],
                                        edgecolors=[col[i] for i in o], lw=.3))
        a.autoscale(); a.set_aspect("equal"); a.axis("off"); a.set_title(title)
    shade(ax[1], [m, mesh(scr)], "Tape and screw versions")
    shade(ax[2], tests, "Fit test: 1, 2, 3 dots")
    fig.tight_layout()
    fig.savefig(OUT / "preview.png")


if __name__ == "__main__":
    main()
