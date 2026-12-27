"""One Bambu Studio project per house part, in the confirmed colours.

Run after table_house.py: python projects/table-house/house_plates.py [part ...]
-> build/table-house/house_<n>_<part>_<colour>.3mf, each test-sliced.
"""
import sys
from pathlib import Path

import trimesh

import table_house as t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from bambu_project import make_project  # noqa: E402
from plate_3mf import write_color_plate  # noqa: E402

BASIC, MATTE = "Bambu PLA Basic @BBL P2S", "Bambu PLA Matte @BBL P2S"
# these stand on a thin edge, so they get a brim
BRIM = {"brim_type": "outer_only", "brim_width": "5", "brim_object_gap": "0.1"}
PARTS = {
    "tower_lower": ("green", "#3F8E43", BASIC, {}),
    "tower_upper": ("white", "#FFFFFF", MATTE, BRIM),
    "trivet_house": ("white", "#FFFFFF", MATTE, {}),
    "porch": ("brown", "#8A6242", MATTE, {}),
    "roof": ("red", "#C12E1F", BASIC, BRIM),
}

if __name__ == "__main__":
    for part in sys.argv[1:] or PARTS:
        colour, rgb, filament, extra = PARTS[part]
        raw = t.OUT / f"{part}_parts.3mf"
        plate = {part: [(part, trimesh.load(t.OUT / f"{part}.stl"), 1)]}
        if part == "tower_lower" and t.connectors:
            for i in (1, 2):
                plate[part].append((f"break-away post {i}", trimesh.load(t.OUT / f"post_{i}.stl"), 1))
        write_color_plate(raw, plate)
        make_project(raw, t.OUT / f"house_{list(PARTS).index(part) + 1}_{part}_{colour}.3mf", [rgb], filament, **extra)
        raw.unlink()
