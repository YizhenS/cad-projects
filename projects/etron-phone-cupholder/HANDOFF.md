# Handoff: Audi e-tron cupholder

Status on 2026-12-28: **car measured from 18 photos; new outline and layout drawn (`layout_v4.py`). Next print: the thin top plate that sits on the black gauge.**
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
- [ ] `fit_gauge_onepiece.stl` (rebuild: `python fit_gauge_onepiece.py`): user started this print 2026-12-28.
      Trim all brim, inside and out. Don't change this geometry; the tray below is made for it.
- [ ] Print `build/etron-phone-cupholder/tray_clip.3mf` (Bambu Studio project, P2S, PLA, 0.20 mm, 3 walls, 4 mm brim,
      floor on the bed, no supports). Test-sliced: 48 min, 32 g.
      Changed 2026-12-28 before printing: stops against the gauge's front crossbar, ~0.3 mm front/back play -> `bar_gap`. Rebuild the part: `python fit_tray_clip.py`.
- [ ] Print `build/etron-phone-cupholder/fit_ruler.3mf`: two measuring tools, PLA, 0.20 mm, flat, no supports, white + black
      (any light/dark pair). Test-sliced: 31 min, 12 g. Rebuild: `python fit_ruler.py`. How-to: `ruler_guide.png` there.

      | Dots | Tool | Use |
      |---|---|---|
      | 1 | gap ruler | flat on the plate, narrow tip to the wall, read at the plate's edge -> v3 outline |
      | 2 | depth hook | foot on the plug/cable, read at the plate top -> `under_z` |
      Compare both with a normal ruler or calipers once before use.
- [ ] In the car, gauge only: push it fully down, 1-5 toward the dash, 5-8 driver's side. Note any contact.
      Measure horizontally from the plate edge to the nearest wall or trim at 1-13; at 9 and 10 to the armrest.
      Picture: `build/etron-phone-cupholder/measuring_guide.png`. Photo from straight above.
      Plate edge = `scan` outline set back by `inset`, rear at `rear_x` = -108.
- [ ] Take the gauge out, clip the tray on from below (straight up, held toward the driver's side, two posts bent
      ~3 mm inward; slide to the middle strip, let the posts click; picture `tray_guide.png`), plug in the 12V charger and cable, and put it back:
      - does the gauge still go fully down? If not, what does the tray hit -> `under_z` or the outline
      - with the tray OFF: plate top straight down to the highest point of plug/cable. The plug is under the plate's
        front corner, so use the depth hook: put it through the window by 4 and 5 before lowering the gauge. Tray underside is 47.4 below the plate top;
        want at least ~50 -> `under_z`
      The clip posts stand inside the tray, so it does not test the key/AirPods fit; do that on the v3 thin print.
- [ ] Measure the wallet with cards in it (length, height, thickness).
- [ ] Measure how far the 12V charger sticks up with its cable plugged in, and which way the cable leaves.
      The socket is right by gauge points 4 and 5, so v3 needs plug clearance there.
- [ ] Confirm: the armrest lifts or slides; the top height (171 mm, ~7 cm above the lower part's rim) is OK;
      phone/wallet at the armrest end and key/AirPods at the dash end is OK.

- [ ] Print `build/etron-phone-cupholder/fit_top_plate.3mf` (rebuild: `python fit_top_plate.py`): white PLA, 0.20 mm,
      3 walls, visible face on the bed, tabs up, no supports. Test-sliced: 56 min, 33 g. Single piece, so no ID dots.
      It sits on the black gauge (tray clip off); tabs drop into the gauge's windows, 0.4 mm play.

      | Check | Changes |
      |---|---|
      | Before the car: cups, phone in case, wallet, key + AirPods pass the openings (plate alone, off the gauge) | `layout_v4.py`: `cup_d`, `slot_w`, `slot_x`, `phone_x` |
      | Shifter-side edge: even gap, nothing touches, goes in from straight above | `console_outline.py`: `lip`, `front_gap` |
      | Sides and armrest edge still clear | `side_inset`, `rear_x` |
      | Shifter, parking brake and armrest usable | `front_gap`, top height |
      It is 2.4 mm higher than the final top and does not test pocket depth (the gauge's bars are under the openings).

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

## Car test results (2026-12-28)
- Charger, depth hook: about 60 mm from the plate top down, so its top is at z ~111 (scan said ~109).
  User confirmed the charger was plugged in. The test tray's underside (47.4 down, z 124) should clear it by ~12 mm.
- Driver's side, armrest end (phone/wallet pocket): user measured it too; 60 mm below the plate top is safe.
- Plan for v3: one flat underside for the whole driver's side at ~55 mm below the top (z ~116, was 124), 5 mm spare;
  pockets ~53 mm deep inside with a 2 mm floor.
- Outline, user's verdict with the one-piece gauge in place: left and right gaps are good enough, keep that width;
  armrest side is good enough and the armrest opens and closes freely, keep `rear_x` = -108.
  Shifter (dash) side, taken as points 1-5: the gap is large and the edge doesn't follow the trim's shape -> reshape for v3.
  Photos received. `console_outline.py` holds the measured trim line (gauge used as scale in each photo; 0.1-0.35 mm
  spread between photos) and the new top outline, 3 mm off the point where the ruler stopped.
- Gaps gauge edge to wall, mm: 1: 18 front / 16 side, 2: 22, 3: 30, 4: 19, 5: 19 front / 12 side, 6: 10, 7: 11, 8: 13,
  11: 10, 12: 11, 13: 14. At 9 and 10 only the trim behind the armrest was measured (~60, ~57).
- The LiDAR outline was 13-27 mm too tight at the front, and it shows the trim narrowing above z 160. The photos show the
  trim lip at z ~167-174 with nothing overhanging it, so the top drops in from above. Trust the photos.
- `layout_v4.py` at the gauge's width: cups 80, slot 178 x 14, phone/wallet 86 x 31-40, tray 117 x 43-50. All fit.
  Pictures: `build/etron-phone-cupholder/layout_v4.png`, `layout_v4_in_car.png`. Replaces `layout_v3.py`.
- For future gauges: light matte colour (black was hard to see), raised numbers, numbers repeated where a ruler
  won't cover them. Photos from different angles are fine, even useful, if the whole gauge is in view.
- Printed ruler: reads right within ~0.5 mm (the difference was the line width).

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
    python fit_tray_clip.py        # tray that clips under it
    python fit_ruler.py            # gap ruler + depth hook
    python fit_top_plate.py        # thin plate of the new top, sits on the gauge
    python coin_test.py   # quarter slot test (CadQuery only)
