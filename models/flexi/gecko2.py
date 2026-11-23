"""Flexi Gecko v2 - print-in-place articulated lizard (Savranne Studio original).

Joint = vertical BARREL KNUCKLE in a C-CLAMP (classic print-in-place hinge):
  segment k   : rear knuckle, solid of revolution r0 -> rmax (45 deg) -> r0
  segment k+1 : front clamp disc (radius Rc) with a barrel-shaped hole (knuckle
                offset by C) and a wedge opening for segment k's neck.
The barrel is captured vertically and the clamp wraps >180 deg, so nothing falls
apart. Clamp discs are centred on the pins and spaced 2*Rc+GAP apart, so the
clearance between neighbours is constant at every angle.
Units mm. Output: stl/flexi_gecko.stl (+ report.json)
"""
import json, math, os
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, JoinType

SEG = 64
C = 0.35          # normal clearance in the joint
GAP = 0.5         # gap between neighbouring clamp discs
BIG = 400.0
THETA = 35        # designed yaw range per joint (+/-)


def ground(m):
    return m ^ M.cube([BIG, BIG, BIG]).translate([-BIG / 2, -BIG / 2, 0])


def half_ell(cx, cy, rx, ry, rz, rot=0.0, segs=SEG):
    return ground(M.sphere(1.0, segs).scale([rx, ry, rz]).rotate([0, 0, rot]).translate([cx, cy, 0]))


def capsule_flat(p, q, r, rz):
    a = M.sphere(1.0, 24).scale([r, r, rz]).translate([p[0], p[1], 0])
    b = M.sphere(1.0, 24).scale([r, r, rz]).translate([q[0], q[1], 0])
    return ground(M.batch_hull([a, b]))


def jd(s, H):
    r0 = 1.7 * s
    b = min(1.5 * s, H / 2 - 0.6)           # bulge (45 deg) height
    rmax = r0 + b
    Rc = rmax + C + 1.7 * s                 # clamp disc radius
    return r0, b, rmax, Rc


def knuckle_profile(r0, b, H):
    return CS([[(0, 0), (r0, 0), (r0 + b, b), (r0 + b, H - b), (r0, H), (0, H)]])


def knuckle(x, s, H):
    r0, b, rmax, Rc = jd(s, H)
    k = M.revolve(knuckle_profile(r0, b, H), SEG)
    cap = M.sphere(1.0, SEG).scale([r0, r0, 1.1 * s]).translate([0, 0, H - 0.01])
    cap = cap ^ M.cube([20, 20, 5]).translate([-10, -10, H - 0.01])
    return (k + cap).translate([x, 0, 0])


def knuckle_hole(x, s, H):
    r0, b, rmax, Rc = jd(s, H)
    o = knuckle_profile(r0, b, H).offset(C, JoinType.Miter) ^ CS.square([BIG, H + 4]).translate([0, -2])
    up = M.cylinder(30, r0 + C, r0 + C, SEG).translate([0, 0, H - b])      # open above the knuckle (cap stays free)
    return (M.revolve(o, SEG) + up).translate([x, 0, 0])


def clamp(x, s, H, Hj, top_chamfer=1.2):
    """Domed body disc: vertical side to 50 % height, then a quarter-ellipse to the top."""
    r0, b, rmax, Rc = jd(s, Hj)
    zs = H * 0.5
    pts = [(0, 0), (Rc, 0), (Rc, zs)]
    for i in range(1, 12):
        a = math.radians(90 * i / 12)
        pts.append((Rc * (0.45 + 0.55 * math.cos(a)), zs + (H - zs) * math.sin(a)))
    pts += [(Rc * 0.45, H), (0, H)]
    return M.revolve(CS([pts]), SEG).translate([x, 0, 0])


def wedge(x, s, H, wn):
    """Opening of the clamp toward +x for the neck of the segment in front."""
    r0, b, rmax, Rc = jd(s, H)
    r_in = rmax + C
    half = math.degrees(math.asin(min(0.99, (wn / 2 + C) / r_in))) + THETA + 5
    R = Rc + 2
    pts = [(0, 0)] + [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
                      for a in np.linspace(-half, half, 24)]
    return CS([pts]).extrude(H + 4).translate([x, 0, -2]), half


def neck(x_from, x_knuckle, s, H, wn):
    """Mid-band near the knuckle (clear of the clamp lips), full height further out."""
    r0, b, rmax, Rc = jd(s, H)
    x1 = x_knuckle + rmax + C + 0.25
    mid = M.cube([x1 - x_knuckle + 0.01, wn, H - 2 * b]).translate([x_knuckle, -wn / 2, b])
    hn = H - b                                    # neck sits lower than the domes
    full = M.cube([x_from - x1, wn, hn - wn / 2]).translate([x1, -wn / 2, 0])
    full = full + M.cylinder(x_from - x1, wn / 2, wn / 2, 24).rotate([0, 90, 0]).translate([x1, 0, hn - wn / 2])
    return mid + full


def leg(cx, side, fwd, s=1.0):
    sg = 1 if side > 0 else -1
    hip = (cx, sg * 3)
    knee = (cx + 1.0 * fwd * s, sg * 13 * s)
    foot = (cx + 5 * fwd * s, sg * 19.5 * s)
    m = capsule_flat(hip, knee, 2.6 * s, 4.2 * s) + capsule_flat(knee, foot, 2.4 * s, 3.3 * s)
    base = math.atan2(foot[1] - knee[1], foot[0] - knee[0])
    for a in (-0.95, -0.32, 0.32, 0.95):
        ang = base + a
        tip = (foot[0] + 5.5 * s * math.cos(ang), foot[1] + 5.5 * s * math.sin(ang))
        m = m + capsule_flat(foot, tip, 1.0 * s, 1.9 * s) + half_ell(tip[0], tip[1], 2.0 * s, 2.0 * s, 1.8 * s, segs=32)
    return m


def head(cx):
    h = ground(M.batch_hull([M.sphere(1.0, SEG).scale([12.5, 10.5, 8.5]).translate([cx, 0, 0]),
                             M.sphere(1.0, SEG).scale([7, 8, 6.2]).translate([cx + 9, 0, 0])]))
    for sg in (1, -1):
        h = h + M.sphere(4.0, 48).translate([cx + 2.5, sg * 6.6, 6.2])                 # eyes
        h = h - M.cube([1.3, 3, 5.6]).translate([cx + 5.0, sg * 9.8 - 1.5, 3.6])       # slit pupils
        h = h - M.sphere(0.8, 12).translate([cx + 15.3, sg * 2.4, 4.4])                # nostrils
    # smile: shallow groove around the snout (outer skin only)
    grv = M.cube([18, 40, 0.9]).translate([cx + 1, -20, 2.3])
    h = h - (grv - ground(M.batch_hull([M.sphere(1.0, SEG).scale([11.7, 9.7, 7.7]).translate([cx, 0, 0]),
                                        M.sphere(1.0, SEG).scale([6.2, 7.2, 5.4]).translate([cx + 9, 0, 0])])))
    return h


def dorsal(cx, s, H, Rc):
    """Low rounded scute on top of a clamp disc (sits on the clamp ring, not the knuckle)."""
    r0, b, rmax, Rc_ = jd(s, H)
    ring_mid = (rmax + C + Rc) / 2
    m = None
    for sg in (1, -1):
        e = half_ell(cx, sg * ring_mid, 1.1 * s, 1.1 * s, 1.0).translate([0, 0, H - 0.6])
        m = e if m is None else m + e
    return m


# segment table: name, joint scale s, height H, legs
SEGS = [("head", 1.0, 8.0, None),
        ("neck", 1.0, 7.5, None),
        ("b1", 1.12, 8.5, "front"),
        ("b2", 1.2, 8.8, None),
        ("b3", 1.2, 8.8, None),
        ("b4", 1.12, 8.5, "rear"),
        ("t1", 1.0, 7.6, None),
        ("t2", 0.92, 7.0, None),
        ("t3", 0.86, 6.4, None),
        ("t4", 0.8, 5.9, None),
        ("t5", 0.76, 5.4, None),
        ("t6", 0.72, 5.0, None),
        ("t7", 0.7, 4.6, None),
        ("tip", 0.68, 4.3, None)]


def build(segs=None, head_fn=None, extra_fn=None, head_rear=12.5, tip_len=9):
    SEGS = segs or globals()["SEGS"]
    parts, pins = [], []
    head_cx = 14.0
    cur = (head_fn or head)(head_cx)
    # joint k sits inside clamp of segment k+1; pin x positions
    x_prev_pin = None
    for i in range(1, len(SEGS)):
        name, s, H, legs = SEGS[i]
        Hj = min(H, SEGS[i - 1][2])
        r0, b, rmax, Rc = jd(s, Hj)
        wn = 2 * r0 * 0.95
        if i == 1:
            pin = head_cx - head_rear - Rc + 1.0           # clamp just behind the head (wedge faces the head)
        else:
            Rc_prev = jd(SEGS[i - 1][1], min(SEGS[i - 1][2], SEGS[i - 2][2]))[3]
            pin = x_prev_pin - (Rc_prev + Rc + GAP)
        # front segment gets knuckle + neck
        if x_prev_pin is None:
            front_attach = head_cx - 6
        else:
            pr0, pb, prmax, pRc = jd(SEGS[i - 1][1], min(SEGS[i - 1][2], SEGS[i - 2][2]))
            front_attach = x_prev_pin - (prmax + C + pRc) / 2      # into own clamp ring, not its hole
        cur = cur + knuckle(pin, s, Hj) + neck(front_attach, pin, s, Hj, wn)
        parts.append(cur)
        pins.append(pin)
        # rear segment starts with the clamp
        w, half = wedge(pin, s, Hj, wn)
        nxt = clamp(pin, s, H, Hj)
        if legs in ("front", "rear"):
            for side in (1, -1):
                nxt = nxt + leg(pin, side, 1 if legs == "front" else -1, s=1.0)
        if extra_fn and legs:
            nxt = extra_fn(nxt, legs, pin, s, H, Rc)
        nxt = nxt - knuckle_hole(pin, s, Hj) - w
        if name == "tip":
            L = tip_len
            tip = ground(M.batch_hull([M.sphere(1.0, 32).scale([Rc * 0.5, Rc * 0.62, H * 0.75]).translate([pin - Rc + 1.0, 0, 0]),
                                       M.sphere(1.0, 16).scale([1.7, 1.7, 1.8]).translate([pin - Rc - L, 0, 0])]))
            nxt = nxt + (tip - knuckle_hole(pin, s, Hj))
        cur = nxt
        x_prev_pin = pin
    parts.append(cur)
    return parts, pins


def rot_about(m, c, a):
    return m.translate([-c[0], -c[1], 0]).rotate([0, 0, a]).translate([c[0], c[1], 0])


def pose(parts, pins, angles):
    parts = list(parts); P = [np.array([p, 0.0]) for p in pins]
    for k, a in enumerate(angles):
        if not a:
            continue
        c = P[k]
        for i in range(k + 1, len(parts)):
            parts[i] = rot_about(parts[i], c, a)
        r = math.radians(a); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        for i in range(k + 1, len(P)):
            P[i] = c + R @ (P[i] - c)
    return parts, P


def validate(parts, pins, curl, sweep=THETA, step=5):
    """Sweep each joint over its full designed range (-sweep..+sweep about straight)."""
    rep = {"joints": [], "ok": True}
    for k in range(len(pins)):
        a, b = parts[k], parts[k + 1]
        wv, wg = 0.0, 9.0
        for ang in list(range(-sweep, sweep + 1, step)):
            d = ang - curl[k]
            bb = rot_about(b, pins[k], d)
            wv = max(wv, (a ^ bb).volume()); wg = min(wg, a.min_gap(bb, 1.0))
        rep["joints"].append({"k": k, "max_int_vol": round(wv, 4), "min_gap": round(wg, 3)})
        if wv > 1e-6 or wg < C - 0.07:
            rep["ok"] = False
    g = 9.0
    for i in range(len(parts)):
        for j in range(i + 2, len(parts)):
            g = min(g, parts[i].min_gap(parts[j], 1.0))
    rep["nonadjacent_min_gap"] = round(g, 3)
    if g < C:
        rep["ok"] = False
    return rep


def save_stl(parts, path):
    import trimesh
    ms = []
    for p in parts:
        mm = p.to_mesh()
        ms.append(trimesh.Trimesh(np.array(mm.vert_properties)[:, :3], np.array(mm.tri_verts), process=False))
    t = trimesh.util.concatenate(ms); t.export(path); return t


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "stl"), exist_ok=True)
    parts, pins = build()
    curl = [float(x) for x in os.environ.get("CURL", "0,6,3,3,4,12,16,18,20,22,22,22,22").split(",")]
    curl = (curl + [0] * len(pins))[:len(pins)]
    parts, P = pose(parts, pins, curl)
    rep = validate(parts, P, curl, sweep=int(os.environ.get("SWEEP", THETA)), step=int(os.environ.get("STEP", 5)))
    t = save_stl(parts, os.path.join(here, "stl", "flexi_gecko.stl"))
    rep.update(size_mm=[round(float(x), 1) for x in t.extents], parts=len(parts),
               volume_cm3=round(sum(p.volume() for p in parts) / 1000, 2),
               genus=[p.genus() for p in parts])
    json.dump(rep, open(os.path.join(here, "stl", "report.json"), "w"), indent=1)
    print(json.dumps(rep))
