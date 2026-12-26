# lib

Shared parametric functions used by more than one project. Committed straight to `main` like everything else (see CLAUDE.md).

- `mx_switch.py`: MX keyswitch plate cutout and clearance envelope.
- `fit_tests/magnet_clicker.py`: desk clicker prototype, a magnet-breakaway button over an MX switch with three magnet gaps. Printed 2026-12-26: something is too tight going into the body, and magnets fall out of the 4.3 pockets (glue them). Click not tested yet; see `projects/bedside-lamps/README.md`.
- `fit_tests/esp32_cradle.py`: loose cradle and vented lid for the Inland ESP32 USB-C board (25.6 x 55.8 mm, pins down). Not print-tested yet.
- `fit_tests/ring_mount.py`: tray for the NeoRing-16 with open wire slots and room for the capacitor. Fit test 1: 45.3 pocket too small (ring has an outer notch). Fit test 2: 46.0 fits perfectly.
- `screw_thread.py`: tube with an external printed thread, as a watertight mesh.
- `fit_tests/lamp_coupons.py`: one small plate of fit coupons (thread, board outline, switch cutout, magnet pockets, LED ring). Not print-tested yet.
- `plate_3mf.py`: writes several parts to one 3MF as separate, named objects for Bambu Studio. `write_color_plate` makes pieces with one AMS filament per part (not confirmed in Bambu Studio yet).
- `fit_tests/magnet_gauge.py`: strip of labelled through-holes (4.3-5.2 mm) to find the press-fit pocket for small disc magnets.
