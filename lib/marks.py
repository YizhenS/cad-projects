"""Raised ID marks (dots and numbers) for fit-test pieces.

Engraved 1.2 mm dots and 2.8 mm engraved numbers were hard to read on the
P2S at 0.2 mm layers. Raised marks of this size read clearly. For extra
contrast, add a filament change in the slicer at the layer where the marks
start (the top face height).
"""
import numpy as np
import trimesh
import cadquery as cq

DOT_D = 2.0          # mm
DOT_GAP = 3.2        # centre to centre
MARK_H = 0.6         # raised height, 3 layers at 0.2
TEXT_H = 4.0         # number height, bold


def cq_dots(count, x, y, z, gap=DOT_GAP, d=DOT_D):
    """Row of raised dots along X, standing on the face at height z."""
    return (cq.Workplane("XY").workplane(offset=z - 0.01)
            .pushPoints([(x + (i - (count - 1) / 2) * gap, y) for i in range(count)])
            .circle(d / 2).extrude(MARK_H + 0.01))


def cq_text(txt, x, y, z, size=TEXT_H):
    return (cq.Workplane("XY").workplane(offset=z - 0.01).center(x, y)
            .text(txt, size, MARK_H + 0.01, kind="bold", halign="center", valign="center"))


def _dot(d):
    return trimesh.creation.cylinder(d / 2, MARK_H + 0.02, sections=32)


def mesh_dots_top(m, count, r, z_top, gap=DOT_GAP, d=DOT_D, start=-np.pi / 2):
    """Raised dots in a short arc at radius r on a flat top face (round parts)."""
    dots = []
    for i in range(count):
        a = start + (i - (count - 1) / 2) * gap / r
        c = _dot(d)
        c.apply_translation([r * np.cos(a), r * np.sin(a), z_top + MARK_H / 2])
        dots.append(c)
    return _union(m, dots)


def mesh_dots_side(m, count, r, z, gap=DOT_GAP, d=DOT_D, start=-np.pi / 2):
    """Raised dots on a vertical cylindrical wall of radius r, at height z."""
    dots = []
    for i in range(count):
        a = start + (i - (count - 1) / 2) * gap / r
        c = _dot(d)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        c.apply_translation([r - 0.01 + MARK_H / 2, 0, z])
        c.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1]))
        dots.append(c)
    return _union(m, dots)


def _union(m, extra):
    out = trimesh.boolean.union([m, *extra], engine="manifold")
    assert out.is_watertight and out.volume > m.volume
    return out


def cq_dots_side(count, r, z, gap=DOT_GAP, d=DOT_D, start_deg=-90.0):
    """Raised dots on a vertical cylindrical wall of radius r (centred on Z), at height z."""
    out = None
    for i in range(count):
        a = start_deg + (i - (count - 1) / 2) * gap / r * 180 / np.pi
        dot = (cq.Workplane("YZ").workplane(offset=r - 0.3).center(0, z)
               .circle(d / 2).extrude(MARK_H + 0.3)
               .rotate((0, 0, 0), (0, 0, 1), a))
        out = dot if out is None else out.union(dot)
    return out
