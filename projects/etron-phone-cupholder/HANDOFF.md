# Handoff: Audi e-tron cupholder (continue on the Mac)

Status on 2026-12-16: v2 is designed, **nothing has been printed or test-fitted yet**.
Branch: `project/etron-phone-cupholder`. Read `README.md` for all dimensions.

## Next step: print the fit-test shells
The full v2 model sliced at 523 g / 9 h with the hollow preset, which is too much for a
fit test (large surface area, plus tall supports under the wing and inside the plug).
`fit_shell.py` makes two thin shells instead: same outside dimensions, about 169 g of
PLA by volume, designed to print without supports. **They have not been sliced yet.**

1. In Bambu Studio select the Bambu Lab P2S, 0.4 mm nozzle, and a PLA filament.
2. File > Import > Import Configs: `print/etron fit shells 0.24 P2S.json`
   (0.24 mm, 2 walls, no supports, outer + inner brim 5 mm).
3. Import `exports/fit_lower.stl` and `exports/fit_upper.stl`. They are already in
   print orientation (fit_upper is upside down, deck on the plate): do not auto-orient.
   Both may fit on one 256 mm plate; otherwise use two.
4. Slice and check: walls are 2 continuous lines, phone-slot floor bridges 18 mm
   (about 47 mm up), time and weight are reasonable.
5. Assemble: the tabs on fit_upper push into the top of fit_lower. Tape the joint.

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
