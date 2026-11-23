"""Flexi Gecko v3 - detailed print-in-place gecko (Savranne Studio original).
Same proven barrel-knuckle joints as gecko2 / dragon2. Detail pass: rows of round tubercles on every
segment (kept on the clamp ring, outside the knuckle hole, so the joint clearance is unchanged), a low
spine ridge, sculpted head (eyelid rings, brow, slit pupils, nostril rims, ear openings, head tubercles,
mouth line), jointed legs with elbow/knee bulges, splayed toes with lamella toe pads and tiny claws."""
import json, math, os
import numpy as np
from manifold3d import Manifold as M
import gecko2 as g
import dragon as d1
from dragon2 import dome_z
from gecko2 import ground, half_ell, capsule_flat, SEG


def tubercles(pin, s, H, Rc, rows=(0.2, 0.6, 0.93)):
    """Round gecko tubercles in staggered rows on the rear/side ring of the dome."""
    r0, b, rmax, _ = g.jd(s, H)
    rin = rmax + g.C + 0.6
    out = []
    for k, t in enumerate(rows):
        r = rin + (Rc - 0.7 - rin) * t
        rad = (0.95 - 0.2 * t) * s
        n = max(6, int(2 * math.pi * r / (2.5 * rad)))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
            if abs(math.atan2(math.sin(a), math.cos(a))) < math.radians(78):
                continue
            x, y = pin + r * math.cos(a), r * math.sin(a)
            z = dome_z(r, Rc, H)
            out.append(M.sphere(1.0, 14).scale([rad, rad, 0.75 * rad]).translate([x, y, z - 0.35 * rad]))
    return out


def spine(pin, s, H, Rc):
    """Low rounded ridge along the back on the rear half of the clamp ring."""
    r0, b, rmax, _ = g.jd(s, H)
    r1, r2 = rmax + g.C + 0.8, Rc - 0.8
    a = M.sphere(1.0, 16).scale([1.0 * s, 0.9 * s, 0.7]).translate([pin - r1, 0, dome_z(r1, Rc, H) - 0.3])
    b_ = M.sphere(1.0, 16).scale([1.0 * s, 0.9 * s, 0.7]).translate([pin - r2, 0, dome_z(r2, Rc, H) - 0.3])
    return M.batch_hull([a, b_])


def toe(foot, ang, L, s):
    tip = (foot[0] + L * math.cos(ang), foot[1] + L * math.sin(ang))
    m = capsule_flat(foot, tip, 0.95 * s, 1.9 * s)
    pad = M.sphere(1.0, 32).scale([2.3 * s, 1.9 * s, 1.0]).rotate([0, 0, math.degrees(ang)])
    pc = (tip[0] + 0.6 * math.cos(ang), tip[1] + 0.6 * math.sin(ang))
    pad = ground(pad.translate([pc[0], pc[1], 0.9]))
    # lamellae: 3 thin grooves across the top of the pad (top surface only, no overhang)
    for j in (-0.9, 0.0, 0.9):
        c = (pc[0] + j * math.cos(ang), pc[1] + j * math.sin(ang))
        cut = M.cube([0.35, 5.0, 2.0], center=True).rotate([0, 0, math.degrees(ang)]).translate([c[0], c[1], 1.9 + 1.0])
        pad = pad - cut
    m = m + pad
    cl = (pc[0] + 2.9 * s * math.cos(ang), pc[1] + 2.9 * s * math.sin(ang))
    m = m + ground(M.batch_hull([M.sphere(0.5, 10).translate([pc[0] + 1.6 * math.cos(ang), pc[1] + 1.6 * math.sin(ang), 0.5]),
                                 M.sphere(0.15, 6).translate([cl[0], cl[1], 0.2])]))
    return m


def leg3(cx, side, fwd, s=1.0):
    sg = 1 if side > 0 else -1
    hip = (cx, sg * 3)
    knee = (cx + 1.0 * fwd, sg * 13)
    foot = (cx + 5 * fwd, sg * 19.5)
    m = capsule_flat(hip, knee, 2.7, 4.3) + capsule_flat(knee, foot, 2.3, 3.3)
    m = m + half_ell(knee[0], knee[1], 3.0, 3.0, 4.5)
    for t in (0.35, 0.7):                                                    # tubercles on the upper leg
        p = (hip[0] + (knee[0] - hip[0]) * t, hip[1] + (knee[1] - hip[1]) * t)
        m = m + M.sphere(1.0, 12).scale([0.8, 0.8, 0.6]).translate([p[0], p[1], 3.9])
    base = math.atan2(foot[1] - knee[1], foot[0] - knee[0])
    m = m + half_ell(foot[0], foot[1], 2.6, 2.6, 2.9)                        # palm
    fan = ((-0.95, 4.0), (-0.38, 5.6), (0.18, 6.0), (0.72, 5.4), (1.12, 3.1))
    for a, L in (fan if sg * fwd < 0 else tuple((-x, l) for x, l in fan[::-1])):
        m = m + toe(foot, base + a, L, s)
    return m


def head3(cx):
    skull = M.sphere(1.0, SEG).scale([12.5, 10.5, 7.6]).translate([cx, 0, 1.4])
    snout = M.sphere(1.0, SEG).scale([9.0, 5.6, 3.6]).translate([cx + 10.0, 0, 1.2])
    foot = [M.sphere(1.0, SEG).scale([11.0, 9.0, 0.3]).translate([cx, 0, 0.3]),          # undercut jaw: 45 deg chamfer to the bed
            M.sphere(1.0, SEG).scale([7.8, 4.6, 0.3]).translate([cx + 10.0, 0, 0.3])]
    h = ground(M.batch_hull([skull, snout] + foot))
    for sg in (1, -1):
        # eyelid ring + big bulging eye with a vertical slit pupil (no hollow crescent)
        h = h + M.sphere(1.0, 48).scale([4.4, 3.6, 3.4]).translate([cx + 2.4, sg * 7.6, 4.6])
        h = h + M.sphere(2.75, 48).translate([cx + 2.6, sg * 8.4, 4.9])
        h = h - M.cube([0.7, 1.6, 3.4], center=True).translate([cx + 2.6, sg * 11.1, 4.9])
        # brow ridge (hull down to skull, <=45 deg)
        h = h + M.batch_hull([M.sphere(1.0, 20).scale([3.6, 1.4, 1.0]).translate([cx + 2.0, sg * 4.6, 8.6]),
                              M.sphere(1.0, 20).scale([3.0, 1.2, 0.8]).translate([cx + 1.5, sg * 4.0, 7.2])])
        # nostril slits cut into the snout
        h = h - M.cube([1.6, 0.6, 2.0], center=True).rotate([0, 0, sg * 25]).translate([cx + 14.2, sg * 2.4, 4.4])
        # ear opening behind the eye
        h = h - M.sphere(1.0, 20).scale([1.3, 1.0, 1.6]).translate([cx - 6.8, sg * 9.6, 3.6])
    # soft frontal ridge between the eyes (reads as a head shape, not dots)
    h = h + M.batch_hull([M.sphere(1.0, 24).scale([5.0, 2.6, 1.0]).translate([cx + 1.0, 0, 7.9]),
                          M.sphere(1.0, 24).scale([4.0, 2.0, 0.8]).translate([cx + 7.5, 0, 5.6])])
    # smile line
    grv = M.cube([19, 40, 0.8]).translate([cx + 1, -20, 2.3])
    h = h - (grv - ground(M.batch_hull([M.sphere(1.0, SEG).scale([11.8, 9.8, 6.9]).translate([cx, 0, 1.4]),
                                        M.sphere(1.0, SEG).scale([8.3, 4.9, 2.9]).translate([cx + 10.0, 0, 1.2])])))
    return h


def side_scales(pin, s, H, Rc):
    """Low pointed scale plates in one row each side of the spine, tips leaning back toward the tail."""
    r0, b, rmax, _ = g.jd(s, H)
    r = rmax + g.C + 0.5 * (Rc - rmax - g.C)
    out = []
    for deg in (125, 150, -150, -125):
        a = math.radians(deg)
        x, y = pin + r * math.cos(a), r * math.sin(a)
        z = dome_z(r, Rc, H)
        front = M.sphere(1.0, 14).scale([1.1 * s, 0.95 * s, 0.4]).translate([x + 0.5 * s, y, z - 0.22])
        tip = M.sphere(0.18, 6).translate([x - 1.6 * s, y + 0.25 * math.sin(a) * s, dome_z(min(Rc - 0.3, r + 0.6), Rc, H) - 0.15])
        out.append(M.batch_hull([front, tip]))
    return out


def extras(nxt, tag, pin, s, H, Rc):
    for t in side_scales(pin, s, H, Rc):
        nxt = nxt + t
    nxt = nxt + spine(pin, s, H, Rc)
    if tag in ("gfront", "grear"):
        for side in (1, -1):
            nxt = nxt + leg3(pin, side, 1 if tag == "gfront" else -1)
    return nxt


def tail_tip_scales(tip, pin):
    """Small pointed plates along the top of the tail-tip cone so it matches the scaled tail."""
    lo = tip.bounding_box()[0]
    for k, x in enumerate(np.linspace(pin - 6.5, lo + 1.6, 4)):
        sl = tip ^ M.cube([0.6, 1.2, 40]).translate([x - 0.3, -0.6, -1])
        if sl.is_empty():
            continue
        z = sl.bounding_box()[5]
        sz = 0.9 - 0.12 * k
        front = M.sphere(1.0, 12).scale([sz, 0.8 * sz, 0.35]).translate([x + 0.4, 0, z - 0.2])
        point = M.sphere(0.15, 6).translate([x - 1.4 * sz, 0, z - 0.25])
        tip = tip + M.batch_hull([front, point])
    return tip


SEGS = [("head", 1.0, 8.0, None),
        ("neck", 1.0, 7.5, "s"),
        ("b1", 1.12, 8.5, "gfront"),
        ("b2", 1.2, 8.8, "s"),
        ("b3", 1.2, 8.8, "s"),
        ("b4", 1.12, 8.5, "grear"),
        ("t1", 1.0, 7.6, "s"),
        ("t2", 0.92, 7.0, "s"),
        ("t3", 0.86, 6.4, "s"),
        ("t4", 0.8, 5.9, "s"),
        ("t5", 0.76, 5.4, "s"),
        ("t6", 0.72, 5.0, "s"),
        ("t7", 0.7, 4.6, "s"),
        ("tip", 0.68, 4.3, "s")]


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    parts, pins = g.build(SEGS, head3, extras, tip_len=8)
    parts[-1] = tail_tip_scales(parts[-1], pins[-1])
    curl = [float(x) for x in os.environ.get("CURL", "0,6,3,3,4,12,16,18,20,22,22,22,22").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = g.pose(parts, pins, curl)
    rep = d1.validate_full(parts, P, curl, sweep=[35] * len(P), step=int(os.environ.get("STEP", 5)))
    t = g.save_stl(parts, os.path.join(here, "stl", "flexi_gecko_v3.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2), genus=[p.genus() for p in parts])
    json.dump(rep, open(os.path.join(here, "stl", "report_gecko_v3.json"), "w"), indent=1)
    print(json.dumps(rep))
