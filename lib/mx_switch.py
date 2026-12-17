"""MX-style keyswitch: plate cutout and clearance envelope (CadQuery).

Z=0 is the TOP face of the switch plate. Heights are for a full-height MX
switch: 3.3 pins + 5.0 to PCB + 6.6 housing + 3.6 stem = 18.5 mm, the total
height on the Cherry MX2A datasheet. Clones vary, so check with calipers.
"""
import cadquery as cq

CUTOUT = 14.0            # mm - nominal square plate cutout
PLATE_T = 1.5            # mm - plate thickness the clips grip
HOUSING_W = 15.7         # mm - housing flange above the plate
HOUSING_ABOVE = 6.6      # mm - plate top to housing top
STEM_ABOVE = 10.2        # mm - plate top to stem top, released
BELOW_PLATE = 8.3        # mm - plate top to pin tips
TRAVEL = 4.0             # mm - full stem travel


def cutout(clearance=0.05, plate_t=PLATE_T, bed_chamfer=0.3):
    """Solid to subtract from a plate spanning Z=-plate_t..0.

    bed_chamfer relieves elephant's foot when the plate's underside is the
    first printed layer.
    """
    w = CUTOUT + 2 * clearance
    hole = cq.Workplane("XY").workplane(offset=-plate_t - 1).rect(w, w).extrude(plate_t + 2)
    if bed_chamfer:
        flare = (cq.Workplane("XY").workplane(offset=-plate_t)
                 .rect(w + 2 * bed_chamfer, w + 2 * bed_chamfer)
                 .workplane(offset=bed_chamfer).rect(w, w).loft(combine=True))
        hole = hole.union(flare)
    return hole


def envelope(pressed=0.0):
    """Space the switch occupies, stem pushed down by `pressed` mm."""
    below = cq.Workplane("XY").rect(CUTOUT, CUTOUT).extrude(-BELOW_PLATE)
    housing = cq.Workplane("XY").rect(HOUSING_W, HOUSING_W).extrude(HOUSING_ABOVE)
    stem = (cq.Workplane("XY").workplane(offset=HOUSING_ABOVE)
            .rect(6.0, 6.0).extrude(STEM_ABOVE - pressed - HOUSING_ABOVE))
    return below.union(housing).union(stem)
