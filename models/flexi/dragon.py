"""Flexi Dragon - print-in-place articulated dragon (Savranne Studio original).
Reuses the barrel-knuckle joint system from gecko2.py. Units mm."""
import json, math, os
import numpy as np
from manifold3d import Manifold as M
import gecko2 as g
from gecko2 import ground, half_ell, capsule_flat, SEG


def spike(p, q, r0, r1, h0, h1):
    a = M.sphere(1.0, 24).scale([r0, r0, h0]).translate([p[0], p[1], 0])
    b = M.sphere(1.0, 16).scale([r1, r1, h1]).translate([q[0], q[1], 0])
    return ground(M.batch_hull([a, b]))


def head(cx):
    skull = M.sphere(1.0, SEG).scale([10.5, 9.0, 8.2]).translate([cx, 0, 0])
    snout = M.sphere(1.0, SEG).scale([9.0, 6.0, 5.4]).translate([cx + 11, 0, 0])
    h = ground(M.batch_hull([skull, snout]))
    for sg in (1, -1):
        # brow ridge + eye
        h = h + M.sphere(1.0, 32).scale([4.2, 2.4, 2.2]).translate([cx + 3.0, sg * 5.2, 7.0])
        h = h + M.sphere(2.9, 40).translate([cx + 4.5, sg * 6.9, 5.4])
        h = h - M.cube([1.1, 3, 4.6]).translate([cx + 6.5, sg * 9.2 - 1.5, 3.3])
        h = h - M.sphere(0.9, 12).translate([cx + 19.2, sg * 2.4, 4.0])          # nostrils
        # swept-back horns lying on the bed (stay outside the neck clamp disc)
        h = h + spike((cx - 4, sg * 7.0), (cx - 14, sg * 12.5), 2.9, 0.9, 5.2, 1.6)
        h = h + spike((cx - 1, sg * 8.0), (cx - 7, sg * 13.0), 2.0, 0.8, 3.4, 1.3)
        # cheek frill spikes
        h = h + spike((cx + 6, sg * 7.0), (cx + 2, sg * 13.0), 1.6, 0.6, 2.6, 1.0)
    # mouth groove
    grv = M.cube([22, 40, 0.9]).translate([cx + 2, -20, 2.2])
    inner = ground(M.batch_hull([M.sphere(1.0, SEG).scale([9.7, 8.2, 7.4]).translate([cx, 0, 0]),
                                 M.sphere(1.0, SEG).scale([8.2, 5.2, 4.6]).translate([cx + 11, 0, 0])]))
    h = h - (grv - inner)
    return h


def wing(pin, sg, s):
    """Flat bat-wing on the bed: 3 finger bones + thin membrane, swept back."""
    sh = (pin + 1.0, sg * 5.0)
    elbow = (pin - 3.0, sg * 22.0)
    tips = [(pin - 6.0, sg * 47.0), (pin - 19.0, sg * 43.0), (pin - 27.0, sg * 33.0)]
    m = capsule_flat(sh, elbow, 2.3, 3.6)
    pts = [elbow] + tips + [(pin - 12.0, sg * 15.0)]
    # membrane: thin hulls between bones (1.4 mm)
    mem = None
    for a, b in zip(pts[1:-1], pts[2:]):
        tri = M.batch_hull([M.cylinder(1.4, 0.6, 0.6, 12).translate([p[0], p[1], 0]) for p in (elbow, a, b)])
        mem = tri if mem is None else mem + tri
    root = M.batch_hull([M.cylinder(1.4, 0.6, 0.6, 12).translate([p[0], p[1], 0]) for p in (elbow, tips[-1], pts[-1], sh)])
    mem = mem + root
    # scalloped trailing edge
    for a, b in zip(tips, tips[1:] + [pts[-1]]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        inward = (elbow[0] - mid[0], elbow[1] - mid[1]); n = math.hypot(*inward)
        c = (mid[0] - inward[0] / n * 4.6, mid[1] - inward[1] / n * 4.6)
        mem = mem - M.cylinder(4, 7.0, 7.0, 48).translate([c[0], c[1], -1])
    m = m + mem
    for t in tips:
        m = m + capsule_flat(elbow, t, 1.25, 2.4)
        m = m + spike(t, (t[0] + (t[0] - elbow[0]) * 0.12, t[1] + (t[1] - elbow[1]) * 0.12), 1.2, 0.4, 2.2, 0.8)
    return m


def extras(nxt, tag, pin, s, H, Rc):
    if tag == "wings":
        for sg in (1, -1):
            nxt = nxt + wing(pin, sg, s)
    if tag in ("spikes", "wings", "front", "rear"):
        pass
    return nxt


SEGS = [("head", 1.0, 8.0, None),
        ("neck1", 0.95, 7.2, None),
        ("neck2", 0.98, 7.4, None),
        ("neck3", 1.0, 7.6, None),
        ("b1", 1.12, 8.5, "front"),
        ("b1b", 1.16, 8.6, None),
        ("b2", 1.2, 8.8, "wings"),
        ("b3", 1.2, 8.8, None),
        ("b3b", 1.18, 8.7, None),
        ("b3c", 1.16, 8.6, None),
        ("b4", 1.12, 8.5, "rear"),
        ("t1", 1.0, 7.6, None),
        ("t2", 0.92, 7.0, None),
        ("t3", 0.86, 6.4, None),
        ("t4", 0.8, 5.9, None),
        ("t5", 0.76, 5.4, None),
        ("t6", 0.72, 5.0, None),
        ("t7", 0.7, 4.6, None),
        ("tip", 0.68, 4.3, None)]


def tail_spade(parts, pins):
    """Arrow-head spade on the tail tip."""
    last = parts[-1]
    bb = last.bounding_box()
    x = bb[0] + 1.0
    spade = ground(M.batch_hull([M.cylinder(2.2, 0.5, 0.5, 12).translate([x + 2, 0, 0]),
                                 M.cylinder(2.2, 0.5, 0.5, 12).translate([x - 2, 5.5, 0]),
                                 M.cylinder(2.2, 0.5, 0.5, 12).translate([x - 2, -5.5, 0]),
                                 M.cylinder(2.2, 0.5, 0.5, 12).translate([x - 9, 0, 0])]))
    spade = spade - M.cylinder(4, 2.6, 2.6, 24).translate([x - 4.5, 4.2, -1]) - M.cylinder(4, 2.6, 2.6, 24).translate([x - 4.5, -4.2, -1])
    parts[-1] = last + spade
    return parts


def validate_full(parts, pins, curl, sweep=35, step=5):
    rep = {"joints": [], "ok": True}
    for k in range(len(pins)):
        A = parts[0]
        for p in parts[1:k + 1]:
            A = A + p
        B = parts[k + 1]
        for p in parts[k + 2:]:
            B = B + p
        wv, wg = 0.0, 9.0
        sw = sweep[k] if isinstance(sweep, (list, tuple)) else sweep
        for ang in range(-sw, sw + 1, step):
            d = ang - curl[k]
            bb = g.rot_about(B, pins[k], d)
            wv = max(wv, (A ^ bb).volume()); wg = min(wg, A.min_gap(bb, 1.0))
        rep["joints"].append({"k": k, "range": sw, "max_int_vol": round(wv, 4), "min_gap": round(wg, 3)})
        if wv > 1e-6 or wg < g.C - 0.07:
            rep["ok"] = False
    return rep


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    parts, pins = g.build(SEGS, head, extras, head_rear=10.5, tip_len=6)
    parts = tail_spade(parts, pins)
    curl = [float(x) for x in os.environ.get("CURL", "0,-6,-6,-4,4,4,2,4,6,10,14,18,20,22,24,24,24,24").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = g.pose(parts, pins, curl)
    sw = [35] * len(P)
    names = [x[0] for x in SEGS]
    for k in range(len(P)):          # joints inside the winged torso are stiffer by design
        if names[k] in ("b2", "b3"):
            sw[k] = 25
    rep = validate_full(parts, P, curl, sweep=sw, step=int(os.environ.get("STEP", 5)))
    t = g.save_stl(parts, os.path.join(here, "stl", "flexi_dragon.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2))
    json.dump(rep, open(os.path.join(here, "stl", "report_dragon.json"), "w"), indent=1)
    print(json.dumps(rep))
