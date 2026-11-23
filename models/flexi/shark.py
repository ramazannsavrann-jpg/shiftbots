"""Flexi Shark - print-in-place articulated shark (Savranne Studio original).
Reuses the barrel-knuckle joint system from gecko2.py. Units mm."""
import json, math, os
from manifold3d import Manifold as M, CrossSection as CS
import gecko2 as g
import dragon as dr
from gecko2 import ground, half_ell, capsule_flat, SEG


def head(cx):
    body = M.sphere(1.0, SEG).scale([13, 10.5, 8.6]).translate([cx - 2, 0, 0])
    snout = M.sphere(1.0, SEG).scale([10, 7.5, 6.2]).translate([cx + 9, 0, 0])
    h = ground(M.batch_hull([body, snout]))
    for sg in (1, -1):
        h = h + M.sphere(1.9, 32).translate([cx + 8.5, sg * 6.3, 4.9])                 # eyes
        for i in range(5):                                                             # gill slits
            x = cx - 7.5 + i * 1.9
            h = h - M.cube([0.7, 4, 4.2]).rotate([0, 0, -8 * sg]).translate([x, sg * 9.6 - 2, 1.8])
    # toothy grin: a row of small triangular notches along the jaw line
    jaw = M.cube([24, 40, 0.9]).translate([cx + 0, -20, 2.0])
    inner = ground(M.batch_hull([M.sphere(1.0, SEG).scale([12.2, 9.7, 7.8]).translate([cx - 2, 0, 0]),
                                 M.sphere(1.0, SEG).scale([9.2, 6.7, 5.4]).translate([cx + 9, 0, 0])]))
    h = h - (jaw - inner)
    for sg in (1, -1):        # pectoral fins lying on the bed, swept back
        fin = ground(M.batch_hull([M.cylinder(3.2, 0.6, 0.6, 12).translate([cx - 4, sg * 7, 0]),
                                   M.cylinder(3.2, 0.6, 0.6, 12).translate([cx - 11, sg * 7, 0]),
                                   M.cylinder(1.6, 0.6, 0.6, 12).translate([cx - 15, sg * 22, 0])]))
        h = h + fin
    return h


def dorsal_fin(pin, Rc, H):
    """Tall swept dorsal fin standing on the clamp disc; 45 deg-safe profile."""
    prof = CS([[(-Rc * 0.8, 0), (Rc * 0.75, 0), (Rc * 0.1, 11.0), (-Rc * 1.0, 13.0), (-Rc * 0.5, 6.0)]])
    fin = prof.extrude(2.4).rotate([90, 0, 0]).translate([pin, 1.2, H - 0.8])
    return fin


def extras(nxt, tag, pin, s, H, Rc):
    if tag == "dorsal":
        nxt = nxt + dorsal_fin(pin, Rc, H)
    if tag == "pelvic":
        for sg in (1, -1):
            nxt = nxt + ground(M.batch_hull([M.cylinder(2.6, 0.6, 0.6, 12).translate([pin + 1, sg * Rc * 0.6, 0]),
                                              M.cylinder(2.6, 0.6, 0.6, 12).translate([pin - 3, sg * Rc * 0.6, 0]),
                                              M.cylinder(1.4, 0.6, 0.6, 12).translate([pin - 6, sg * (Rc + 7), 0])]))
    return nxt


SEGS = [("head", 1.0, 8.4, None),
        ("b1", 1.2, 8.6, None),
        ("b2", 1.25, 8.8, "dorsal"),
        ("b3", 1.2, 8.6, None),
        ("b4", 1.1, 8.0, "pelvic"),
        ("t1", 1.0, 7.4, None),
        ("t2", 0.92, 6.8, None),
        ("t3", 0.85, 6.2, None),
        ("t4", 0.8, 5.7, None),
        ("tip", 0.76, 5.3, None)]


def tail_fin(parts):
    """Crescent (heterocercal) tail fin on the tip, flat on the bed."""
    last = parts[-1]
    bb = last.bounding_box()
    x = bb[0] + 2.5
    fin = ground(M.batch_hull([M.cylinder(3.0, 0.6, 0.6, 12).translate([x + 2, 0, 0]),
                               M.cylinder(3.0, 0.6, 0.6, 12).translate([x - 3, 2, 0]),
                               M.cylinder(1.8, 0.6, 0.6, 12).translate([x - 13, 17, 0])]))
    fin = fin + ground(M.batch_hull([M.cylinder(3.0, 0.6, 0.6, 12).translate([x + 2, 0, 0]),
                                     M.cylinder(3.0, 0.6, 0.6, 12).translate([x - 3, -2, 0]),
                                     M.cylinder(1.8, 0.6, 0.6, 12).translate([x - 10, -11, 0])]))
    parts[-1] = last + fin
    return parts


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    parts, pins = g.build(SEGS, head, extras, head_rear=15.0, tip_len=6)
    parts = tail_fin(parts)
    curl = [float(x) for x in os.environ.get("CURL", "0,0,0,4,8,12,16,18,20").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = g.pose(parts, pins, curl)
    rep = dr.validate_full(parts, P, curl, sweep=35, step=5)
    t = g.save_stl(parts, os.path.join(here, "stl", "flexi_shark.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2))
    json.dump(rep, open(os.path.join(here, "stl", "report_shark.json"), "w"), indent=1)
    print(json.dumps(rep))
