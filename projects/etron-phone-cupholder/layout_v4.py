"""Top layout on the outline measured in the car (console_outline.py), seen from above.
Replaces layout_v3.py, which used the LiDAR estimate. Frame: +X dash, +Y driver side."""
from pathlib import Path
from shapely.geometry import Point, box
from console_outline import gauge, top

# ===== PARAMETERS (mm) =====
wall = 2.0
cup_d, cup_x = 80.0, (-41.5, 41.5)
slot_w, slot_x = 17.0, (-92.0, 86.0)      # passenger-side slot; phone in its case is 14.8 thick, 14 was too tight
phone_x = (-104.0, -18.0)                 # phone/wallet pocket; the tray takes the rest toward the dash
corner = 4.0                              # pocket corner rounding

inside = top.buffer(-wall, join_style=2)
at = lambda p, x: p.intersection(box(x - .01, -200, x + .01, 200)).bounds
rnd = lambda p: p.buffer(-corner).buffer(corner)
slot_y = max(at(inside, x)[1] for x in slot_x)
slot = rnd(box(slot_x[0], slot_y, slot_x[1], slot_y + slot_w))
cup_y = slot_y + slot_w + wall + cup_d / 2
cups = [Point(x, cup_y).buffer(cup_d / 2, 64) for x in cup_x]
left = cup_y + cup_d / 2 + wall
phone = rnd(inside.intersection(box(phone_x[0], left, phone_x[1], 200)))
tray = rnd(inside.intersection(box(phone_x[1] + wall, left, 200, 200)))
parts = [slot, *cups, phone, tray]
for i, a in enumerate(parts):
    assert inside.buffer(0.02).contains(a), i
    assert all(a.distance(b) > wall - .01 for b in parts[i + 1:]), i

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    wid = lambda p, x: round(at(p, x)[3] - at(p, x)[1], 1)
    print("top", [round(v, 1) for v in top.bounds], "| cup y", round(cup_y, 1), "| left", round(left, 1))
    print("phone", round(phone.bounds[2] - phone.bounds[0]), "x", wid(phone, phone_x[0] + 8), "-", wid(phone, phone_x[1] - 6))
    print("tray", round(tray.bounds[2] - tray.bounds[0]), "long, widths", {x: wid(tray, x) for x in (0, 40, 70, 80, 90)})
    fig, ax = plt.subplots(figsize=(8, 10))
    def draw(p, **k): x, y = p.exterior.xy; ax.fill([-v for v in y], x, **k)
    draw(top, fc="#dcebf5", ec="#333", lw=2, label="new top")
    x, y = gauge.exterior.xy; ax.plot([-v for v in y], x, "--", c="#c0392b", lw=1.5, label="black gauge you printed")
    for p, c, t in ((slot, "#c9b6e4", "Passenger slot\n%d x %d" % (slot_x[1] - slot_x[0], slot_w)), (cups[1], "#9cc5e8", "Cup\nØ80"), (cups[0], "#9cc5e8", "Cup\nØ80"),
                    (phone, "#a8d5a2", "Phone /\nwallet"), (tray, "#f4c790", "Key /\nAirPods")):
        draw(p, fc=c, ec="#333"); q = p.centroid
        ax.text(-q.y, q.x, t, ha="center", va="center", fontsize=11, rotation=90 if p is slot else 0)
    ax.set_aspect("equal"); ax.grid(alpha=.2); ax.set_title("Top layout, from above: dash at top, driver on the left (mm)")
    ax.legend(loc="lower center", bbox_to_anchor=(.5, -.1), ncol=2, frameon=False)
    fig.savefig(Path(__file__).resolve().parents[2] / "build/etron-phone-cupholder/layout_v4.png", dpi=110, bbox_inches="tight")
