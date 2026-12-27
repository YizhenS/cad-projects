# Dining-table house

Three house-shaped modules side by side: a porch for salt and pepper, a tissue-box tower, and a low house for trivets and coasters. Our own parametric model, in the style of the MakerWorld model 小房子收纳纸巾盒 by 小奕是个大侠. That file is under the Standard Digital File License: keep it local, never commit it.

## Status (2026-12-27): waiting on fit test 2 (connectors). Porch printed; green tower bottom not printed yet

Checked in CAD only. Rebuild (skill venv): `python projects/table-house/table_house.py`, then `decor.py`, then `render.py` for `build/table-house/draft.png`. STLs land in `build/table-house/` (`asm_*` and `item_*` are for viewing only).

| Module | Holds | Outside size (mm) |
|---|---|---|
| `porch` (left) | 2 shakers, one behind the other | 68.8 x 132.8 x 34 |
| `tower_lower` + `tower_upper` + `roof` | tissue box standing up, 228 x 124 side facing the front slot; loads from the top | 131.8 x 132.8 x 299 |
| `trivet_house` (right) | coasters in front, trivets behind, spare pocket about 55 x 73 | 188.8 x 132.8 x 158 |

Assembled: about 389 wide x 139 deep x 299 tall, 818 cm3 (1015 g if solid PLA).

- The tower is taller than the P2S (256), so it is two parts glued at z = 122 with a half-lap; that seam is also the colour change (user's idea).
- The roof lifts off and is located by a step underneath; no magnets.
- Windows, door, knob and awnings are the original pieces (user's choice), enlarged 1.35x in the wall plane (`decor_scale`). Each pane + frame (+ knob) is merged into **one multicolour AMS piece** (user's choice over printing them into the walls), printed flat and glued into a 0.6 mm wall pocket (`recess_gap` 0.3 per side). Awnings and trim stay separate, in red.
- `decor.py` reads the pieces from `build/table-house/source/original_house.3mf` (licensed: local only, download again if `build/` is wiped).
- Connectors (user's request, 2026-12-27) are on `tower_lower`: two hooks on the left drop over the wall of the porch (already printed plain, so it stays unchanged), two dovetail rails on the right for slots in `trivet_house`. Order: porch down, tower onto it, low house down onto the rails. No glue. The hooks print on break-away posts (`make_posts`).
- Print orientation: floor down; `tower_upper` joint edge down; `roof` on its front end. Designed for no supports; not sliced yet.

## Small-parts plates (ready to try, don't depend on the open questions)

0.2 mm layers (first layer 0.2 too, so the colour changes land on layers), no supports. The user has **PLA**: green, red, blue (set up as PLA Basic), matte white, matte wood brown (PLA Matte). Earlier files were set up for PETG by mistake.

| File in `build/table-house/` | Pieces | Filament |
|---|---|---|
| `windows_door_plate.3mf` | 2 round windows, 1 door, 3 side windows | slot 1 matte white, 2 matte wood brown, 3 red (knob), 4 blue |
| `red_plate.3mf` | trim, 3 awnings | red |

Heights: blue 0-1.6, white/brown 1.6-3.0, red knob 3.0-4.6. `windows_door_plate.3mf` is a full Bambu Studio project (P2S 0.4, PLA, textured plate) made by `lib/bambu_project.py`, which test-slices it: 9 filament changes, about 52 min, 23.2 g. The first version was a plain 3MF and opened in one colour for the user, because it carried no filaments. The fixed version opens in 4 colours on the user's computer (confirmed 2026-12-26). Not printed yet.

The user's AMS (2026-12-26): A1 matte white, A2 matte wood brown, A3 red, A4 green. Syncing the AMS in Bambu Studio replaces the project colours slot by slot, which scrambled the first file, so `FILAMENT` in `decor.py` now follows the AMS order. Blue has to replace green in A4 for this plate; green goes back for `tower_lower`.

`door_plate.3mf`: door only, with the lowered knob, same AMS order (19 min, 5.9 g). Optional reprint.

Check: colours land on the right parts; blue doesn't show through the white frame (else thicken `THICK`); size looks right (`decor_scale`).

## Fit test 1 (2026-12-26): mini house, waiting on print

`python projects/table-house/fit_test.py` writes `build/table-house/fit_test_1_plate.3mf` (Bambu project, P2S, matte white PLA, 0.2 mm, no supports): 4 pieces, test-sliced at 59.9 g, about 1 h 31 min. Same walls, clearances and print orientation as the real tower. Print it in the material planned for the house.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | base, joint gap 0.15 | Pushes fully into piece 3 by hand, seam closed, little wobble | `lap_gap` |
| 2 | base, joint gap 0.25 | Same; pick the tightest that closes without force | `lap_gap` |
| 3 | top with window pockets | Printed round and side window drop in and sit flat; bottom edge step printed cleanly | `recess_gap`, `recess` |
| 4 | roof | Drops on, sits flat, lifts off easily, doesn't slide | `liner_gap` |

**Results (user, 2026-12-26):** base 1 (0.15) very tight; base 2 (0.25) goes on and comes off easily; round and side windows both fit their pockets. Roof fit good. Printed windows and door: white frames and colours look fine; the knob overlaps the blue door glass and should sit lower.

**Chosen:** `lap_t` 1.0 with `lap_gap` 0.25 (exactly base 2 against the same top), `recess_gap` 0.3 kept, knob lowered to 1.5 mm below the glass (`KNOB` in `decor.py`). `liner_gap` 0.5 kept.

Dry fit only, no glue. The mini parts can't show warping or shrinkage over the real 130 mm width.

## Fit test 2 (2026-12-27): connectors, waiting on print

`python projects/table-house/connector_test.py` writes `build/table-house/fit_test_2_connectors.3mf`: 4 real corners, green PLA Basic, test-sliced at 50 min, 20.8 g, no supports.

| Dots | Piece | What to check | Parameter it changes |
|---|---|---|---|
| 1 | low house slot, gap 0.15 | Slides down onto piece 3 to the table, little wobble | `rail_gap` |
| 2 | low house slot, gap 0.25 (current) | Same | `rail_gap` |
| 3 | tower rail | Clean edges | |
| 4 | tower hook | Post snaps off; drops over the right wall of the printed porch at its front corner, both flat on the table | `hook_gap`, `hook_end`, `post_gap` |

Don't print `tower_lower` or `trivet_house` before this; versions sent on 2026-12-26 have no connectors.

## Item sizes (user, 2026-12-26)

| Item | Size | Parameter |
|---|---|---|
| Tissue box | 124 x 121 x 228, opening on the 228 x 124 side, centred; 110 long slot is fine (width not given, slot is 18) | `box_w`, `box_d`, `box_h`, `slot_len`, `slot_w` |
| Trivets | round, widest 180; 8 pieces of about 5 each; bay keeps the 50 given first | `trivet_d`, `trivet_stack` |
| Coasters | about 120 x 120, stack about 70 | `coaster`, `coaster_stack` |
| Salt and pepper | two, widest base 60 round, left side confirmed | `shaker_d` |

## Open questions

None from the measurements (answered 2026-12-26; table space is not a limit). Fit test 1 is done.

Two-tone tower approved (2026-12-26). Colours confirmed by the user (2026-12-26), with test-slice results. `python projects/table-house/house_plates.py [part]` writes `build/table-house/house_<n>_<part>_<colour>.3mf`; the tower top and roof get a 5 mm outer brim because they stand on thin edges:

| Part | Colour | Filament | Time |
|---|---|---|---|
| `tower_lower` | green | 198 g | 3 h 52 min |
| `tower_upper` | matte white | 170 g | 3 h 11 min |
| `trivet_house` | matte white | 294 g | 5 h 18 min |
| `porch` (printed) | matte wood brown | 55 g | 1 h 26 min |
| `roof` | red | 85 g | 2 h 00 min |

## Next steps

1. Fit test 2 results -> set the gaps, send the new `house_1` and `house_3`. Ask whether the low house was already printed (then it needs another way to connect).
2. Dry fit `house_1` and `house_2` and check the tissue box before gluing. Check: brim comes off cleanly, seam closes all round, walls not warped.
3. Print the rest; glue on windows, door, awnings and trim.
