# Travel towel hanger

Folding hanger that keeps a microfiber travel towel (50 x 25 in, 7 oz) off walls and doors.
The hinges print in place; the hooks snap in, swivel, and clip onto the folded arms for packing.

![Two-hook version](two_hook.png)

## Versions
- `two_hook.py` - **current**: a swivel hook near each arm tip, so the middle stays free for the towel.
- `towel_hanger.py` - earlier version: one hook in the centre, raised arm ends, optional door bracket.

`plate_3mf.py` (3MF writer) is a copy of `lib/plate_3mf.py` from the `lib/fit-tests` branch; use the
shared one once that branch is on `main`.

## Key dimensions (two-hook version, mm)
| | |
|---|---|
| Open length | 445 |
| Frame as printed (folded) | 75 x 220 x 12 |
| Gap between towel halves | 30 |
| Hook | fits rods up to about 35 |
| Hinge pin gap | 0.32 (0.25 was tight on the first test print) |

## Print
- `exports/TOWEL_HANGER_print.3mf`: frame + 2 hooks on one plate.
- `exports/MINI_click_test.3mf`: one hinge, to check the fit and click first.
- `exports/3_optional_door_bracket.stl`: made for the one-hook version, doors up to 45 mm.
- PETG, 0.4 nozzle, 0.2 mm layers, 3 walls, 25% infill, no supports, as oriented.

## Rebuild
Needs the `parametric-3d-printing` skill's Python environment. Files go to `build/travel-towel-hanger/`:

    python two_hook.py
    python towel_hanger.py
