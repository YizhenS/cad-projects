# Apple Watch housing

Pocket music-player case for an Apple Watch Series 7, 45 mm (Apple Music +
AirPods at the gym). iPod-style: screen window on top, finger ring and
lanyard slot below. Model: `case.py` (CadQuery), outputs in
`build/apple-watch-housing/`.

Parts: `tray` (main colour), `back_plate` (main), `presser` (accent),
`trim_ring` (accent). The watch sits rotated 180 degrees, crown on the left:
set watchOS Settings > General > Orientation > Digital Crown: Left.

## Key dimensions

| Item | Value | Source |
|---|---|---|
| Watch enclosure | 45.08 x 38.22 mm | Apple dimensional drawing, Series 7 45 mm |
| Thickness at band / to dome top | 10.65 / 13.14 mm | Apple drawing; calipers 10.5-10.7 / 13.1 |
| Crown | 9.5 mm dia, 8.63 mm from mid-height | Apple drawing |
| Side button | 1.47-12.47 mm from mid-height | Apple drawing |
| Sensor dome | 26.6 mm dia | Apple drawing |
| Crown/button height above case back | 5.3 mm | Estimate, to measure |
| Case | 44 x 92 x 14.8 mm | `case.py` |
| Pocket clearance | 0.3 mm per side | `case.py` |

## Status

- Fit test 1: `fit_test_frame.stl` (screen end, 4 mm) printed to check the
  pocket, screen lip and crown notch. Result: pending.

`watch_housing_v8.step` (downloaded gear-driven housing for a Series 8 41 mm,
used for research only) stays local: license unknown, not committed.
