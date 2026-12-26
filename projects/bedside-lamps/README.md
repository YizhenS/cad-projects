# Bedside lamps

Modified JANBERRY DESIGN "Table Lamp - with Tripod" (MakerWorld) for 2 lamps.

Fit requirements:
- Top plate: MX-style switch, 14 mm square cutout, ~1.5 mm plate thickness at the clips
- Ring mount under the shade: Adafruit NeoRing-16 RGBW (measure OD/ID/thickness)
- Base: Inland ESP32 dev board (Type-C) cradle with USB-C access
- Wire path from top to base; cable exit with strain relief

## Measured dimensions

_TODO: fill in from calipers (Notion task 4)._

## Draft 1 (not printed yet)

`draft.py` builds every part we print ourselves into `build/draft/draft_plate.3mf`: adapter, LED base, tower, tower door, clicker body, button, top cap. The ESP32 stands upright inside the tower with its USB-C port down; the cable comes up through the tripod. About 240 mm tall.

- Needs the unmodified JANBERRY "Table Lamp - with Tripod" parts from MakerWorld: tripod with cable management, locking ring, shade. Standard Digital File License: keep those files local, never commit them.
- Screws (M3, self-tapping): 3x 10 mm, 2x 8 mm, 1x 6 mm.
- Assumes ESP32 board 25.6 x 55.8 x 13 mm, 4x2 mm magnets, Hex Big shade, lightest click (2.2 mm gap).
- Waiting on fit tests: `lib/fit_tests/lamp_coupons.py` and `lib/fit_tests/magnet_clicker.py`.

## Status (2026-12-26): waiting on fit-test prints

Rebuild with the skill venv: `python lib/fit_tests/lamp_coupons.py`, `python lib/fit_tests/magnet_clicker.py`, `python projects/bedside-lamps/draft.py` (outputs in `build/`). To print now:

| Plate | What to check | Feeds into |
|---|---|---|
| `build/coupons/coupon_plate.3mf` | Thread screws in, ESP32 drops into the outline, MX switch clips in, magnets press into their pockets, LED ring fits | Clearances in `draft.py` |
| `build/clicker/clicker_plate.3mf` | Which of the 3 magnet gaps gives the click you like | Clicker gap in `draft.py` (now 2.2 mm) |

Also still to measure with calipers: the dimensions in Notion task 4 (only 1 of 15 done).

Next: record results here, update `draft.py`, print draft 1. Tasks and update log are in Notion (Personal Projects → 3D-printed bedside lamps).
