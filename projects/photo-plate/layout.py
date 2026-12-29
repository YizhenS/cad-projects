"""Photo plate: where everything on the face is (mm, seen from above, origin in the middle, +X right, +Y up)."""
import cv2
import numpy as np

W, H, T = 240.0, 200.0, 3.0       # outside; leaves room for the prime tower on the P2S bed
FIELD = (184.0, 144.0)            # clear area for the item
MARK = 18.0                       # marker side, 6 x 6 squares of 3 mm
DICT = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
CENTERS = [(x, y) for y in (86, -86) for x in (-106, -53, 0, 53, 106)] + [(x, y) for x in (-106, 106) for y in (29, -29)]


def corners(i):
    """Corners in the order OpenCV reports them: top left, top right, bottom right, bottom left."""
    (x, y), r = CENTERS[i], MARK / 2
    return np.array([(x - r, y + r), (x + r, y + r), (x + r, y - r), (x - r, y - r)], float)


def cells(i):
    """Black squares of marker i as (x0, y0, x1, y1)."""
    img, c = cv2.aruco.generateImageMarker(DICT, i, 6), MARK / 6
    x, y = corners(i)[0]
    return [(x + k * c, y - (j + 1) * c, x + (k + 1) * c, y - j * c) for j, k in np.argwhere(img < 128)]
