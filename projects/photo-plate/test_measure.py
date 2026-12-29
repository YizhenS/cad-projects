# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "opencv-python-headless", "pillow", "pillow-heif", "manifold3d", "trimesh", "shapely", "scipy", "networkx"]
# ///
"""Simulated phone photos of the plate (pattern taken from the exported print files) with items of known size.
Run: uv run test_measure.py   (after plate.py)"""
import tempfile
from pathlib import Path
import cv2
import numpy as np
import trimesh
from PIL import Image
import layout as L
import measure as M

B = Path(__file__).resolve().parents[2] / "build/photo-plate"
S = 10                                                               # texture pixels per mm


def texture():
    m = trimesh.load(B / "markers.stl"); f = m.triangles[np.abs(m.triangles_center[:, 2]) < 1e-6][:, :, :2]
    t = np.full((int(L.H * S), int(L.W * S), 3), (236, 118, 48), np.uint8)
    q = f * [-1, 1]                                                   # turn the finished print face up
    for tri in q: cv2.fillPoly(t, [np.round(np.c_[(tri[:, 0] + L.W / 2) * S - .5, (L.H / 2 - tri[:, 1]) * S - .5]).astype(int)], (28, 27, 30))
    return t


def shape(l, w, r, ang, c):
    p = np.concatenate([[(sx * (l / 2 - r) + r * np.cos(a), sy * (w / 2 - r) + r * np.sin(a)) for a in np.linspace(q, q + np.pi / 2, 24)]
                        for sx, sy, q in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))])
    a = np.radians(ang); return p @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + c


def photo(tex, items, cam, tilt, f35=26., size=(4032, 3024), seed=0):
    w, h = size; f = f35 / 43.267 * np.hypot(w, h); K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.]])
    R = cv2.Rodrigues(np.radians(np.array([tilt[0], tilt[1], 0.])))[0] @ cv2.Rodrigues(np.radians(np.array([0, 0, tilt[2]])))[0] @ np.diag([1., -1, -1]); t = -R @ np.array(cam, float)
    H0 = K @ np.c_[R[:, 0], R[:, 1], t]
    A = np.array([[1 / S, 0, -L.W / 2 + .5 / S], [0, -1 / S, L.H / 2 - .5 / S], [0, 0, 1]])
    big = cv2.warpPerspective(tex, H0 @ A, size, flags=cv2.INTER_AREA, borderValue=(95, 80, 70)).astype(np.float32)
    Q = 40                                                            # items drawn at 40 px/mm on their own plane, then projected: edges true to ~0.01 mm
    BQ = np.array([[1 / Q, 0, -L.FIELD[0] / 2 + .5 / Q], [0, -1 / Q, L.FIELD[1] / 2 - .5 / Q], [0, 0, 1]])

    def cover(o, z):
        m = np.zeros((int(L.FIELD[1] * Q), int(L.FIELD[0] * Q)), np.uint8)
        cv2.fillPoly(m, [np.round(np.c_[(o[:, 0] + L.FIELD[0] / 2) * Q - .5, (L.FIELD[1] / 2 - o[:, 1]) * Q - .5]).astype(int)], 255)
        assert abs((m > 0).sum() / Q ** 2 / cv2.contourArea(o.astype(np.float32)) - 1) < .003
        Hz = K @ np.c_[R[:, 0], R[:, 1], R[:, 2] * z + t] @ BQ
        return cv2.warpPerspective(cv2.GaussianBlur(m, (0, 0), 2), Hz, size, flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    for o, ht, col in items:
        sh = cover(o + [min(ht * .7 + 3, 9), -ht * .3 - 2], 0)[..., 0]     # soft shadow
        big *= (1 - .5 * cv2.GaussianBlur(sh, (0, 0), 25))[..., None]
        top = cover(o, ht); every = np.maximum.reduce([top] + [cover(o, z) for z in np.arange(0, ht, 1.5)])     # stacked slices make the sides
        big = big * (1 - every) + (top + .75 * (every - top)) * np.array(col, np.float32)
    big *= np.linspace(.75, 1.05, w)[None, :, None]                   # uneven light
    big = cv2.GaussianBlur(big, (0, 0), 1.2) + np.random.default_rng(seed).normal(0, 5, big.shape)
    return np.clip(big, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    tex = texture()
    phone = lambda c=(0, 0), a=4: shape(163.4, 78.1, 12, a, c)
    cases = {                                                         # name: items (l, w, h, colour, center, angle), camera, tilt, size
        "black phone": ([(163.4, 78.1, 14.8, (25, 25, 28))], (4, -6, 420), (.5, -.6, 1), (4032, 3024)),
        "white phone": ([(163.4, 78.1, 14.8, (235, 235, 232))], (-10, 8, 480), (-1, 1, 3), (4032, 3024)),
        "gray key": ([(76., 37., 15., (120, 120, 125))], (0, 0, 420), (.5, .5, 90), (4032, 3024)),
        "blue box": ([(60., 40., 25., (60, 110, 190))], (5, 5, 500), (0, 1, 2), (4032, 3024)),
        "card": ([(85.6, 53.98, .76, (240, 240, 240))], (10, 0, 450), (2, -2, 5), (4032, 3024)),
        "small photo": ([(163.4, 78.1, 14.8, (25, 25, 28))], (4, -6, 420), (.5, -.6, 1), (1600, 1200)),
        "tilted 6 deg": ([(163.4, 78.1, 14.8, (25, 25, 28))], (0, -45, 420), (-6, 0, 2), (4032, 3024)),
        "at 30 deg": ([(76., 37., 15., (30, 30, 30))], (0, 0, 420), (.5, .5, 30), (4032, 3024)),
        "close, 30 cm": ([(76., 37., 15., (30, 30, 30))], (0, 0, 300), (.5, .5, 0), (4032, 3024)),
    }
    tmp = Path(tempfile.mkdtemp())
    def one(c):
        n, (its, cam, tilt, size) = c
        items = [(shape(l, w, min(12, w / 5) if h > 1 else 3.2, 4, (0, 0)), h, col) for l, w, h, col in its]
        img = photo(tex, items, cam, tilt, size=size)
        p = tmp / f"{n.replace(' ', '_')}.jpg"; ex = Image.Exif(); ex.get_ifd(0x8769)[0xA405] = 26
        Image.fromarray(img).save(p, quality=88, exif=ex)
        res, flat = M.measure(p, its[0][2])
        i = res["items"][0] if res["items"] else dict(length=0, width=0)
        e = (i["length"] - its[0][0], i["width"] - its[0][1]); lim = {'tilted 6 deg': .4, 'small photo': .25}.get(n, .15); good = max(map(abs, e)) < lim and len(res["items"]) == 1
        print("ok  " if good else "FAIL", n, f'read {i["length"]} x {i["width"]}, off by {e[0]:+.2f} / {e[1]:+.2f} mm | markers {res["markers"]}, fit {res["fit_error_mm"]} mm, camera {res["camera_mm"]}')
        if n in ("black phone",):
            cv2.imwrite(str(B / "demo_photo.jpg"), img[..., ::-1]); cv2.imwrite(str(B / "demo_measured.png"), M.draw(res, flat)[..., ::-1])
        return good
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: raise SystemExit(sum(not g for g in ex.map(one, cases.items())))
