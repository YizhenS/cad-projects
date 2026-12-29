# Photo plate

A flat 240 x 200 x 3 mm plate, matte orange with black markers. Put an item on it, take a photo from above, and
`measure.py` works out its size. Orange stands out from black, white, grey and metal items, and a shadow on it is still orange.

## Status (2026-12-28): ready to print, not printed yet
Only tested on simulated photos so far: within 0.1 mm at full resolution, 0.2 mm on a small photo, 0.3 mm tilted 6 degrees.
Real photos will be less exact (rounded edges, lens, print shrinkage); check against calipers.

## Print
- `build/photo-plate/photo_plate.3mf`: 2 h 51, 124 g. Rebuild: `uv run plate.py slice`.
- Slot 1: Matte PLA Orange (Inland). Slot 2: PLA Black. Colour changes only in the first two layers.
- **Face down**, as it opens; textured plate, no supports. Don't rotate it, and keep the prime tower behind it.
- Check: face matte and flat, marker squares sharp, corners not lifted.

## Taking the photo
1. Item in the clear area (184 x 144 mm), roughly in the middle. Don't cover the markers; at least 4 must be visible.
2. Phone level and right above the item, about 40-50 cm up, main camera (1x), whole plate in the frame. Even light, no flash.
3. Use the original file, not a screenshot or a messaging copy: it keeps the resolution and the lens data.
4. Give the item's height as it lies there. Its top is closer to the camera and would read about 3-4% too big at 15 mm.
   To get the height, take a second photo with the item on its side, or use calipers. 1 mm wrong = about 0.4 mm on 160 mm.

## Measuring
    uv run measure.py photo.jpg --height 14.8

Prints length x width, hole sizes and warnings; writes `photo_measured.png` (straightened, 10 mm grid) and
`photo_measured.json` (outline in mm, for modelling). Reads JPG, PNG and iPhone HEIC.

**Calibrate once after printing** (prints shrink a little). Any bank-card-size card is 85.60 x 53.98 x 0.76 mm; use a gift or
store card, or the blank side, so no card number is in the photo:

    uv run measure.py card.jpg --height 0.76 --calibrate 85.60x53.98

## If something is off
| Problem | Change |
|---|---|
| All sizes off by the same percentage | calibrate again |
| Item too big for the clear area | `FIELD`, `W`, `H`, `CENTERS` in `layout.py` (the bed allows about 246 mm) |
| Markers not found | more light, less glare, closer; `MARK` bigger |
| Orange item | doesn't work on this plate; print one with another plate colour |

## Notes

**Why this exists.** Fitting the e-tron cupholder took many ruler photos, and they were only usable because a part of known
size was in the picture. This plate puts a known scale in every photo.

**What is on the face** (`exports/face.png`)
- 14 black squares: position markers (ArUco, 4x4, numbers 0-13, 18 mm). Each has its own pattern, so the script knows which
  one it sees even if the photo is upside down or some are covered. Their known positions give the scale, straighten a
  tilted photo and tell how far away the camera was. Four are enough; more, spread around, is better.
- Lines with ticks: rulers for reading by eye, every 5 / 10 / 50 mm, counted from the middle. The script doesn't use them.

**How `measure.py` works**
1. Finds the markers and maps the photo to millimeters.
2. Shifts that map up to the item's height, using the lens data in the photo.
3. Straightens the clear area to 10 pixels per mm.
4. Marks everything that isn't orange, judged by colour and not brightness, so shadows are ignored.
5. Puts the edge halfway between the item's colour and the orange right beside it, then fits the smallest rectangle.

**Design choices**
- Orange and black: two filaments we have, both PLA. Most items are black, white, grey or metal. White would lose white items.
- Printed face down with the pattern flush in the first 0.4 mm: even matte face, items lie flat, only 3 colour changes.
- 200 mm deep, not the full bed: the prime tower needs the strip behind it. It must be the narrow, non-ribbed kind
  (`prime_tower_rib_wall` 0); the default one collides with the plate or leaves the printable area.
- No numbers on the rulers: no room between ruler and markers, and the script doesn't need them.

**Limits**
- It sees the outline from above. Undercuts, depths and thickness need another photo (item on its side) or calipers.
- Very rounded edges blur where the item ends; expect roughly 0.3 mm on real photos (a guess until tested).
- Use calipers for press fits and anything tighter than about 0.5 mm.

**Lessons from testing**
- A plain colour cutoff read light items 0.7 mm too big; the halfway edge fixed it.
- Counting whole pixels added about 0.1 mm on turned items; the outline is now traced finer than a pixel.

## Next steps
- [ ] Print, then calibrate with a card and commit `calibration.json`.
- [ ] Measure something with known sizes, such as the cased phone (14.8 mm thick), and note the error here.

`uv run test_measure.py` reruns the simulated photos (needs the STLs from `plate.py`).
