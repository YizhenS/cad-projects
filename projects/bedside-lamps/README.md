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
- **Thread ring: very hard to screw on, now stuck and won't unscrew.** Cause not settled yet (printer or design). Design check: axial play against the locking ring's thread is only about 0.15-0.2 mm per flank (against the hub about 0.25), and the radial clearance is 0.35-0.45 mm. That is tight for PLA on PLA, especially with elephant foot on the first layers. Still to ask: which part it was screwed into, where it starts binding, how it was printed. Follow-up: fit test 3 below.
- Other coupons (board frame, clicker gaps): no results recorded yet.

## Status (2026-12-26): fit test 2 ring done; magnet gauge result pending

Each piece has raised ID dots matching the table (the first print had engraved 1.2 mm dots and 2.8 mm numbers, which were unreadable; the gauge holes read top row 4.3-4.7, bottom row 4.8-5.2, left to right). A rebuild now gives raised 4 mm numbers. Rebuild: `python projects/bedside-lamps/fit_test_2.py` (skill venv) writes `build/bedside-lamps/fit_test_2_plate.3mf`: 2 objects, about 7 g, PLA 0.2 mm, no supports, no brim.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | magnet gauge 4.3-5.2 (through-holes, size engraved) | Smallest hole the magnet presses into by thumb and stays in. Drops through = too loose. Push out with a pen from below. Also caliper the magnet's diameter and thickness if you can | `magnet_d`, `magnet_t`, `magnet_fit` in `magnet_clicker.py` (pocket = chosen size) |
| 2 | ring tray 46 | **Result: fits perfectly. Keep `pocket_d = 46.0`.** Orientation: LEDs up (open end), back pads against the slotted floor. Solder the wires first, thread them down through the slots, then drop the ring in and turn it so no spoke covers a used pad | `pocket_d`, `clear` in `ring_mount.py` |

## Fit test 3 (2026-12-26): thread clearance, waiting on print

Rebuild: `python projects/bedside-lamps/fit_test_3_thread.py` (needs the local licensed `Tripod.3mf`). The pieces are slimmed so they print faster: rings hollowed to a 2 mm wall, hub slice thinner and trimmed below the ring. Thread shape, clearances and seat are unchanged.

- **Plate 3a, print first:** `build/bedside-lamps/fit_test_3a_plate.3mf`, holding ring 2 + hub slice + locking ring (16 cm3).
- **Plate 3b, only if ring 2 is too tight or too loose:** `fit_test_3b_plate.3mf`, holding rings 1 and 3 (15 cm3).

PLA 0.2 mm, no supports, no brim. In Bambu Studio set Quality → Elephant foot compensation to 0.15 mm and set the seam to Back. The LOCAL pieces come from the licensed tripod file: print them, never commit them.

`loose` = extra clearance on every flank compared with fit test 1's ring (`thread_ring(loose)` in `lamp_coupons.py`). Dots are raised, 2 mm across, on the top face (hub slice: outside wall, because its top face takes the locking ring). Measured play is shown for each ring as total axial wiggle (up + down).

| Dots | Piece | Play vs hub | Play vs locking ring |
|---|---|---|---|
| (none) | fit test 1 ring, seized | 0.48 | 0.32 |
| 1 | thread ring, loose 0.10 | 0.64 | 0.50 |
| 2 | thread ring, loose 0.20 | 0.76 | 0.68 |
| 3 | thread ring, loose 0.30 | 0.90 | 0.86 |
| 4 | hub slice (LOCAL), dots on the outside wall | | |
| 5 | locking ring (LOCAL) | | |

How to test: start with ring 2 (plate 3a). If it's stuck or too firm, print 3b and try ring 3; if it wobbles, try ring 1. Hold each ring dots up, lower its plain end into the hub slice (dots up), and screw it in clockwise until it seats; then put the locking ring on top (dots up) until it meets the hub. Never force it. For each ring, report hub and locking ring separately as smooth / firm / stuck / wobbly, and whether it comes back off by hand.

Choose the tightest ring that screws on all the way by fingers, comes off by hand, and doesn't wobble, then set `thread_ring()`'s default `loose` to it (this feeds `draft.py`'s adapter).

Still open from fit test 1: the coupon plate (`build/coupons/coupon_plate.3mf`) and the clicker plate (`build/clicker/clicker_plate.3mf`). The clicker needs the magnet fix first. Still to measure with calipers: the dimensions in Notion task 4.

Next: record results here, set the magnet pocket in `magnet_clicker.py` (this feeds `draft.py`), reprint the clicker, then print draft 1. Tasks and update log are in Notion (Personal Projects → 3D-printed bedside lamps).
