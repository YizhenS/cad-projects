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

## Status (2026-12-26): waiting on fit-test print

Run `python projects/apple-watch-housing/case.py` (skill venv) to rebuild
everything into `build/apple-watch-housing/`. To print now:
`fit_test_plate.3mf`, one plate, 7 objects, about 10 g. PLA, 0.2 mm layers,
brim on "fit 2 side wall" only (14.8 mm tall).

| Piece on the plate | What to check | Parameter to change |
|---|---|---|
| fit 1 frame (screen end, 4 mm) | Watch drops in without forcing, no rattle; screen lip covers the bezel but not the display; crown notch lines up | `clr`, `window_r`, `crown_off` |
| fit 2 side wall + presser | Presser slides freely, nub lands on the side button, crown clears the slot | `side_zc`, `pr_clr`, `button_from/to` |
| fit 2 ring slice + trims 0/1/2 | Which labelled trim presses in snug without cracking (0 = 0.0, 1 = 0.1, 2 = 0.2 mm interference) | `ring_fit` |

Also measure: crown/button centre height above the case back (assumed 5.3 mm).

## Next steps after the fit test

1. Put the results in the table above and adjust the parameters.
2. Print the real parts: tray + back plate (main colour), presser + trim
   ring (accent). One Bambu plate with the accent parts assigned to the
   second filament.
3. Final pass: edge rounding, record final fit here.

`watch_housing_v8.step` (downloaded gear-driven housing for a Series 8 41 mm,
used for research only) stays local: license unknown, not committed.
