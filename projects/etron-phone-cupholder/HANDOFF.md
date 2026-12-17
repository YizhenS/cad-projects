# Handoff: Audi e-tron cupholder

Status on 2026-12-16: v2 is designed and the fit-test shells are sliced and ready to
print in PLA. **Nothing has been test-fitted yet.** Paused until the user has test-fitted
the print in the car and reports back.
Branch: `project/etron-phone-cupholder`. Read `README.md` for all dimensions.

## Done so far
1. Imported the MakerWorld base (CC BY-NC) and measured it: Ø88.9 bores, tapered plug.
2. v1: Ø80 sleeves plus a 22 mm side pod on the original body. Replaced, because the user
   wanted a soft, closed shape and the pod sat too low for the bin wall and charger.
3. v2 (`model.py`): keeps only the original plug below z = 70; new rounded body with
   enclosed cups and a 56 mm left wing (phone slot + key/AirPods tray).
4. Full v2 with the hollow preset sliced at 523 g / 9 h: too much for a fit test.
5. `fit_shell.py`: two thin shells with the same outside dimensions, no supports.

## The fit-test print
- Files: `exports/fit_lower.stl`, `exports/fit_upper.stl` (upside down, deck on the plate;
  do not auto-orient). Both fit on one P2S plate.
- Preset: `print/etron fit shells 0.24 P2S.json` (0.24 mm, 2 walls, no supports, outer +
  inner brim 5 mm). It imports and slices correctly in Bambu Studio on the Mac.
- Sliced on the user's Mac: about 159 g, 3 h 55 m, 417 layers, textured PEI plate.
  Layer 1 was checked from a screenshot: brims present and not overlapping.
- Afterward: trim all brim, including inside the openings (it makes them up to 5 mm
  smaller per side) and along the bottom edge of the lower part.
- Assembly (test part only; the final is one piece): try the lower part in the bin alone,
  then flip the upper part and push its 8 tabs into the lower part. Tape the joint.
  Wing on the driver's side, phone slot toward the armrest, tray toward the dash.

## Check in the car
- [ ] Plug seats fully in the bin without wobble
- [ ] Wing outline (z = 122) clears the left wall and the plugged-in charger. The wing
      underside is open on the test part: tape paper across it, or look for anything
      poking up past its edge
- [ ] Fins (45° brace, 15 mm out from the body, down to z = 107) clear the wall
- [ ] 4 mm ledge on the right side (z = 100) clears the console
- [ ] 75–78 mm cups pass the Ø80 holes; cased phones fit the slot; key + AirPods fit the
      tray opening (tray and cups have no floor on the test part)
- [ ] Shifter and armrest still usable

## What to report back
- Pass/fail for each item above, with any gap or overlap in mm, plus photos.
- The same for how it feels: wing height, phone position (rear or front), overall size.

| If this is off | Change in `model.py` |
|---|---|
| Wing hits the wall or charger, or sits too high | `bin_depth`, `charger_clear`, `wing_margin` |
| Wing too wide or narrow | `wing_w` |
| Brace hits the wall | `gusset` |
| Right ledge hits the console | `right_flare` |
| Cups too loose or tight | `bore_d` |
| Phone too loose or tight | `phone_slot_t`, `phone_slot_len` |
| Phone should be at the front | `phone_at_rear = False` |
| Tray too shallow or deep | `tray_depth` |
| Overall too tall | `top_z` |

`bin_depth` also sets the height where the body widens and where the two shells join.

## Unconfirmed
- Bin depth (~100 mm) and charger height (+20 mm) are the user's rough figures. The
  122 mm wing height also assumes the plug bottoms out on the bin floor.
- Key fob ~76 × 37 mm was estimated from photos. Caliper readings were 22.3 and 29.0 mm;
  which dimension each one measures was not confirmed.
- Phone at the rear was a default; the user has not confirmed it (`phone_at_rear`).
- The original designer's name is missing from `base/ATTRIBUTION.md`.

## User's preferences
- Soft, Japandi look; not angular; cups fully enclosed.
- Loose phone fit: iPhone Pro Max and regular, both in cases, screen facing sideways.
- Key and AirPods Pro share one tray. No charging cable for now.
- Fast, cheap fit test first; the final part will be ABS.

## After the fit test
1. Adjust the parameters in `model.py`, rerun it, then rerun `fit_shell.py` if needed.
2. Make the final easier to print: v2 has a flat ceiling inside the plug at z ≈ 70
   (~129 cm²) that needs supports, a wing that needs supports, and solid wing filler
   around the phone slot.
3. ABS: allow for shrinkage, use a brim and a closed chamber.

## Rebuild
Needs the `parametric-3d-printing` skill's Python environment plus `manifold3d`:

    python model.py       # full part + top band -> build/etron-phone-cupholder/
    python fit_shell.py   # fit_lower.stl, fit_upper.stl (also reruns model.py)
