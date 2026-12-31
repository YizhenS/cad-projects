# Cable clips (2.5 mm cable)

Side-entry snap clip: the cable slides in under a small tab and sits in a groove, tape or screw mounted.
Drawn from scratch in the style of "Strong cable clips" by Andres (MakerWorld, Standard Digital File
License: keep that file local, never commit it). That one is a 6 mm clip scaled to each size; at 2.5 mm
its 1.5 mm walls would shrink to about 0.6 mm.

## Status (2026-12-31): waiting on fit-test print

### What to print
`build/cable-clips/fit_test.3mf` (3 tape clips). Rebuild everything with:

    python projects/cable-clips/cable_clip.py

- PETG (black, gray or baby blue at home, see `FILAMENT.md`). Not PLA: the arm flexes and PLA may snap.
- 0.4 nozzle, 0.2 mm layers, 4 walls, no supports. Print as oriented, standing on the side, so the arm
  bends along the layers. Add a brim if one comes loose.

### What to check

| Dots | Mouth (mm) | Check | Changes |
|---|---|---|---|
| 1 | 2.1 (easiest) | Snaps in by thumb, stays when the cable is tugged sideways | `MOUTH` |
| 2 | 1.9 (current pick) | Same | `MOUTH` |
| 3 | 1.7 (firmest) | Same, and the arm doesn't whiten or crack after ~10 snaps | `MOUTH`, `ARM_T` |
| all | | Cable sits in the bore without being pinched or rattling | `PLAY` |

### Open measurements
- Cable diameter with calipers (2.5 mm is the stated size, not checked).
- Tape or screws, and how many clips. Screw size if not M3 / 3 mm pan head.

### Next steps
Set `MOUTH` to the winner, rebuild, print `tape_clips_x8.3mf` or `screw_clips_x8.3mf`.

## Key dimensions (mm)

| | |
|---|---|
| Bore | 2.8 (cable + 0.3), sunk 0.4 into the base |
| Arm / base thickness | 1.2 / 2.0 |
| Tape clip | 16 x 10 footprint |
| Screw clip | 18.5 x 10, 3.4 hole, head up to 6 |
| Arm strain when snapping | 2.9 / 3.8 / 4.6 % for 1 / 2 / 3 dots (beam estimate, assumes a rigid cable) |
