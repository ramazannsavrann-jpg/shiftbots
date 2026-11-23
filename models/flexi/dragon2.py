"""Flexi Dragon v2 'Emberclaw' - detailed print-in-place articulated dragon (Savranne Studio original).
Same proven barrel-knuckle joints (gecko2). New: overlapping scale rows and a dorsal spike on every segment
(kept inside each segment's own clamp disc, so the joint clearance stays constant), sculpted head with jaw,
teeth, brow plates and swept horns, clawed legs, ribbed wings with veins and thumb claws, spade tail."""
import json, math, os
import numpy as np
from manifold3d import Manifold as M
import gecko2 as g
import dragon as d1
from gecko2 import ground, half_ell, capsule_flat, SEG

BIG = 400.0


def dome_z(r, Rc, H):
    """Top surface height of a gecko2 clamp disc at radius r."""
    zs = H * 0.5
    if r <= Rc * 0.45:
        return H
    c = (r / Rc - 0.45) / 0.55
    c = max(-1.0, min(1.0, c))
    return zs + (H - zs) * math.sin(math.acos(c))


def scales(pin, s, H, Rc):
    """Overlapping scale bumps on the rear and side ring of the dome (outside the knuckle hole)."""
    r0, b, rmax, _ = g.jd(s, H)
    rin = rmax + g.C + 0.6
    out = []
    rows = [rin + (Rc - 0.6 - rin) * t for t in (0.15, 0.55, 0.92)]
    for k, r in enumerate(rows):
        n = max(6, int(2 * math.pi * r / (2.6 * s)))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
            if abs(math.atan2(math.sin(a), math.cos(a))) < math.radians(80):     # front sector is the wedge/neck zone
                continue
            x, y = pin + r * math.cos(a), r * math.sin(a)
            z = dome_z(r, Rc, H)
            # scale plate: rounded front edge tapering to a point that points outward/back (like real scales)
            ua, va = math.cos(a), math.sin(a)
            front = M.sphere(1.0, 12).scale([1.1 * s, 1.1 * s, 0.45]).translate([x - ua * 0.6 * s, y - va * 0.6 * s, z - 0.25])
            point = M.sphere(0.2, 6).translate([x + ua * 1.5 * s, y + va * 1.5 * s, dome_z(min(Rc - 0.2, r + 1.5 * s), Rc, H) - 0.15])
            sc = M.batch_hull([front, point])
            out.append(sc)
    return out


def dorsal_spike(pin, s, H, Rc, h=None):
    """Backward-leaning spike on the rear ring (<= 40 deg lean, printable)."""
    r0, b, rmax, _ = g.jd(s, H)
    r = (rmax + g.C + Rc) / 2 + 0.3
    x = pin - r
    z = dome_z(r, Rc, H) - 0.4
    h = h or 4.2 * s
    base = M.sphere(1.0, 20).scale([1.9 * s, 1.1 * s, 0.6]).translate([x, 0, z])
    tipp = M.sphere(0.25 * s, 12).translate([x - h * 0.55, 0, z + h])
    return M.batch_hull([base, tipp])


def claw_leg(cx, side, fwd, s=1.0):
    sg = 1 if side > 0 else -1
    hip = (cx, sg * 3)
    knee = (cx + 1.0 * fwd, sg * 13)
    foot = (cx + 5 * fwd, sg * 19.5)
    m = capsule_flat(hip, knee, 2.8, 4.4) + capsule_flat(knee, foot, 2.3, 3.4)
    m = m + half_ell(knee[0], knee[1], 3.0, 3.0, 4.6)                     # knee joint bulge
    base = math.atan2(foot[1] - knee[1], foot[0] - knee[0])
    for a in (-0.75, 0.0, 0.75):
        ang = base + a
        tip = (foot[0] + 6.0 * math.cos(ang), foot[1] + 6.0 * math.sin(ang))
        m = m + capsule_flat(foot, tip, 1.15, 2.2)
        cl = (tip[0] + 2.4 * math.cos(ang), tip[1] + 2.4 * math.sin(ang))
        m = m + ground(M.batch_hull([M.sphere(1.0, 12).scale([1.0, 1.0, 1.6]).translate([tip[0], tip[1], 0]),
                                     M.sphere(0.25, 8).translate([cl[0], cl[1], 0.3])]))       # claw
    back = base + math.pi * 0.85                                            # dew claw
    dc = (foot[0] + 3.2 * math.cos(back), foot[1] + 3.2 * math.sin(back))
    m = m + ground(M.batch_hull([M.sphere(1.0, 12).scale([0.9, 0.9, 1.4]).translate([foot[0], foot[1], 0]),
                                 M.sphere(0.25, 8).translate([dc[0], dc[1], 0.3])]))
    return m


def wing2(pin, sg, s):
    """Ribbed bat wing: 4 finger bones, membrane 1.4 mm with vein ridges, scalloped edge, thumb claw."""
    sh = (pin + 1.0, sg * 5.0)
    elbow = (pin - 3.0, sg * 22.0)
    tips = [(pin - 6.0, sg * 47.0), (pin - 15.0, sg * 45.0), (pin - 22.0, sg * 39.5), (pin - 27.0, sg * 31.0)]
    root = (pin - 12.0, sg * 15.0)
    m = capsule_flat(sh, elbow, 2.4, 3.8) + half_ell(elbow[0], elbow[1], 3.0, 3.0, 4.2)
    pts = [elbow] + tips + [root]
    mem = None
    for a, b in zip(pts[1:-1], pts[2:]):
        tri = M.batch_hull([M.cylinder(1.4, 0.6, 0.6, 12).translate([p[0], p[1], 0]) for p in (elbow, a, b)])
        mem = tri if mem is None else mem + tri
    mem = mem + M.batch_hull([M.cylinder(1.4, 0.6, 0.6, 12).translate([p[0], p[1], 0]) for p in (elbow, tips[-1], root, sh)])
    for a, b in zip(tips, tips[1:] + [root]):                                # scallops
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        iv = (elbow[0] - mid[0], elbow[1] - mid[1]); n = math.hypot(*iv)
        c = (mid[0] - iv[0] / n * 4.4, mid[1] - iv[1] / n * 4.4)
        mem = mem - M.cylinder(4, 6.4, 6.4, 48).translate([c[0], c[1], -1])
    m = m + mem
    for i, t in enumerate(tips):
        m = m + capsule_flat(elbow, t, 1.35 - 0.08 * i, 2.6)                 # finger bones
        mid = ((elbow[0] + t[0]) / 2, (elbow[1] + t[1]) / 2)
        m = m + half_ell(mid[0], mid[1], 1.5, 1.5, 2.7)                      # knuckle
        m = m + d1.spike(t, (t[0] + (t[0] - elbow[0]) * 0.13, t[1] + (t[1] - elbow[1]) * 0.13), 1.25, 0.35, 2.4, 0.7)
    for a, b in zip(tips, tips[1:]):                                          # veins between bones
        va = (elbow[0] + (a[0] - elbow[0]) * 0.55, elbow[1] + (a[1] - elbow[1]) * 0.55)
        vb = (elbow[0] + (b[0] - elbow[0]) * 0.85, elbow[1] + (b[1] - elbow[1]) * 0.85)
        mm = ((va[0] + vb[0]) / 2, (va[1] + vb[1]) / 2)
        m = m + capsule_flat(va, mm, 0.45, 1.95) + capsule_flat(mm, vb, 0.4, 1.9)
    th = (elbow[0] + 4.5, elbow[1] + sg * 1.5)                               # thumb claw
    m = m + d1.spike(elbow, th, 1.6, 0.35, 3.6, 0.9)
    return m


def head2(cx):
    skull = M.sphere(1.0, SEG).scale([10.5, 9.2, 8.4]).translate([cx, 0, 0])
    snout = M.sphere(1.0, SEG).scale([10.0, 6.2, 5.6]).translate([cx + 11.5, 0, 0])
    jaw = M.sphere(1.0, SEG).scale([12.0, 6.6, 3.4]).translate([cx + 8.0, 0, 0])
    h = ground(M.batch_hull([skull, snout]) + jaw)
    for sg in (1, -1):
        # brow plate over the eye (overhang <= 45 deg: hull down to the skull)
        h = h + M.batch_hull([M.sphere(1.0, 24).scale([4.6, 2.2, 1.6]).translate([cx + 3.5, sg * 5.6, 7.6]),
                              M.sphere(1.0, 24).scale([4.0, 2.0, 1.0]).translate([cx + 3.0, sg * 5.0, 5.8])])
        h = h + M.sphere(2.6, 40).translate([cx + 5.2, sg * 6.9, 5.4])                   # eye
        h = h - M.cube([1.0, 3, 4.0]).translate([cx + 7.1, sg * 9.1 - 1.5, 3.6])          # slit pupil
        h = h - M.sphere(1.0, 16).translate([cx + 20.3, sg * 2.6, 4.2])                  # nostrils
        h = h + M.sphere(1.0, 16).scale([1.6, 1.2, 1.0]).translate([cx + 19.5, sg * 2.9, 4.6])   # nostril rims
        # teeth along the jaw line (small cones, pointing down onto the jaw = supported)
        for i in range(6):
            tx = cx + 9.0 + i * 2.2
            ty = sg * (5.2 - i * 0.35)
            h = h + M.batch_hull([M.sphere(0.7, 10).translate([tx, ty, 3.4]), M.sphere(0.15, 6).translate([tx, ty * 1.05, 2.0])])
        # horns lying on the bed: main swept horn + secondary horn + cheek spikes
        h = h + d1.spike((cx - 4, sg * 7.0), (cx - 15, sg * 12.5), 3.1, 0.9, 5.6, 1.6)
        h = h + d1.spike((cx - 1, sg * 8.0), (cx - 8, sg * 13.0), 2.1, 0.8, 3.6, 1.3)
        h = h + d1.spike((cx + 6, sg * 7.4), (cx + 1.5, sg * 13.5), 1.6, 0.5, 2.6, 0.9)
        h = h + d1.spike((cx + 9, sg * 6.6), (cx + 6.0, sg * 11.5), 1.3, 0.45, 2.0, 0.8)
    # mouth groove between jaw and upper snout
    grv = M.cube([22, 40, 0.8]).translate([cx + 4, -20, 3.0])
    inner = ground(M.batch_hull([M.sphere(1.0, SEG).scale([9.7, 8.4, 7.6]).translate([cx, 0, 0]),
                                 M.sphere(1.0, SEG).scale([9.2, 5.4, 4.8]).translate([cx + 11.5, 0, 0])]))
    h = h - (grv - inner)
    # crown ridge of small spikes on top of the skull, leaning back
    for i, (dx, hh) in enumerate(((-2, 3.2), (-6, 2.6))):
        x = cx + dx
        h = h + M.batch_hull([M.sphere(1.0, 16).scale([1.8, 1.0, 0.6]).translate([x, 0, 8.0]),
                              M.sphere(0.25, 8).translate([x - hh * 0.6, 0, 8.0 + hh])])
    # snout ridge scales
    for i in range(4):
        h = h + M.sphere(1.0, 14).scale([1.4, 1.1, 0.6]).translate([cx + 10 + i * 2.6, 0, 5.4 - i * 0.15])
    return h


def extras(nxt, tag, pin, s, H, Rc):
    for sc in scales(pin, s, H, Rc):
        nxt = nxt + sc
    nxt = nxt + dorsal_spike(pin, s, H, Rc, h=(5.2 if tag in ("dfront", "wings", "drear", "s2") else 4.0) * s)
    if tag in ("dfront", "drear"):
        for side in (1, -1):
            nxt = nxt + claw_leg(pin, side, 1 if tag == "dfront" else -1)
    if tag == "wings":
        for sg in (1, -1):
            nxt = nxt + wing2(pin, sg, s)
    return nxt


SEGS = [("head", 1.0, 8.0, None),
        ("neck1", 0.95, 7.2, "s"),
        ("neck2", 0.98, 7.4, "s"),
        ("neck3", 1.0, 7.6, "s"),
        ("b1", 1.12, 8.5, "dfront"),
        ("b1b", 1.16, 8.6, "s2"),
        ("b2", 1.2, 8.8, "wings"),
        ("b3", 1.2, 8.8, "s2"),
        ("b3b", 1.18, 8.7, "s2"),
        ("b3c", 1.16, 8.6, "s2"),
        ("b4", 1.12, 8.5, "drear"),
        ("t1", 1.0, 7.6, "s"),
        ("t2", 0.92, 7.0, "s"),
        ("t3", 0.86, 6.4, "s"),
        ("t4", 0.8, 5.9, "s"),
        ("t5", 0.76, 5.4, "s"),
        ("t6", 0.72, 5.0, "s"),
        ("t7", 0.7, 4.6, "s"),
        ("tip", 0.68, 4.3, "s")]


def tail_spade2(parts):
    last = parts[-1]
    bb = last.bounding_box(); x = bb[0] + 1.0
    sp = ground(M.batch_hull([M.cylinder(2.4, 0.5, 0.5, 12).translate([x + 2, 0, 0]),
                              M.cylinder(2.4, 0.5, 0.5, 12).translate([x - 3, 6.5, 0]),
                              M.cylinder(2.4, 0.5, 0.5, 12).translate([x - 3, -6.5, 0]),
                              M.cylinder(2.0, 0.4, 0.4, 12).translate([x - 11, 0, 0])]))
    sp = sp - M.cylinder(4, 2.8, 2.8, 24).translate([x - 5.2, 4.8, -1]) - M.cylinder(4, 2.8, 2.8, 24).translate([x - 5.2, -4.8, -1])
    sp = sp + capsule_flat((x + 1, 0), (x - 9.5, 0), 0.8, 3.4)                # centre rib
    for sg in (1, -1):
        sp = sp + capsule_flat((x - 1, 0), (x - 3.5, sg * 5.5), 0.55, 2.9)
    parts[-1] = last + sp
    return parts


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    parts, pins = g.build(SEGS, head2, extras, head_rear=10.5, tip_len=6)
    parts = tail_spade2(parts)
    curl = [float(x) for x in os.environ.get("CURL", "0,-6,-6,-4,4,4,2,4,6,10,14,18,20,22,24,24,24,24").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = g.pose(parts, pins, curl)
    sw = [35] * len(P)
    names = [x[0] for x in SEGS]
    for k in range(len(P)):
        if names[k] in ("b2", "b3"):
            sw[k] = 25
        if names[k] == "b3b":
            sw[k] = 30
    rep = d1.validate_full(parts, P, curl, sweep=sw, step=int(os.environ.get("STEP", 5)))
    t = g.save_stl(parts, os.path.join(here, "stl", "flexi_dragon_v2.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2))
    json.dump(rep, open(os.path.join(here, "stl", "report_dragon_v2.json"), "w"), indent=1)
    print(json.dumps(rep))
