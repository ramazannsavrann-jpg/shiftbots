"""Objective markers 1-6, two styles (sci-fi hex, fantasy rune stone). 40 mm, no supports. build123d."""
import os, json
from build123d import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl"); os.makedirs(OUT, exist_ok=True)

def scifi(n):
    base = Cylinder(20, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    base = chamfer(base.edges().group_by(Axis.Z)[-1], 0.8)
    ring = extrude(RegularPolygon(17, 6) - RegularPolygon(14.5, 6), 2.2).moved(Location((0, 0, 3)))
    plate = extrude(RegularPolygon(14.5, 6), 0.8).moved(Location((0, 0, 3)))
    num = extrude(Text(str(n), 16, font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", align=(Align.CENTER, Align.CENTER)), 2.0).moved(Location((0, 0, 3.8)))
    part = base + ring + plate + num
    for k in range(6):                                   # rim notches (surface only)
        part -= Box(2.2, 3.0, 1.2).moved(Location((0, 0, 3), (0, 0, 1), k * 60 + 30) * Location((18.6, 0, 0)))
    for k in range(6):                                   # bolts on hex corners
        part += Cylinder(1.1, 0.7, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 5.2), (0, 0, 1), k * 60) * Location((15.75, 0, 0)))
    return part

def fantasy(n):
    base = Cylinder(20, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    base = fillet(base.edges().group_by(Axis.Z)[-1], 1.2)
    stone = extrude(RegularPolygon(13, 8), 4, taper=12).moved(Location((0, 0, 2.9)))
    num = extrude(Text(str(n), 13, font_path="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", align=(Align.CENTER, Align.CENTER)), 1.4).moved(Location((0, 0, 6.8)))
    part = base + stone + num
    for k in range(10):                                  # cobble grooves on the base top
        part -= Box(7, 0.8, 0.9).moved(Location((0, 0, 3), (0, 0, 1), k * 36) * Location((16.2, 0, 0)))
    return part

rep = {}
for style, fn in (("scifi", scifi), ("fantasy", fantasy)):
    for n in range(1, 7):
        p = fn(n)
        f = f"{OUT}/marker_{style}_{n}.stl"; export_stl(p, f)
        rep[f"{style}_{n}"] = {"solids": len(p.solids()), "volume_mm3": round(p.volume, 1), "bbox": [round(v, 1) for v in p.bounding_box().size]}
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1); print(rep)
