"""Concept render of the v3 layout (sizes are estimates until the gaps are measured)."""
import os
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
from pathlib import Path
import manifold3d as mf, numpy as np, pyrender, trimesh
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
import layout_v3 as L
import ctypes, pyrender.texture
from OpenGL.raw.GL.VERSION.GL_1_1 import glGenTextures as _gen
def _gen1(n):                       # PyOpenGL's own wrapper fails on Python 3.12
    a = (ctypes.c_uint * n)(); _gen(n, a); return a[0]
pyrender.texture.glGenTextures = _gen1
np.infty = np.inf                   # removed in NumPy 2, still used by pyrender

TOP, WING, RIM = 171.4, 122.0, 100.0
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/etron-phone-cupholder/v3_concept.png"
MF = mf.Manifold
def ext(p, a, b):
    p = p.simplify(.01); c = np.array(p.exterior.coords)[:-1]
    return mf.CrossSection([c if p.exterior.is_ccw else c[::-1]]).extrude(b - a).translate((0, 0, a))
def soft(p, r): return p.buffer(-r, 32).buffer(r, 32)
def rounded(p, a, b, r, sign):      # sign -1: outer edge rolls in at the top; +1: opening rolls out
    m = ext(p, a, b - r)
    zs = np.linspace(0, r, 13)
    for u, v in zip(zs[:-1], zs[1:]):
        m += ext(p.buffer(sign * (r - np.sqrt(max(r*r - v*v, 0)) ), 32), b - r + u - .001, b - r + v)
    return m
body2 = soft(L.body, 10)
body = rounded(body2, WING, TOP, 4, -1)
lower = trimesh.load(HERE / "exports/fit_lower.stl")
lm = MF(mf.Mesh(np.asarray(lower.vertices, np.float32), np.asarray(lower.faces, np.uint32)))
rim = lm.slice(99.9).hull()
mid = body2.intersection(box(-200, -200, 200, L.left))
body += MF.batch_hull([rim.extrude(1).translate((0, 0, 99)), ext(soft(mid, 8), WING, WING + 1)])
zs = np.append(np.arange(0.1, 99.9, 1.5), 99.9)
for a, b in zip(zs[:-1], zs[1:]): body += lm.slice((a + b) / 2).hull().extrude(b - a + .01).translate((0, 0, a))
for p, floor, r in ((L.slot, 106, 5), (L.cups[0], 113, 0), (L.cups[1], 113, 0), (L.phone, 125, 7), (L.tray, 128, 9)):
    body -= rounded(soft(p, r) if r else p, floor, TOP + .01, .9, +1)

def tri(m):
    g = m.to_mesh(); return trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
def cup(x):
    return trimesh.creation.revolve(np.array([(0, 0), (30, 0), (37.5, 150), (39, 152), (39, 158), (34, 160), (0, 160)]), sections=96).apply_translation((x, L.cup_y, 113.2))
def slab(dx, dy, dz, x, y, z, r=4):
    s = soft(box(-dx/2, -dy/2, dx/2, dy/2), min(r, dy/2 - .1, dx/2 - .1)); return tri(ext(s, z, z + dz)).apply_translation((x, y, 0))
items = [(cup(L.cup_x[0]), (.93, .93, .91)), (cup(L.cup_x[1]), (.35, .5, .42)),
         (slab(80, 12, 163, -51.5, 66, 125.2), (.13, .14, .17)), (slab(78, 11, 90, -51.5, 81, 125.2), (.42, .24, .15)),
         (slab(163, 12, 80, -6, L.slot_y + 7, 106.2), (.2, .27, .4)),
         (slab(61, 22, 45, 30, 67, 128.2, 10), (.97, .97, .97)), (slab(70, 14, 37, 29, 88, 128.2, 6), (.08, .08, .08))]

def render(with_items, eye, target):
    sc = pyrender.Scene(bg_color=(.95, .95, .94, 1), ambient_light=(.33, .33, .33))
    def add(t, c, rough=.8):
        sc.add(pyrender.Mesh.from_trimesh(t, smooth=False, material=pyrender.MetallicRoughnessMaterial(baseColorFactor=(*c, 1), metallicFactor=0, roughnessFactor=rough)))
    add(tri(body), (.80, .72, .60))
    if with_items:
        for t, c in items: add(t, c, .5)
    def look(e, t):
        f = np.array(e, float) - t; f /= np.linalg.norm(f); r = np.cross((0, 0, 1), f); r /= np.linalg.norm(r)
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, np.cross(f, r), f, e; return M
    t = np.array(target, float)
    sc.add(pyrender.PerspectiveCamera(yfov=np.radians(28), znear=10, zfar=3000), pose=look(eye, t))
    sc.add(pyrender.DirectionalLight(intensity=3.0), pose=look((-150, 350, 700), t))
    sc.add(pyrender.DirectionalLight(intensity=1.1), pose=look((-500, -300, 500), t))
    rr = pyrender.OffscreenRenderer(1100, 1000)
    im, _ = rr.render(sc, flags=pyrender.RenderFlags.SHADOWS_DIRECTIONAL); rr.delete(); return Image.fromarray(im)
if __name__ == "__main__":
    a = render(False, (-380, 210, 610), (-8, 25, 125)); b = render(True, (-430, 250, 560), (-8, 25, 150))
    W = Image.new("RGB", (2200, 1080), (242, 242, 240)); W.paste(a, (0, 80)); W.paste(b, (1100, 80))
    d = ImageDraw.Draw(W); f = ImageFont.load_default(34)
    d.text((40, 24), "v3 concept, seen from the driver's side rear", fill=(40, 40, 40), font=f)
    d.text((1140, 24), "With cups, phones, wallet, key and AirPods", fill=(40, 40, 40), font=f)
    W.save(OUT); print(tri(body).extents.round(1))
