# Handoff: Audi e-tron cupholder

Status on 2026-12-28: **final two-piece part modeled (`final.py`) and test-sliced; printing
in progress, no results from the final pieces yet. The joint will be glued with two-part epoxy.
Next: when the lower piece is done, try it in the bin.** Pictures: `exports/preview_final.png`,
`exports/layout_v4.png`. Dimensions: `README.md`, "Final design".

## Story so far
1. v2 fit test: the lower part fits the car perfectly; the top hit the trim notch, front left.
2. Two-piece numbered gauge: could slide front/back, so its readings were no use.
3. One-piece gauge (`fit_gauge_onepiece.py`, black): fits, armrest opens and closes. Sides and armrest edge good;
   the shifter side was far from the trim and the wrong shape.
4. Ruler and depth hook (`fit_ruler.py`): 60 mm free below the plate top on the driver's side, charger plugged in.
5. 18 photos with the ruler -> real trim line (`console_outline.py`) -> new layout (`layout_v4.py`).
6. Thin top plate (`fit_top_plate.py`): sits on the black gauge to prove the outline and openings.

## To do
### 1. Thin top plate: done
Fits the gauge, shifter, armrest, parking brake, cups, wallet, key and AirPods all work (user). The phone slot was tight:
the cased phone is 14.8 mm, so `slot_w` 14 -> 17 and `passenger_extra` = 3. No reprint needed.

### 2. Before the big print (user)
- [x] Passed 2026-12-28 (user: above 60 mm). Depth check: black gauge and white plate in the car. From the white plate's top (z 173.8) straight down to the hard
      surface at the rear passenger corner, the passenger side and the rear edge: **at least 60 mm** everywhere.
      The scan says 63-66 but can be 4 mm off. Less than 60 -> raise `under_z` (pockets get shallower by the same amount).
- [x] Joint test 2, done: both bases still move a little, 3 dots (`crush` 0.30) is better. `crush` is now 0.30, and the
      user chose to glue the final joint with two-part epoxy. No further joint test needed.
- [ ] Optional: glue the test block to the 3-dot base first, to try the epoxy on this PETG.

### 3. Print the final
| File in `build/etron-phone-cupholder/` | Time | Weight | Notes |
|---|---|---|---|
| `final_top.3mf` | 10 h 00 | 406 g | right side up, ironed top, 4 walls, 10% gyroid, 10 bottom layers (makes the 3 mm floors solid), no supports |
| `final_lower.3mf` | 5 h 30 | 237 g | as opened, 4 mm outer brim (trim it), no supports |

Rebuild: `python final.py`, then `python final.py slice top` (also `lower`, `joint`; can run at the same time).
643 g together: weigh the Baby Blue spool. The lower piece is hidden, so black or gray PETG Basic also works.
Assembly: try both pieces dry in the car first (charger and cable in place, shifter, armrest). Then glue them outside the car:
sand the tongues lightly, wipe with alcohol, thin two-part epoxy on the upper half of the tongues only (none on the flat
faces), push the top all the way down, weight on it until cured. After that it goes in and out as one piece.

How it's built, and why it differs from the earlier plan:
- All five pockets are in the top with closed floors, 52 mm deep. The scan shows the ridge between the bins and the
  passenger ledge at z 108-113, so nothing could go deeper there; closed floors keep spills off the 12V socket.
- The lower piece is a hollow plug with the in-bin shape of `exports/fit_lower.stl`, extended straight up to z 116.
- Cup support (user asked, full cups are the heaviest load): floors 3 mm instead of 2, two cross ribs under each cup and a
  lengthwise rib under both cup centers (`rib_x`, `spine_y`). Estimated sag, 1.5 kg cup at 3 g: 0.07 -> under 0.01 mm.
- Two prints, not one: the ironed top must print right side up, and then a one-piece driver side would need tall supports.
- Scan gaps under the top: driver 5.6, ridge 3.6, passenger 5.8, rear 7.9 mm; `corner_relief` trims the rear passenger corner.

### 4. Finish
- [ ] Optional: felt or cork liners in the tray and cup bottoms.
- [ ] Later, for summer: a separate version in ABS (shrink compensation, brim, closed chamber).
- [ ] Add the original designer's name to `base/ATTRIBUTION.md`.

## Joint test 1 result (2026-12-28)
- User: the two pieces don't sit flush, and the block rocks a little. Cause of the gap: the base's 0.6 mm ID dots were
  on the mating face, under the block. The final has no dots there. Whether the ridges are also loose can't be told yet.
- User's idea: a slope at the tongue's root to match the slot's mouth. Added (`lead`, `lead_gap`), 0.25 mm off the
  slot's slope so the flat faces touch first; it also makes the root stronger. The top and the test block are unchanged.

## Joint test 2 result (2026-12-28)
- User: 2 and 3 dots both move, 3 is better -> `crush` 0.30, and glue the final with two-part epoxy.
- Whether they sat flush wasn't reported.
- One-piece print compared (test slices with tree supports): upside down 19 h 41, 706 g; right side up 26 h 22, 841 g;
  two pieces 15 h 32, 643 g, no supports. Staying with two pieces.

## Design questions settled (2026-12-28)
- Empty space in the lower piece (about 1.5 L): left empty. Cups and phone slot can't go deeper (they overhang the ridge
  and ledge); storage under a lift-out cup floor was considered, but the user finds it too hard to reach.
- Phone slot depth, 52 mm: enough by calculation. A cased Pro Max on its side is ~82 mm tall (estimate), so ~30 mm sticks out
  and its balance point is below the rim. If it rattles: felt up to 1 mm on one long wall (17 mm slot, 14.8 mm phone).

## Thin top plate result (2026-12-28, from one photo)
Photo flattened to the plate's plane using the plate itself as scale (outline matches the design within ~0.3 mm).
- Shifter side: follows the trim's shape; the photo's trim edge lies on the measured `lip`. Even gap, ~6 mm to the lip
  (`ruler_stop` 3 + `front_gap` 3). No contact visible.
- Sides and armrest edge: clear, no contact visible.
- User: plate fits the black gauge perfectly; shifter works.
- User: passenger-side phone slot too tight; cased phone measures 14.8 mm -> `slot_w` 17, passenger edge 3 mm further out
  (`passenger_extra`). Cups, driver-side pockets and shifter edge unchanged.
- User: armrest, parking brake, cups, wallet, key and AirPods all work.
- A white USB cable runs from the rear port under the plate's armrest edge (y about -5). The final lower piece
  must leave it room. User: the cable has enough space.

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
- `layout_v4.py` at the gauge's width: cups 80, slot 178 x 14 (now 17), phone/wallet 86 x 31-40, tray 117 x 43-50. All fit.
  Pictures: `build/etron-phone-cupholder/layout_v4.png`, `layout_v4_in_car.png`. Replaces `layout_v3.py`.
- For future gauges: light matte colour (black was hard to see), raised numbers, numbers repeated where a ruler
  won't cover them. Photos from different angles are fine, even useful, if the whole gauge is in view.
- Printed ruler: reads right within ~0.5 mm (the difference was the line width).

## Decisions (2026-12-28)
- `layout_v4.py` is the final layout unless the thin top plate shows a problem (user, 2026-12-28).
- Material for this version: Bambu PETG Matte, Baby Blue. It is for winter use; a summer version may be a
  different design in ABS. PETG softens around 70-80 C, so don't leave it in a hot parked car.
- The final is two pieces, top and lower part, with the joint hidden under the top.
- The visible top surface must be smooth, without the build plate's texture. Applies to the final part;
  the fit tests stay deck-down.
- No coin holder (`coin_test.py` is no longer needed).
- Two cups in the middle, on the passenger side of the driver-side pockets; one small-item tray (key, AirPods);
  one larger pocket (phone, wallet).
- A long slot along the passenger side for a phone or similar. It fits.
- Charger in the scan (rough): x 74-98, y 84-102, top z ~109; user's estimate with cable ~120. Behind it
  (x below ~62) the driver-side space is open down to z ~25, so the tray could be deeper there.
- Concept picture: `render_v3.py` -> `build/etron-phone-cupholder/v3_concept.png` (looks only, not for printing).

## Decisions (2026-12-19, coin and separate wallet slot superseded above)
- The top should fill the whole opening.
- Covering the 12V socket is fine; its cable leaves on the driver's side.
- No phone charging cable; a wallet holder instead.
- A quarter holder instead of a card/pen slot; coins must not slide around.

## What the LiDAR scan showed
Scan aligned to the lower part: typically 3-4 mm off, up to ~9 mm, so use it for shape only.
- It showed the opening narrowing toward the top (z = 155-195). Wrong at the shifter side, see the car test results.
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
    python final.py                # final two-piece part
    python coin_test.py   # quarter slot test (CadQuery only)
