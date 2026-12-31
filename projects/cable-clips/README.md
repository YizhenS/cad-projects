# Cable clips (2.5 mm cable)

Side-entry snap clip: the cable slides in under a small tab and sits in a groove. Mounted with tape.
Use: hold the dashcam cable up inside the car, for this winter only.
Drawn from scratch in the style of "Strong cable clips" by Andres (MakerWorld, Standard Digital File
License: keep that file local, never commit it). That one is a 6 mm clip scaled to each size; at 2.5 mm
its 1.5 mm walls would shrink to about 0.6 mm.

## Status (2026-12-31): ready to print, 1.7 mouth, fit test skipped

### What to print
`build/cable-clips/tape_clips_x8.3mf` (8 clips, no dots, 1.7 mouth: user's choice, untested). Try the cable in
one clip before taping any up. `fit_test.3mf` (3 mouths, table below) is the fallback if 1.7 is too tight or cracks. Rebuild everything with:

    python projects/cable-clips/cable_clip.py

- PETG (black or gray at home, see `FILAMENT.md`). Temporary, winter use only: PETG softens around
  70-80 C, which a parked car can approach in summer sun. Take the clips down before it gets warm, or
  reprint in black ABS (door closed, brim) and repeat the fit test, since ABS bends less before cracking.
- 0.4 nozzle, 0.2 mm layers, 4 walls, no supports. Print as oriented, standing on the side, so the arm
  bends along the layers.

### What to check

| Dots | Mouth (mm) | Check | Changes |
|---|---|---|---|
| 1 | 2.1 (easiest) | Snaps in by thumb, stays when the cable is tugged sideways | `MOUTH` |
| 2 | 1.9 | Same | `MOUTH` |
| 3 | 1.7 (firmest, current pick) | Same, and the arm doesn't whiten or crack after ~10 snaps | `MOUTH`, `ARM_T` |
| all | | Cable sits in the bore without being pinched or rattling | `PLAY` |

### Open measurements
- Cable diameter with calipers (2.5 mm is the stated size, not checked).
- How many clips, and what surface they stick to (glass, hard plastic, fabric).

### Mounting
- Foam acrylic automotive tape (3M VHB type), 10 mm wide, on clean glass or hard plastic; press, then leave
  it a day before loading. It won't hold on a fabric headliner: tuck the cable into the trim edge there.
- Clip every 15-20 cm. Never point the mouth down.
- Keep clips and cable off airbag covers and out of an airbag's path (often the A-pillar trim).

### Next steps
If 1.7 is too tight or the arm cracks: set `MOUTH = 1.9`, rebuild, reprint.

## Key dimensions (mm)

| | |
|---|---|
| Bore | 2.8 (cable + 0.3), sunk 0.4 into the base |
| Arm / base thickness | 1.2 / 2.0 |
| Tape clip | 16 x 10 footprint |
| Arm strain when snapping | 2.9 / 3.8 / 4.6 % for 1 / 2 / 3 dots (beam estimate, assumes a rigid cable) |
