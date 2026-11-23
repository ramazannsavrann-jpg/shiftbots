"""Flexi Axolotl - print-in-place articulated axolotl (Savranne Studio original).
Reuses the barrel-knuckle joint system from gecko2.py. Units mm."""
import json, math, os
from manifold3d import Manifold as M
import gecko2 as g
import dragon as dr
from gecko2 import ground, half_ell, capsule_flat, SEG


def head(cx):
    h = ground(M.batch_hull([M.sphere(1.0, SEG).scale([11.5, 13.0, 8.4]).translate([cx, 0, 0]),
                             M.sphere(1.0, SEG).scale([7.5, 11.0, 6.4]).translate([cx + 6.5, 0, 0])]))
    for sg in (1, -1):
        h = h + M.sphere(2.9, 40).translate([cx + 6.5, sg * 7.8, 6.0])                  # small round eyes
        h = h - M.sphere(0.6, 12).translate([cx + 13.3, sg * 2.0, 4.6])               # nostrils
        # three feathery gill branches lying on the bed, swept back
        for ang, ln in ((62, 12.5), (100, 14.0), (138, 12.0)):          # fan of 3 gill stalks
            a = math.radians(ang)
            base = (cx - 4.0, sg * 9.0)
            dx, dy = math.cos(a), math.sin(a) * sg
            tip = (base[0] + ln * dx, base[1] + ln * dy)
            h = h + capsule_flat(base, tip, 1.8, 3.4)
            for t in (0.3, 0.5, 0.7, 0.88):                                  # feathery fringe
                p = (base[0] + ln * t * dx, base[1] + ln * t * dy)
                for side in (1, -1):
                    nx, ny = -dy * side, dx * side
                    q = (p[0] + (nx * 0.8 + dx * 0.6) * 3.6, p[1] + (ny * 0.8 + dy * 0.6) * 3.6)
                    h = h + capsule_flat(p, q, 0.8, 1.9)
            h = h + half_ell(tip[0], tip[1], 1.9, 1.9, 2.8)
    # big smile
    smile = M.cylinder(0.9, 9.6, 9.6, 96).translate([cx + 4.6, 0, 2.6])
    smile = smile - M.cylinder(3.0, 8.7, 8.7, 96).translate([cx + 4.6, 0, 1.5])
    smile = smile ^ M.cube([20, 40, 6]).translate([cx + 4.6 + 3.0, -20, 0])
    h = h - smile
    return h


def stubby_leg(cx, side, fwd):
    sg = 1 if side > 0 else -1
    hip = (cx, sg * 3)
    foot = (cx + 1.5 * fwd, sg * 14.0)
    m = capsule_flat(hip, foot, 2.8, 4.0)
    base = math.atan2(foot[1] - hip[1], foot[0] - hip[0])
    for a in (-0.7, -0.23, 0.23, 0.7):
        ang = base + a
        tip = (foot[0] + 4.2 * math.cos(ang), foot[1] + 4.2 * math.sin(ang))
        m = m + capsule_flat(foot, tip, 1.0, 1.9) + half_ell(tip[0], tip[1], 1.5, 1.5, 1.6, segs=24)
    return m


def extras(nxt, tag, pin, s, H, Rc):
    if tag in ("afront", "arear"):
        for sg in (1, -1):
            nxt = nxt + stubby_leg(pin, sg, 1 if tag == "afront" else -1)
    return nxt


SEGS = [("head", 1.0, 8.0, None),
        ("neck", 1.0, 7.6, None),
        ("neck2", 1.1, 8.0, None),
        ("b1", 1.2, 8.6, "afront"),
        ("b2", 1.25, 8.8, None),
        ("b3", 1.25, 8.8, None),
        ("b4", 1.2, 8.6, "arear"),
        ("t1", 1.1, 8.0, None),
        ("t2", 1.0, 7.4, None),
        ("t3", 0.92, 6.8, None),
        ("t4", 0.85, 6.2, None),
        ("t5", 0.8, 5.7, None),
        ("tip", 0.76, 5.3, None)]


def tail_fin(parts):
    """Rounded paddle fin on the tail tip, flat on the bed."""
    last = parts[-1]
    bb = last.bounding_box()
    x = bb[0] + 2.0
    fin = ground(M.batch_hull([M.cylinder(2.0, 0.5, 0.5, 12).translate([x + 3, 0, 0]),
                               M.sphere(1.0, 32).scale([9, 6.5, 2.0]).translate([x - 7, 0, 0])]))
    for i in range(5):     # fin rays
        fin = fin + capsule_flat((x + 1, 0), (x - 13, (i - 2) * 2.6), 0.6, 2.7)
    parts[-1] = last + fin
    return parts


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    parts, pins = g.build(SEGS, head, extras, head_rear=11.5, tip_len=5)
    parts = tail_fin(parts)
    curl = [float(x) for x in os.environ.get("CURL", "0,-4,-2,0,2,6,12,18,22,24,24,24").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = g.pose(parts, pins, curl)
    rep = dr.validate_full(parts, P, curl, sweep=35, step=5)
    t = g.save_stl(parts, os.path.join(here, "stl", "flexi_axolotl.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2))
    json.dump(rep, open(os.path.join(here, "stl", "report_axolotl.json"), "w"), indent=1)
    print(json.dumps(rep))
