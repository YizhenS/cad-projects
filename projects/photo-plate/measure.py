# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "opencv-python-headless", "pillow", "pillow-heif"]
# ///
"""Measure items in a photo of the photo plate.

uv run measure.py photo.jpg --height 14.8       item is 14.8 mm tall as it lies there (needed: its top is closer to the camera)
uv run measure.py card.jpg --height 0.76 --calibrate 85.60x53.98     bank-card-size card -> saves the print's true scale
Writes next to the photo: *_measured.png (straightened, 10 mm grid, sizes) and *_measured.json (outlines in mm).
"""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps
import layout as L

PX = 10                           # pixels per mm in the straightened picture
CAL = Path(__file__).resolve().parent / "calibration.json"


def load(path):
    if Path(path).suffix.lower() in (".heic", ".heif"):
        import pillow_heif; pillow_heif.register_heif_opener()
    im = Image.open(path)
    f35 = im.getexif().get_ifd(0x8769).get(0xA405)
    return np.array(ImageOps.exif_transpose(im).convert("RGB")), f35


def locate(img, scale=(1., 1.)):
    """Plate corners in the photo -> homography mm to pixels, marker count, fit error in mm."""
    p = cv2.aruco.DetectorParameters(); p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    # orange is bright and the markers dark in the red channel
    found, ids, _ = cv2.aruco.ArucoDetector(L.DICT, p).detectMarkers(img[..., 0])
    ok = [(c[0], int(i)) for c, i in zip(found, np.ravel(ids) if ids is not None else []) if i < len(L.CENTERS)]
    if len(ok) < 4: raise SystemExit(f"only {len(ok)} markers found; at least 4 must be visible and sharp")
    mm = np.concatenate([L.corners(i) for _, i in ok]) * scale; px = np.concatenate([c for c, _ in ok]).astype(float)
    Hm, good = cv2.findHomography(mm, px, cv2.RANSAC, 4.)
    back = cv2.perspectiveTransform(px[None], np.linalg.inv(Hm))[0]
    err = np.linalg.norm(back - mm, axis=1)[good.ravel() > 0]
    spread = np.ptp(mm, axis=0)
    if min(spread) < 100: print("WARNING: the visible markers are all on one side; sizes will be less exact")
    return Hm, len(ok), float(np.sqrt((err ** 2).mean()))


def raise_plane(Hm, shape, f35, h):
    """Same mapping for a plane h mm above the plate; also camera position (mm)."""
    hh, w = shape[:2]; f = f35 / 43.267 * np.hypot(w, hh)
    K = np.array([[f, 0, w / 2], [0, f, hh / 2], [0, 0, 1.]])
    A = np.linalg.inv(K) @ Hm; s = 2 / (np.linalg.norm(A[:, 0]) + np.linalg.norm(A[:, 1])); A *= s
    if A[2, 2] < 0: A, s = -A, -s
    r3 = np.cross(A[:, 0], A[:, 1]); r3 /= np.linalg.norm(r3)
    U, _, Vt = np.linalg.svd(np.c_[A[:, 0], A[:, 1], r3]); cam = -(U @ Vt).T @ A[:, 2]
    Hh = Hm.copy(); Hh[:, 2] += h * (K @ r3) / s
    return Hh, cam


def straighten(img, Hh):
    """Field, seen exactly from above. Pixel (0, 0) is the field's top left corner."""
    n = (int(L.FIELD[0] * PX), int(L.FIELD[1] * PX))
    S = np.array([[1 / PX, 0, -L.FIELD[0] / 2 + .5 / PX], [0, -1 / PX, L.FIELD[1] / 2 - .5 / PX], [0, 0, 1]])
    return cv2.warpPerspective(img, Hh @ S, n, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def item_mask(flat, px_mm=7.):          # px_mm: how sharp the photo was, pixels per mm
    """Item = anything whose colour isn't the plate's orange. Brightness is ignored, so shadows don't count."""
    a = cv2.GaussianBlur(flat, (0, 0), 1.5).astype(np.float32) + 8
    c = a / a.sum(2, keepdims=True)
    rim = np.concatenate([c[:15].reshape(-1, 3), c[-15:].reshape(-1, 3), c[:, :15].reshape(-1, 3), c[:, -15:].reshape(-1, 3)])
    bg = np.median(rim, axis=0)
    d = np.linalg.norm(c - bg, axis=2) / np.linalg.norm(bg - 1 / 3)
    m = cv2.morphologyEx((d > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    # that finds the item; now put the edge halfway between the item's and the plate's colour right there. The second
    # pass looks much closer to the edge, because the item's shadow darkens the plate toward it
    img = cv2.GaussianBlur(flat, (0, 0), 1).astype(np.float32)
    for gap, reach in ((12, 10), (max(5, round(3 * PX / px_mm)), 4)):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * gap + 1, 2 * gap + 1))
        inner, outer = cv2.erode(m, k), 1 - cv2.dilate(m, k)

        def near(sel):
            w = cv2.GaussianBlur(sel.astype(np.float32), (0, 0), reach)
            return cv2.GaussianBlur(img * sel[..., None], (0, 0), reach) / np.maximum(w, 1e-6)[..., None], w > 1e-3
        (F, okf), (G, okg) = near(inner), near(outer)
        mix = ((img - G) * (F - G)).sum(2) / np.maximum(((F - G) ** 2).sum(2), 1)
        band = (inner == 0) & (outer == 0) & okf & okg
        m[band] = mix[band] > .5
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    soft = m.astype(np.float32); soft[band] = np.clip(mix[band], -.2, 1.2)
    return m, soft


def fine(c, soft):
    """Pixel outline -> outline where the colour is exactly halfway, lightly smoothed (0.5 mm) against noise."""
    gx, gy = cv2.Sobel(soft, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(soft, cv2.CV_32F, 0, 1, scale=1 / 8)
    x, y = c[:, 0, 0], c[:, 0, 1]; g = np.c_[gx[y, x], gy[y, x]]
    p = c[:, 0].astype(float) + np.clip((.5 - soft[y, x])[:, None] * g / np.maximum((g ** 2).sum(1, keepdims=True), 1e-3), -1.5, 1.5)
    n = min(3 * PX // 2, len(p) // 2 - 1); w = np.exp(-.5 * (np.arange(-n, n + 1) / (PX / 2)) ** 2); w /= w.sum()
    q = np.concatenate([p[-n:], p, p[:n]])
    return np.c_[np.convolve(q[:, 0], w, "valid"), np.convolve(q[:, 1], w, "valid")].astype(np.float32)[:, None]


def measure(path, height=0., f35=None, scale=(1., 1.), min_area=20.):
    img, exif = load(path)
    Hm, n, err = locate(img, scale)
    f = f35 or exif
    if not f: f = 26.; print("WARNING: no focal length in the photo, assuming a phone's main camera (26 mm); give --f35")
    Hh, cam = raise_plane(Hm, img.shape, float(f), height)
    flat = straighten(img, Hh); px_mm = np.sqrt(abs(np.linalg.det(Hh)) / abs(Hh[2, 2]) ** 3); mask, soft = item_mask(flat, px_mm)
    items = []
    cs, tree = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    xy = lambda c: np.c_[(c[:, 0, 0] + .5) / PX - L.FIELD[0] / 2, L.FIELD[1] / 2 - (c[:, 0, 1] + .5) / PX]
    for k, c in enumerate(cs):
        if tree[0][k][3] >= 0 or cv2.contourArea(c) / PX ** 2 < min_area: continue
        s = fine(c, soft); (cx, cy), wh, ang = cv2.minAreaRect(s)
        a, b = sorted((v / PX for v in wh), reverse=True)
        x, y, w, h = cv2.boundingRect(c)
        holes = [q for j, q in enumerate(cs) if tree[0][j][3] == k and cv2.contourArea(q) / PX ** 2 > 3]
        items.append(dict(length=round(a, 2), width=round(b, 2), along_x=round(float(np.ptp(s[:, 0, 0])) / PX, 2), along_y=round(float(np.ptp(s[:, 0, 1])) / PX, 2),
                          cut_off=bool(x == 0 or y == 0 or x + w == mask.shape[1] or y + h == mask.shape[0]),
                          center=xy(np.array([[[cx, cy]]]))[0].round(2).tolist(),
                          holes=[[round(v / PX, 2) for v in cv2.minAreaRect(fine(q, soft))[1]] for q in holes],
                          outline=xy(cv2.approxPolyDP(s, .5, True)).round(2).tolist(), _c=c))
    items.sort(key=lambda i: -i["length"])
    return dict(markers=n, photo_px_per_mm=round(float(px_mm), 1), fit_error_mm=round(err, 3), camera_mm=cam.round(0).tolist(), height=height, items=items), flat


def draw(res, flat):
    o = flat.copy(); fx, fy = L.FIELD[0] / 2, L.FIELD[1] / 2
    for v in range(-90, 91, 10):
        p = int((v + fx) * PX); cv2.line(o, (p, 0), (p, o.shape[0]), (255, 255, 255) if v else (0, 255, 255), 1)
        cv2.putText(o, str(v), (p + 4, o.shape[0] - 8), 0, .7, (0, 0, 0), 2)
        if abs(v) <= 70:
            p = int((fy - v) * PX); cv2.line(o, (0, p), (o.shape[1], p), (255, 255, 255) if v else (0, 255, 255), 1)
            cv2.putText(o, str(v), (4, p - 4), 0, .7, (0, 0, 0), 2)
    for i in res["items"]:
        cv2.drawContours(o, [i["_c"]], -1, (0, 220, 0), 3)
        cv2.polylines(o, [cv2.boxPoints(cv2.minAreaRect(i["_c"])).astype(int)], True, (0, 90, 255), 2)
        x, y, w, h = cv2.boundingRect(i["_c"]); s = f'{i["length"]:.1f} x {i["width"]:.1f} mm'
        at = (max(5, min(x, o.shape[1] - 430)), y - 15 if y > 60 else min(y + h + 45, o.shape[0] - 40))
        for col, t in (((255, 255, 255), 9), ((0, 0, 0), 3)): cv2.putText(o, s, at, 0, 1.4, col, t)
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("photo", type=Path); ap.add_argument("--height", type=float, default=0., help="item height above the plate, mm")
    ap.add_argument("--f35", type=float, help="focal length, 35 mm equivalent; normally read from the photo")
    ap.add_argument("--calibrate", help="true size of the one item in the photo, e.g. 85.60x53.98")
    q = ap.parse_args()
    cal = json.loads(CAL.read_text())["scale"] if CAL.exists() and not q.calibrate else (1., 1.)
    res, flat = measure(q.photo, q.height, q.f35, cal)
    print(f'{res["markers"]} of {len(L.CENTERS)} markers, fit error {res["fit_error_mm"]} mm, camera at {res["camera_mm"]} mm' + ("" if CAL.exists() or q.calibrate else ", not calibrated yet"))
    if np.hypot(*res["camera_mm"][:2]) > .2 * res["camera_mm"][2]: print("WARNING: photo taken at an angle; the item's sides may count as part of it. Hold the phone level, right above it")
    if res["photo_px_per_mm"] < 5: print(f'NOTE: only {res["photo_px_per_mm"]} photo pixels per mm; use the full-size photo or go closer for better than 0.3 mm')
    if not q.height: print("NOTE: --height not given; anything thicker than paper reads too big")
    for i in res["items"]:
        print(f'  {i["length"]:.2f} x {i["width"]:.2f} mm, center {i["center"]}' + (f', holes {i["holes"]}' if i["holes"] else "") + (" CUT OFF at the edge of the field" if i["cut_off"] else ""))
    if q.calibrate:
        assert len(res["items"]) == 1, "calibrate with exactly one item on the plate"
        a, b = sorted(map(float, q.calibrate.lower().split("x")), reverse=True); i = res["items"][0]
        k = [a / i["length"], b / i["width"]]; print("true / measured:", np.round(k, 4))
        assert all(abs(v - 1) < .02 for v in k) and abs(k[0] - k[1]) < .008, "more than 2% off or uneven; retake the photo"
        s = float(a * k[0] + b * k[1]) / (a + b); CAL.write_text(json.dumps({"scale": [s, s]})); print("saved scale", round(s, 5))
    out = q.photo.with_name(q.photo.stem + "_measured.png"); cv2.imwrite(str(out), cv2.cvtColor(draw(res, flat), cv2.COLOR_RGB2BGR))
    for i in res["items"]: del i["_c"]
    out.with_suffix(".json").write_text(json.dumps(res, indent=1)); print(out)
