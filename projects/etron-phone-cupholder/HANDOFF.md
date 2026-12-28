# Handoff: Audi e-tron cupholder

Status on 2026-12-28: **waiting on two prints: the corner fit test (3-6, over the charger) and the
one-piece gauge (gaps 1-13).**
The v2 lower part fits the car perfectly; the v2 top hits the console trim notch, front left.
The two-piece gauge could slide front/back in the lower part (about 5-10 mm off in the photo),
so its position was uncertain and no gaps were recorded. `fit_gauge_onepiece.py` replaces it: the same
in-bin shape with the numbered plate fused on. After the gaps: redesign the top (v3).
Files are on `main`. Read `README.md` for the v2 dimensions.

## To do
### 1. Print and measure (user)
- [x] Print `fit_gauge.stl` (from `fit_gauge.py`).
- [x] Reprint `exports/fit_lower.stl`, unchanged: preset `print/etron fit shells 0.24 P2S.json`, PLA,
      as oriented (narrow end down), no supports, about 75 g plus brim. Trim all brim, inside and out.
- [ ] Print `build/etron-phone-cupholder/fit_gauge_onepiece.stl` (rebuild: `python fit_gauge_onepiece.py`):
      preset `print/etron fit shells 0.24 P2S.json`, PLA, as exported (numbered plate on the bed),
      no supports. 207 x 158 x 171 mm, about 149 g. Not sliced yet. Trim all brim, inside and out.
- [ ] In the car: push it fully down, 1-5 toward the dash, 5-8 driver's side. If it won't go all the
      way down, note where it touches. Measure horizontally from the plate edge to the nearest wall
      or trim at 1-13; at 9 and 10, to the armrest. Photo from straight above.
      Gaps feed the v3 outline: plate edge = `scan` outline set back by `inset`, rear at `rear_x` = -108.
- [ ] Print `build/etron-phone-cupholder/fit_corner.stl` (rebuild: `python fit_corner.py`): same preset, PLA,
      as exported (deck on the bed), no supports, 108 x 159 x 89 mm, about 66 g. Not sliced yet. Trim all brim.
      Plugs into the white `fit_lower`: four legs inside its rim, the slotted leg over the front cross rib.
      The tray floor covers only the rear part; the front is open to see the charger.
- [ ] With the corner test in the car, 12V plug and cable connected:
      - all legs seated? If not, what stops it: charger, ridge, wall or trim -> `under_z` or the outline
      - deck top straight down to the highest point of plug/cable. Tray underside is 47.4 below the deck
        top; want at least ~50 -> `under_z`
      - gap to the trim/wall along 3-6 -> outline (`gap` in `layout_v3.py`)
      - key + AirPods fit the tray opening -> `split_x`; 75-78 mm cup passes the hole -> `cup_d`
- [ ] Measure the wallet with cards in it (length, height, thickness).
- [ ] Measure how far the 12V charger sticks up with its cable plugged in, and which way the cable leaves.
      The socket is right by gauge points 4 and 5, so v3 needs plug clearance there.
- [ ] Confirm: the armrest lifts or slides; the top height (171 mm, ~7 cm above the lower part's rim) is OK;
      phone/wallet at the armrest end and key/AirPods at the dash end is OK.

### 2. Redesign the top, v3 (CAD)
- [ ] New outline from the gauge measurements, with a small even gap all around and the notch cut in.
- [ ] Layout per "Decisions (2026-12-28)"; sketch: `layout_v3.py` -> `build/etron-phone-cupholder/layout_v3.png`.
      Update its outline from the gaps first; points 11-13 decide whether the passenger slot fits.
- [ ] Cups move ~11 mm toward the driver and to x = +/-41.5, so they overhang the lower part. The scan shows
      a ridge between the two bins up to about z = 110: keep the cup undersides above it (check in the car).
- [ ] Room for the 12V plug under the top, and a cable channel + edge notch on the driver's side.
- [ ] Check that key + AirPods still fit the tray after the notch.
- [ ] Optional: felt or cork liners in the tray and cup bottoms.
- [ ] Smooth top, no supports, two pieces (decided 2026-12-28): print the top right side up
      so its visible face is never on the textured plate, and iron it. Split the part at the wing underside
      (z ~ 124): the top piece has a flat underside and the cups and passenger slot run through it; the lower piece
      carries the cup and slot bottoms, flaring out at 45 deg. Join hidden under the top.

### 3. Finish
- [ ] Thin fit test of the v3 top in the car; adjust.
- [ ] Final in PETG Matte Baby Blue (see Decisions). Check the spool has enough first; the hollow v2 was 523 g.
- [ ] Try ironing on a small PETG Matte swatch before the final.
- [ ] Later, for summer: a separate version in ABS (shrink compensation, brim, closed chamber).
- [ ] Add the original designer's name to `base/ATTRIBUTION.md`.

## Decisions (2026-12-28)
- Material for this version: Bambu PETG Matte, Baby Blue. It is for winter use; a summer version may be a
  different design in ABS. PETG softens around 70-80 C, so don't leave it in a hot parked car.
- The final is two pieces, top and lower part, with the joint hidden under the top.
- The visible top surface must be smooth, without the build plate's texture. Applies to the final part;
  the fit tests stay deck-down.
- No coin holder (`coin_test.py` is no longer needed).
- Two cups in the middle, on the passenger side of the driver-side pockets; one small-item tray (key, AirPods);
  one larger pocket (phone, wallet).
- If it fits: a long slot along the passenger side for a phone or similar.
- Scan-based estimate (3 mm gap, 2 mm walls): it just fits. Slot 172 x 14, cups 80, phone/wallet pocket
  86 x 36-46, tray about 90 x 47-53 with a slanted front corner. No width to spare.
- Charger in the scan (rough): x 74-98, y 84-102, top z ~109; user's estimate with cable ~120. Behind it
  (x below ~62) the driver-side space is open down to z ~25, so the tray could be deeper there.
- Concept picture: `render_v3.py` -> `build/etron-phone-cupholder/v3_concept.png` (looks only, not for printing).
- Photo estimate of the opening (rough): trim and armrest are clear of the one-piece gauge.

## Decisions (2026-12-19, coin and separate wallet slot superseded above)
- The top should fill the whole opening.
- Covering the 12V socket is fine; its cable leaves on the driver's side.
- No phone charging cable; a wallet holder instead.
- A quarter holder instead of a card/pen slot; coins must not slide around.

## What the LiDAR scan showed
Scan aligned to the lower part: typically 3-4 mm off, up to ~9 mm, so use it for shape only.
- The opening narrows toward the top; the tightest part is roughly z = 155-195.
- The trim cuts diagonally across the front-left corner; the v2 top overlaps it by about 2 cm.
- Extra room beyond v2: left near the front 1-1.5 cm, right 5-10 mm, toward the armrest 2-2.5 cm.
- The scan and generated STLs are only in `build/etron-phone-cupholder/` (not in git).

## Done so far
1. Imported the MakerWorld base (CC BY-NC) and measured it: Ø88.9 bores, tapered plug.
2. v1: Ø80 sleeves plus a 22 mm side pod on the original body. Replaced, because the user
   wanted a soft, closed shape and the pod sat too low for the bin wall and charger.
3. v2 (`model.py`): keeps only the original plug below z = 70; new rounded body with
   enclosed cups and a 56 mm left wing (phone slot + key/AirPods tray).
4. Full v2 with the hollow preset sliced at 523 g / 9 h: too much for a fit test.
5. `fit_shell.py`: two thin shells with the same outside dimensions, no supports.

## The v2 fit-test print (done, kept for reference)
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

## v2 check in the car (only the first two items were reported)
- [x] Plug seats fully in the bin without wobble
- [ ] FAILED: the top hits the trim notch, front left
- [ ] Wing outline (z = 122) clears the left wall and the plugged-in charger. The wing
      underside is open on the test part: tape paper across it, or look for anything
      poking up past its edge
- [ ] Fins (45° brace, 15 mm out from the body, down to z = 107) clear the wall
- [ ] 4 mm ledge on the right side (z = 100) clears the console
- [ ] 75–78 mm cups pass the Ø80 holes; cased phones fit the slot; key + AirPods fit the
      tray opening (tray and cups have no floor on the test part)
- [ ] Shifter and armrest still usable

## What to report back (v2)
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
- Fast, cheap fit test first; final in PETG for winter, maybe ABS for summer.

## Rebuild
Needs the `parametric-3d-printing` skill's Python environment plus `manifold3d`:

    python model.py       # full part + top band -> build/etron-phone-cupholder/
    python fit_shell.py   # fit_lower.stl, fit_upper.stl (also reruns model.py)
    python fit_gauge.py   # old two-piece gauge (superseded)
    python fit_gauge_onepiece.py   # one-piece gauge; uses exports/fit_lower.stl
    python coin_test.py   # quarter slot test (CadQuery only)
