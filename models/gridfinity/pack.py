"""Gridfinity Workshop Pack (Savranne Studio): storage bins with scoop + label tab, and tool holders.
All bins: standard Gridfinity base (42 mm grid, 7 mm units), stacking lip, no supports."""
import os, sys, json, math
sys.path.insert(0, "/home/claude/shiftbots/system")
from build123d import *
from gridfinity import bin_body, P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl_pack"); os.makedirs(OUT, exist_ok=True)
FLOOR = 7.0          # inside floor height (above the base profile)
WALL = 1.2


def storage_bin(nx, ny, units, scoop=True, tab=True):
    body, W, D, H = bin_body(nx, ny, units)
    iw, idp = W - 2 * WALL, D - 2 * WALL
    cav = Pos(0, 0, FLOOR) * extrude(RectangleRounded(iw, idp, 2.6), H + 5 - FLOOR)
    body -= cav
    if scoop:   # 45-deg ramp at the front so small parts slide out
        r = min(12.0, (H - FLOOR) * 0.6)
        prof = Plane.YZ * Polygon((-idp / 2, FLOOR), (-idp / 2 + r, FLOOR), (-idp / 2, FLOOR + r), align=None)
        body += extrude(prof, iw / 2, both=True)
    if tab:     # label tab on the back wall, 45-deg underside (prints without supports)
        t = 12.0
        prof = Plane.YZ * Polygon((idp / 2, H - 0.5), (idp / 2 - t, H - 0.5), (idp / 2, H - 0.5 - t), align=None)
        body += extrude(prof, iw / 2, both=True)
    return body


def hole_holder(nx, ny, units, d, depth, kind="round", pitch=None, label=""):
    body, W, D, H = bin_body(nx, ny, units, lip=True)
    top = H
    block_top = top - 0.0
    pitch = pitch or (d + 3.0)
    cols = int((W - 6) // pitch); rows = int((D - 6) // pitch)
    for i in range(cols):
        for j in range(rows):
            x = (i - (cols - 1) / 2) * pitch; y = (j - (rows - 1) / 2) * pitch
            if kind == "round":
                cut = Pos(x, y, block_top - depth) * Cylinder(d / 2, depth + 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
                cut += Pos(x, y, block_top - 1.0) * Cylinder(d / 2 + 0.6, 7, align=(Align.CENTER, Align.CENTER, Align.MIN))  # chamfer-ish lead-in
            else:   # hex (across flats = d)
                cut = Pos(x, y, block_top - depth) * extrude(RegularPolygon(d / math.sqrt(3), 6), depth + 6)
            body -= cut
    return body, cols * rows


def slot_holder(nx, ny, units, slot_w, slot_l, depth, pitch):
    body, W, D, H = bin_body(nx, ny, units)
    n = int((D - 8) // pitch)
    for j in range(n):
        y = (j - (n - 1) / 2) * pitch
        body -= Pos(0, y, H - depth) * Box(slot_l, slot_w, depth + 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body, n


items = {}
for (nx, ny, u) in ((1, 1, 3), (2, 1, 3), (2, 2, 3), (3, 1, 3), (3, 2, 3), (1, 1, 6), (2, 1, 6), (2, 2, 6)):
    items[f"bin_{nx}x{ny}x{u}u"] = storage_bin(nx, ny, u)
items["holder_AA_2x1"], _ = hole_holder(2, 1, 6, 14.9, 30, pitch=17.5)
items["holder_AAA_2x1"], _ = hole_holder(2, 1, 6, 10.9, 28, pitch=13.5)
items["holder_18650_2x1"], _ = hole_holder(2, 1, 6, 18.9, 34, pitch=21.5)
items["holder_hexbits_2x1"], _ = hole_holder(2, 1, 4, 6.75, 12, kind="hex", pitch=10.0)
items["holder_screwdrivers_2x1"], _ = hole_holder(2, 1, 6, 13.0, 34, pitch=16.0)
items["holder_sdcards_1x1"], _ = slot_holder(1, 1, 4, 2.8, 25.0, 20, 5.5)
items["holder_microsd_1x1"], _ = slot_holder(1, 1, 3, 1.6, 11.6, 9, 3.6)

rep = {}
for name, part in items.items():
    f = f"{OUT}/{name}.stl"; export_stl(part, f, tolerance=0.02, angular_tolerance=0.2)
    rep[name] = {"solids": len(part.solids()), "volume_cm3": round(part.volume / 1000, 1),
                 "bbox": [round(v, 1) for v in part.bounding_box().size]}
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1)
print(json.dumps(rep))
