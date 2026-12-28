"""Console opening around the top, measured in the car on 2026-12-28 with fit_gauge_onepiece.stl in place.

Shifter side: trim lip traced from 11 photos, scaled by the gauge in each photo (0.1-0.35 mm spread between photos).
The lip is within ~5 mm of the plate height and nothing overhangs it, so the top still drops in from above.
The ruler stopped 2-3 mm short of the lip, so `ruler_stop` is taken off it. Replaces the LiDAR outline there.
Sides and armrest edge: kept as on the gauge (user: good enough, keep the width).
Frame: +X dash, +Y driver side (same as model.py).
"""
import numpy as np
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box
from fit_gauge import scan

lip = [(107.3, -46), (109.8, -30), (112.2, -14), (114.4, 2), (116.7, 18), (118.2, 30), (119.1, 38),
       (119.1, 42), (118.1, 46), (116.4, 50), (114.1, 54), (111.8, 58), (109.5, 62), (104.8, 70),
       (99.8, 78), (95.0, 86), (92.9, 90), (91.8, 94), (91.1, 98), (90.1, 106)]                         # (x, y) mm, passenger to driver
ruler_stop, front_gap = 3.0, 3.0  # mm
side_inset, rear_x = 5.0, -108.0  # as printed on the gauge
passenger_extra = 3.0             # passenger edge moved out past the gauge, for the wider phone slot (car test 2026-12-28)
front_r = 6.0                     # corner rounding
# room from the gauge's edge to the wall at each point, read from the photos (mm); 5 and 1 front / side
gaps = {1: (18, 16), 2: 22, 3: 30, 4: 19, 5: (19, 12), 6: 10, 7: 11, 8: 13, 11: 10, 12: 11, 13: 14}

scan_in = Polygon(scan).buffer(-side_inset, join_style=2)
gauge = scan_in.intersection(box(rear_x, -200, 200, 200))


def side(x0, x1, s):              # straight continuation of the gauge's side edge toward the dash
    e = lambda x: gauge.intersection(box(x - .01, -200, x + .01, 200)).bounds[3 if s > 0 else 1]
    a, b = e(x0), e(x1)
    return (150.0, b + (b - a) / (x1 - x0) * (150 - x1))


front = LineString([(lip[0][0], -90)] + lip + [(lip[-1][0], 150)]).buffer(ruler_stop + front_gap)
sides = Polygon([(0, gauge.intersection(box(-.01, -200, .01, 200)).bounds[1]), side(0, 80, -1), side(30, 60, 1),
                 (0, gauge.intersection(box(-.01, -200, .01, 200)).bounds[3])])
body = gauge.union(sides)
body = body.union(translate(body, 0, -passenger_extra)).difference(front.union(box(140, -200, 200, 200)))
body = max(getattr(body, "geoms", [body]), key=lambda p: p.area)
top = body.buffer(-front_r).buffer(front_r, 32).buffer(front_r, 32).buffer(-front_r)
