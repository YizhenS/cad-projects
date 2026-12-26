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

## Fit test 1 results (2026-12-26)

- **Magnet pockets: too small, magnets would not go in at all.** The pockets were 4.2 mm (assumed 4.0 mm magnet + 0.2), and the magnets were never measured. `magnet_fit` in `lib/fit_tests/magnet_clicker.py` still needs fixing.
- **NeoRing-16 tray: too small.** The pocket was 45.3 mm (44.5 published OD + 0.4 per side), but the ring has a small notch/tab on its outer edge that takes it past 45 mm. The pocket is now set to a generous 46.0 mm (`pocket_d` in `lib/fit_tests/ring_mount.py`). Draft 1 only uses the ring's inner hole, so it is unaffected.
- Other coupons (thread, board frame, clicker gaps): no results recorded yet.

## Status (2026-12-26): waiting on fit test 2

Rebuild: `python projects/bedside-lamps/fit_test_2.py` (skill venv) writes `build/bedside-lamps/fit_test_2_plate.3mf`: 2 objects, about 7 g, PLA 0.2 mm, no supports, no brim.

| Piece | What to check | Parameter it changes |
|---|---|---|
| magnet gauge 4.3-5.2 (through-holes, size engraved) | Smallest hole the magnet presses into by thumb and stays in. Drops through = too loose. Push out with a pen from below. Also caliper the magnet's diameter and thickness if you can | `magnet_d`, `magnet_t`, `magnet_fit` in `magnet_clicker.py` (pocket = chosen size) |
| ring tray 46 | Ring drops in, notch included, without forcing; inner post doesn't bind | `pocket_d`, `clear` in `ring_mount.py` |

Still open from fit test 1: the coupon plate (`build/coupons/coupon_plate.3mf`) and the clicker plate (`build/clicker/clicker_plate.3mf`). The clicker needs the magnet fix first. Still to measure with calipers: the dimensions in Notion task 4.

Next: record results here, set the magnet pocket in `magnet_clicker.py` (this feeds `draft.py`), reprint the clicker, then print draft 1. Tasks and update log are in Notion (Personal Projects → 3D-printed bedside lamps).
