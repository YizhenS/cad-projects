# lib

Shared parametric functions used by more than one project. Changes here land on `main` via `lib/<topic>` branches (see CLAUDE.md).

- `mx_switch.py`: MX keyswitch plate cutout and clearance envelope.
- `fit_tests/magnet_clicker.py`: desk clicker prototype, a magnet-breakaway button over an MX switch with three magnet gaps. Not print-tested yet.
- `fit_tests/esp32_cradle.py`: loose cradle and vented lid for the Inland ESP32 USB-C board (25.6 x 55.8 mm, pins down). Not print-tested yet.
- `fit_tests/ring_mount.py`: tray for the NeoRing-16 with open wire slots and room for the capacitor. Not print-tested yet.
- `screw_thread.py`: tube with an external printed thread, as a watertight mesh.
- `fit_tests/lamp_coupons.py`: one small plate of fit coupons (thread, board outline, switch cutout, magnet pockets, LED ring). Not print-tested yet.
- `plate_3mf.py`: writes several parts to one 3MF as separate, named objects for Bambu Studio.
