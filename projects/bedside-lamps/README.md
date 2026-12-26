# Bedside lamps

Modified JANBERRY DESIGN "Table Lamp - with Tripod" (MakerWorld) for 2 lamps.

**Status (2026-12-26): paused.** Clicker plate printed, two problems, click not judged yet: see "Clicker reprint" below. Pick up at "Resume here" there.

Fit requirements:
- Top plate: MX-style switch, 14 mm square cutout, ~1.5 mm plate thickness at the clips
- Ring mount under the shade: Adafruit NeoRing-16 RGBW (measure OD/ID/thickness)
- Base: Inland ESP32 dev board (Type-C) cradle with USB-C access
- Wire path from top to base; cable exit with strain relief

## Measured dimensions

Notion task 4 (Component dimensions) is the master list; settled values:

| Item | Value | Source |
|---|---|---|
| ESP32 board width | 25.6 | calipers |
| ESP32 total height (pin tips to tallest part) | 13.3 | calipers, 2026-12-26 |
| ESP32 board length (PCB, without the USB-C shell) | 54.5 | calipers, 2026-12-26 |
| ESP32 mounting holes | 4, one at each corner, none in the middle. Diameter and spacing not measured; not needed while `draft.py` grips the board by its ends | user, 2026-12-26 |
| ESP32 header pins | 38-pin board: 19 per side, rows 22.86 apart, each row 48.3 long (about 3.1 from each end) | user count, 2026-12-26 |
| 1000 uF capacitor | 10 dia x 16.9 (36 with leads, bendable). Lies on its side in the hollow adapter under the LED ring, 13 mm off-centre; leads up through the LED base slots to the ring's power pads | calipers, 2026-12-26 (stand-in checked in `draft.py`) |
| USB-C cable | 5.0 design value (Apple cables about 4-4.5) | design choice |
| USB-C plug overmold | 12.35 x 6.5 (spec maximum) | USB-C spec |
| ESP32 USB-C socket | sticks out 2 mm past the short edge, centred; top level with the other components | user, 2026-12-26 (modelled in `draft.py`) |
| NeoRing-16 pocket | 46.0 (ring OD > 45 with an edge notch) | fit test 2 |
| NeoRing-16 ID / thickness | 31.75 / 3.2 | published / calipers |
| NeoRing-16 solder pads | on the back, 0.6 from the outer edge | user |
| Magnet pocket | 4.3, but magnets fall out: needs glue (4.2 is too tight) | fit test 2 gauge, clicker print |
| Thread clearance | `THREAD_LOOSE = 0.20` | fit test 3 |

Still to measure: ESP32 corner hole diameter and spacing (optional), switch heights and body width (the clicker print checks the switch too).

## Draft 1 (not printed yet)

`draft.py` builds every part we print ourselves into `build/draft/draft_plate.3mf`: adapter, LED base, tower, tower door, clicker body, button, top cap. The ESP32 stands upright inside the tower with its USB-C port down; the cable comes up through the tripod. About 240 mm tall.

- Needs the unmodified JANBERRY "Table Lamp - with Tripod" parts from MakerWorld: tripod with cable management, locking ring, shade. Standard Digital File License: keep those files local, never commit them.
- Screws (M3, self-tapping): 3x 10 mm, 2x 8 mm, 1x 6 mm.
- Assumes ESP32 board 25.6 x 55.8 x 13 mm, 4x2 mm magnets, Hex Big shade, lightest click (2.2 mm gap).
- Waiting on fit tests: `lib/fit_tests/lamp_coupons.py` and `lib/fit_tests/magnet_clicker.py`.

## Fit test 1 results (2026-12-26)

- **Magnet pockets: too small, magnets would not go in at all.** The pockets were 4.2 mm (assumed 4.0 mm magnet + 0.2), and the magnets were never measured. Fixed: `magnet_fit = 0.3` (4.3 pocket) after fit test 2.
- **NeoRing-16 tray: too small.** The pocket was 45.3 mm (44.5 published OD + 0.4 per side), but the ring has a small notch/tab on its outer edge that takes it past 45 mm. The pocket is now set to a generous 46.0 mm (`pocket_d` in `lib/fit_tests/ring_mount.py`). Draft 1 only uses the ring's inner hole, so it is unaffected.
- **Thread ring: very hard to screw on, now stuck and won't unscrew.** Cause not settled yet (printer or design). Design check: axial play against the locking ring's thread is only about 0.15-0.2 mm per flank (against the hub about 0.25), and the radial clearance is 0.35-0.45 mm. That is tight for PLA on PLA, especially with elephant foot on the first layers. Still to ask: which part it was screwed into, where it starts binding, how it was printed. Follow-up: fit test 3 below.
- Other coupons (board frame, clicker gaps): no results recorded yet.

## Status (2026-12-26): fit test 2 done

Each piece has raised ID dots matching the table (the first print had engraved 1.2 mm dots and 2.8 mm numbers, which were unreadable; the gauge holes read top row 4.3-4.7, bottom row 4.8-5.2, left to right). A rebuild now gives raised 4 mm numbers. Rebuild: `python projects/bedside-lamps/fit_test_2.py` (skill venv) writes `build/bedside-lamps/fit_test_2_plate.3mf`: 2 objects, about 7 g, PLA 0.2 mm, no supports, no brim.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | magnet gauge 4.3-5.2 (through-holes, size engraved) | **Result: magnet fits the 4.3 hole. Set `magnet_fit = 0.3` (4.3 pocket).** Smallest hole the magnet presses into by thumb and stays in. Drops through = too loose. Push out with a pen from below. Also caliper the magnet's diameter and thickness if you can | `magnet_d`, `magnet_t`, `magnet_fit` in `magnet_clicker.py` (pocket = chosen size) |
| 2 | ring tray 46 | **Result: fits perfectly. Keep `pocket_d = 46.0`.** Orientation: LEDs up (open end), back pads against the slotted floor. Solder the wires first, thread them down through the slots, then drop the ring in and turn it so no spoke covers a used pad | `pocket_d`, `clear` in `ring_mount.py` |

## Fit test 3 (2026-12-26): thread clearance, done

**Result: ring 2 (loose 0.20) works** in the hub slice and with the locking ring. Plate 3b is not needed. `THREAD_LOOSE = 0.20` in `lamp_coupons.py` is now the default, so `draft.py`'s adapter uses it.
Print quality: heavy stringing across the ring centres; it doesn't affect fit. Next time: dry the filament, nozzle 5-10 °C cooler, Process → Others → Avoid crossing walls, retraction +0.2 mm if needed. Clean strings out of the thread grooves before testing.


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

(Done: ring 2.) Choose the tightest ring that screws on all the way by fingers, comes off by hand, and doesn't wobble, then set `thread_ring()`'s default `loose` to it (this feeds `draft.py`'s adapter).

## Clicker reprint (2026-12-26): printed, not working yet

**Results**

| Piece | Reported | Status |
|---|---|---|
| Caps 1-3 into body 4 | Too tight ("switch (1-3) into body (4)", taken to mean the caps; not confirmed it wasn't the MX switch) | **Open.** Designed to drop in loosely (0.5 mm per side at the flange, 0.4 at the keys). Suggested, no answer yet: flange side down, line up the 3 notches with the ribs, clean off strings, scrape any first-layer lip, try without the MX switch |
| Magnets in the 4.3 pockets | Keep falling out | 4.2 was too tight, so keep 4.3 and use a small drop of superglue. **Gluing not confirmed done** |
| MX switch clip-in, lid, foot, click feel, noise, spring-back | Nothing reported | Not tested |

**Resume here**

1. Find out what is tight: caps or MX switch, all three caps or one, at the ribs or all the way round. If still tight after the checks above, raise `key_clear` (ribs) or `flange_clear` (all round), or fix the `mx_switch` cutout, and reprint only the affected pieces.
2. Once a cap slides freely, glue the magnets. Lid: 3, flush, same side out. Let a loose magnet snap onto a lid magnet, mark the side facing away from the lid, and glue it into the cap marked side down, right to the bottom (it sits below the surface; that gap sets the click). Dry with cap and lid apart. All three caps need 12 magnets; the lid plus the 3-dot cap need 6.
3. Judge the click: centre, edge (tilt or stick), one finger (does it slide), noise, springs back every time. Set `cap_choice` in `draft.py`.

**Print and guide**

Magnet pockets are now 4.3 mm (from the gauge). Rebuild: `python lib/fit_tests/magnet_clicker.py` writes `build/clicker/clicker_plate.3mf`: 6 objects, PLA 0.2 mm, no supports. The raised ID dots are on the cap buttons and on the outside walls of the body, lid and foot.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | cap, gap 1.2 (firm) | Which cap's click you like best: firm vs light, and it springs back every time | `gaps`; `cap_choice` in `draft.py` (now 2.2) |
| 2 | cap, gap 1.6 | same | same |
| 3 | cap, gap 2.2 (light) | same | same |
| 4 | body | MX switch clips in; cap slides freely, doesn't rotate (keys) | `mx_switch` cutout, `flange_clear`, `key_clear` |
| 5 | lid | Magnets press in and stay; lid pushes onto the body and holds (crush ribs) | `magnet_fit`, `crush` |
| 6 | foot | Pushes onto the body; wire notch big enough | `foot_clear`, `wire_w` |

Assemble: switch into the body, 3 magnets into each cap and 3 into the lid (check polarity: lid and cap magnets must attract), cap into the body, lid on, foot under.

## Fit test 4 (2026-12-26): raised LED ring seat, waiting on print

The ring now sits `standoff = 3.5` mm above the floor (`ring_mount.py`), sized for 1.5 mm wire: wire + solder blob + room to bend. The solder pads are 0.6 mm from the ring's outer edge, so only the inner edge has a full ledge. The outer edge rests on 3 narrow posts (3 mm wide) over the spokes, leaving 112° free between posts. Turn the ring so the pads fall between posts. The floor is open from the inner ledge out to the wall (except the spokes), so wires drop straight down from the pads. Rebuild: `python projects/bedside-lamps/fit_test_4_ring.py` writes `build/bedside-lamps/fit_test_4_plate.3mf`: 1 piece, about 7 g.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | ring tray, raised 3.5 | With wires soldered on, the ring sits flat without the wires pushing it up; pads clear the posts; ring doesn't rock on the posts | `standoff`, `post_w`, `post_ledge`, `wall_h` |

The draft 1 LED base in `draft.py` has its own seat (only `ring_id` is shared), so carry the standoff over once this passes.

Still open from fit test 1: the coupon plate (`build/coupons/coupon_plate.3mf`) and the clicker plate (`build/clicker/clicker_plate.3mf`). The clicker plate has been rebuilt with 4.3 pockets (see above). Still to measure: see Measured dimensions above.

Next: record results here, set the magnet pocket in `magnet_clicker.py` (this feeds `draft.py`), reprint the clicker, then print draft 1. (Pockets set and clicker reprinted; now blocked on the clicker's "Resume here" list and fit test 4.) Tasks and update log are in Notion (Personal Projects → 3D-printed bedside lamps).
