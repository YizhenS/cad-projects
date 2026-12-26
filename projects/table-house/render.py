"""Colour render of the assembled house, with and without its contents."""
import os
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
from pathlib import Path
import numpy as np, pyrender, trimesh
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "build" / "table-house"
COL = {"tower_lower": (.55, .70, .62), "tower_upper": (.95, .94, .90), "roof": (.72, .18, .18),
       "trivet_house": (.95, .94, .90), "porch": (.55, .70, .62), "trim": (.72, .18, .18)}
DECOR = {"blue": (.25, .48, .75), "white": (.97, .97, .97), "brown": (.50, .33, .18), "black": (.1, .1, .1),
         "red": (.72, .18, .18)}
ITEM = {"tissue_box": (.45, .6, .85), "trivets": (.62, .43, .25), "coasters": (.85, .68, .35),
        "shaker_1": (.8, .8, .82), "shaker_2": (.3, .3, .32)}


def look(eye, at):
    f = np.subtract(eye, at); f = f / np.linalg.norm(f)
    r = np.cross([0, 0, 1], f); r /= np.linalg.norm(r)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, np.cross(f, r), f, eye
    return m


def shot(files, eye, at):
    s = pyrender.Scene(bg_color=(1, 1, 1, 1), ambient_light=(.3,) * 3)
    for f, c, dz in files:
        m = trimesh.load(OUT / f"{f}.stl"); m.apply_translation((0, 0, dz))
        s.add(pyrender.Mesh.from_trimesh(m, smooth=False, material=pyrender.MetallicRoughnessMaterial(
            baseColorFactor=(*[x ** 2.2 for x in c], 1), metallicFactor=0, roughnessFactor=.8, doubleSided=True)))
    pose = look(eye, at)
    s.add(pyrender.PerspectiveCamera(yfov=.42, znear=100, zfar=4000), pose=pose)
    s.add(pyrender.DirectionalLight(intensity=1.5), pose=look(np.add(eye, (-500, 0, 500)), at))
    s.add(pyrender.DirectionalLight(intensity=.7), pose=look(np.add(eye, (700, 0, 0)), at))
    r = pyrender.OffscreenRenderer(1000, 900)
    img, depth = r.render(s); r.delete()
    img = img.copy(); img[depth == 0] = (225, 230, 236)
    return Image.fromarray(img)


P = [(f"asm_{n}", c, 0) for n, c in COL.items()]
I = [(f"item_{n}", c, 0) for n, c in ITEM.items()]
ex = [(f, c, {"asm_roof": 110, "asm_tower_upper": 45}.get(f, 0)) for f, c, _ in P]
P += [(f"decor_{n}", c, 0) for n, c in DECOR.items()]
ex += [("decor_" + n + s, c, dz) for n, c in DECOR.items() for s, dz in (("_up", 45), ("_low", 0))
       if (OUT / f"decor_{n}{s}.stl").exists()]
ims = [shot(P + I, (-330, -950, 480), (125, 60, 135)), shot(P, (480, -850, 700), (125, 60, 110)),
       shot(ex, (-330, -1150, 560), (125, 60, 180))]
W = Image.new("RGB", (3000, 900))
for i, im in enumerate(ims):
    W.paste(im, (1000 * i, 0))
W.save(OUT / "draft.png")

# the two small-parts plates, seen from above
def plate_shot(name):
    s = pyrender.Scene(bg_color=(1, 1, 1, 1), ambient_light=(.35,) * 3)
    g = trimesh.load(OUT / name)
    for n in g.graph.nodes_geometry:
        T, k = g.graph[n]
        c = DECOR[k.split(" ")[0]]
        s.add(pyrender.Mesh.from_trimesh(g.geometry[k].copy().apply_transform(T), smooth=False,
              material=pyrender.MetallicRoughnessMaterial(baseColorFactor=(*[x ** 2.2 for x in c], 1),
                                                          metallicFactor=0, roughnessFactor=.8)))
    pose = look((128, -40, 420), (128, 128, 0))
    s.add(pyrender.PerspectiveCamera(yfov=.42, znear=50, zfar=2000), pose=pose)
    s.add(pyrender.DirectionalLight(intensity=2), pose=look((0, -100, 300), (128, 128, 0)))
    r = pyrender.OffscreenRenderer(900, 800)
    img, d = r.render(s); r.delete()
    img = img.copy(); img[d == 0] = (225, 230, 236)
    return Image.fromarray(img)


W = Image.new("RGB", (1800, 800))
for i, n in enumerate(("windows_door_plate.3mf", "red_plate.3mf")):
    W.paste(plate_shot(n), (900 * i, 0))
W.save(OUT / "small_parts.png")
