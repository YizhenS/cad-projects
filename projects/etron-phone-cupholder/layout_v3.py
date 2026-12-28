"""v3 top layout sketch, seen from above. ESTIMATE until gauge gaps 1-13 are measured.
Frame: +X dash, +Y driver side (same as model.py)."""
from pathlib import Path
from shapely.geometry import Point, Polygon, box
from fit_gauge import scan

# ===== PARAMETERS (mm) =====
gap, wall = 3.0, 2.0              # gap to the console all around; wall thickness
rear_x = -112.0                   # stays clear of the armrest (photo: about -118 to -127)
cup_d, cup_x = 80.0, (-41.5, 41.5)
slot_w, slot_x = 14.0, (-92.0, 80.0)      # passenger-side slot
split_x = -8.0                    # phone/wallet pocket behind, key/AirPods tray in front

opening = Polygon(scan)
body = opening.buffer(-gap, join_style=2).intersection(box(rear_x, -200, 200, 200))
inside = body.buffer(-wall, join_style=2)
ys = lambda x: inside.intersection(box(x - .01, -200, x + .01, 200)).bounds
slot_y = max(ys(x)[1] for x in slot_x)
slot = box(slot_x[0], slot_y, slot_x[1], slot_y + slot_w)
cup_y = slot_y + slot_w + wall + cup_d / 2
cups = [Point(x, cup_y).buffer(cup_d / 2, 64) for x in cup_x]
left = cup_y + cup_d / 2 + wall
phone = inside.intersection(box(-95, left, split_x - wall / 2, 200))
tray = inside.intersection(box(split_x + wall / 2, left, 200, 200))
parts = [slot, *cups, phone, tray]
for i, a in enumerate(parts):
    assert inside.buffer(0.02).contains(a), i
    assert all(a.distance(b) > wall - .01 for b in parts[i + 1:]), i

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    wid = lambda p, x: (lambda b: b[3] - b[1])(p.intersection(box(x - .01, -200, x + .01, 200)).bounds)
    print("cup center y", round(cup_y, 1), "| slot", slot_x[1] - slot_x[0], "x", slot_w,
          "| phone pocket", round(phone.bounds[2] - phone.bounds[0]), "x", round(wid(phone, -94.9), 1), "-", round(wid(phone, -10), 1),
          "| tray length", round(tray.bounds[2] - tray.bounds[0]), "width at x=0/40/60", [round(wid(tray, x), 1) for x in (0, 40, 60)],
          "| largest straight tray rectangle to x=66:", round(tray.intersection(box(65.9, 0, 66.1, 200)).bounds[3] - left, 1))

    fig, ax = plt.subplots(figsize=(8, 9.5))
    def draw(p, **k): x, y = p.exterior.xy; ax.fill([-v for v in y], x, **k)
    draw(opening, fc="#ddd", ec="#888", ls="--", label="console opening (scan estimate)")
    draw(body, fc="#f7f1e6", ec="#333", lw=2, label="new top")
    for p, c, t in ((slot, "#c9b6e4", "Passenger slot\n172 x 14"), (cups[1], "#9cc5e8", "Cup\nØ80"), (cups[0], "#9cc5e8", "Cup\nØ80"),
                    (phone, "#a8d5a2", "Phone /\nwallet"), (tray, "#f4c790", "Key /\nAirPods")):
        draw(p, fc=c, ec="#333")
        q = p.centroid; ax.text(-q.y, q.x, t, ha="center", va="center", fontsize=11, rotation=90 if p is slot else 0)
    ax.set_aspect("equal"); ax.set_title("v3 layout, from above: dash at top, driver on the left (mm)\nEstimate only, until gaps 1-13 are measured")
    ax.legend(loc="lower center", bbox_to_anchor=(.5, -.13), ncol=2, frameon=False); ax.grid(alpha=.2)
    out = Path(__file__).resolve().parents[2] / "build/etron-phone-cupholder/layout_v3.png"
    fig.savefig(out, dpi=130, bbox_inches="tight")
