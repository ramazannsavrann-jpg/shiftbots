"""ShiftBot T-05 "Sirocco Mk2": vehicle-first hybrid. Research result (2026-12-13): commercial transforming toys are
designed vehicle mode FIRST and then reversed into the robot; our earlier families did the opposite (robot skeleton
first), so the robot always showed through in vehicle mode (split leg boxes, bare limbs, boxy primitives).

Method:
  1. one continuous, sculpted buggy body is modelled as a signed-distance field (smooth unions = fillets, rolled
     fender lips, soft chamfers) in VEHICLE coordinates (= print pose of the core);
  2. the body is cut into snap-on armour shells along panel seams that follow the robot's part boundaries
     (hood/deck = torso, fender arches = torso/shins, side pods = forearms, engine deck = thighs, tail = feet);
  3. each shell = body ^ region - every core part - joint keep-outs - wheel clearances, attached to its part;
     the factory sweeps every joint WITH the armour, so the shells can never collide while transforming.
The mechanical core is T-04's (shell_t04 with CORE_ONLY): print-in-place hinges, click detents, spinning wheels.
"""
import math, os, sys, hashlib, pickle
import numpy as np
from manifold3d import Manifold as M, Mesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S
from skeleton import box
import shell_t04 as T4
from shell_t01 import cylx
from shell_t04 import tube, zone
from shell_t03 import cyl_y

ZONES = T4.ZONES
WHEEL_JOINTS = T4.WHEEL_JOINTS
WHEELS = T4.WHEELS
ARMOR = {}
WR = T4.WR
WR5 = 19.0                              # pass B: tyres +12 % (critics: wheels too small for a desert racer)
PROPORTIONS = dict(T4.PROPORTIONS, T_Z=24.0, WHEEL_R=WR5)
RES = float(os.environ.get("SDF_RES", 0.36))
SDF_VERSION = "t05-v2"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sdf_cache")

WYF, WYB, WZ = 114.0, 21.0, WR5        # front / rear wheel centres (y), axle height


# ------------------------------------------------------------------ scalar SDF toolkit (mm)
def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def sbox(x, y, z, c, h, r=0.0):
    qx, qy, qz = abs(x - c[0]) - h[0] + r, abs(y - c[1]) - h[1] + r, abs(z - c[2]) - h[2] + r
    o = math.sqrt(max(qx, 0) ** 2 + max(qy, 0) ** 2 + max(qz, 0) ** 2)
    return o + min(max(qx, qy, qz), 0.0) - r


def sd_poly(px, py, pts):
    """Signed distance to a closed 2D polygon (negative inside)."""
    d = (px - pts[0][0]) ** 2 + (py - pts[0][1]) ** 2
    s = 1.0
    n = len(pts)
    j = n - 1
    for i in range(n):
        ex, ey = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        wx, wy = px - pts[i][0], py - pts[i][1]
        t = max(0.0, min(1.0, (wx * ex + wy * ey) / (ex * ex + ey * ey)))
        bx, by = wx - ex * t, wy - ey * t
        d = min(d, bx * bx + by * by)
        c1, c2, c3 = py >= pts[i][1], py < pts[j][1], ex * wy > ey * wx
        if (c1 and c2 and c3) or (not c1 and not c2 and not c3):
            s = -s
        j = i
    return s * math.sqrt(d)


# side profile of the body (y, z): tail, engine deck, hip step, armoured deck, cowl, hood, nose
PROFILE = [(0.6, 7.0), (0.6, 23.6), (2.6, 27.0), (40.0, 28.4), (68.0, 28.9), (70.6, 31.2), (95.0, 32.2), (117.0, 33.0),
           (124.0, 31.6), (137.6, 25.2), (139.6, 19.0), (139.6, 7.0)]


def half_width(y):
    if y > 128.0:
        return 25.3 - (y - 128.0) * 0.22
    return 25.3


def body(x, y, z):
    """The whole vehicle body (no wheels), right-left symmetric. Negative inside."""
    ax = abs(x)
    tub = smax(sd_poly(y, z, PROFILE), ax - half_width(y), 2.2)
    # armoured sensor deck on the torso (robot: chest plate): soft-chamfered plateau
    deck = sbox(ax, y, z, (0.0, 106.5, 33.0), (13.6, 11.5, 2.6), 1.4)
    tub = smin(tub, deck, 1.6)
    # hood power bulge + intake mouth
    bulge = sbox(ax, y, z, (0.0, 128.0, 30.6), (8.0, 8.5, 2.4), 2.0)
    tub = smin(tub, bulge, 2.5)
    tub = smax(tub, -sbox(ax, y, z, (0.0, 137.2, 31.0), (5.8, 1.6, 0.9), 0.5), 0.5)
    # front fender: wide flared arch over the front wheel + shelf blending into the body side
    dy, dz = y - WYF, z - WZ
    r = math.hypot(dy, dz)
    arch = smax(max(r - (WR5 + 5.0), WR5 + 1.9 - r), abs(ax - 41.4) - 5.6, 0.8)
    arch = smax(arch, WR5 + 8.5 - z, 2.4)
    lip = smax(math.hypot(r - (WR5 + 3.6), ax - 47.0) - 1.3, WR5 + 8.5 - z, 2.4)
    shelf = sbox(ax, y, z, (31.0, WYF + 1.0, 29.6), (7.0, 13.0, 2.4), 1.2)
    fender = smin(smin(arch, lip, 0.9), shelf, 3.4)
    tub = smin(tub, fender, 3.0)
    # rear fender over the rear wheel (wide tyre): flare blending into the deck
    dy, dz = y - WYB, z - WZ
    r = math.hypot(dy, dz)
    rarch = smax(max(r - (WR5 + 4.8), WR5 + 1.9 - r), abs(ax - 31.6) - 6.6, 0.8)
    rarch = smax(rarch, WR5 + 5.0 - z, 2.4)
    rlip = smax(math.hypot(r - (WR5 + 3.4), ax - 38.4) - 1.3, WR5 + 5.0 - z, 2.4)
    tub = smin(tub, smin(rarch, rlip, 0.9), 3.4)
    # side pods (forearms): own shells with a soft top and a scoop
    pod = sbox(ax, y, z, (32.3, 80.5, 12.2), (5.8, 17.6, 10.6), 2.2)
    pod = smax(pod, (z - 23.8) + (80.5 - y) * 0.03, 1.0)
    pod = smax(pod, -sbox(ax, y, z, (32.2, 98.5, 18.0), (3.4, 2.0, 3.2), 0.8), 0.6)
    tub = min(tub, pod)
    # engine deck louvres (thighs) and tail cut-ins
    for k in range(5):
        yy = 52.0 + k * 3.4
        tub = smax(tub, -sbox(ax, y, z, (13.0, yy, 29.2), (8.0, 0.55, 1.2), 0.3), 0.4)
    return tub


# ------------------------------------------------------------------ armour regions (print pose, right side; mirrored)
def regions(c):
    """part -> list of boxes (union) the part's shell may occupy. Seams = the gaps between these boxes."""
    hw = 25.4
    R = {}
    R["torso"] = [(-hw, hw, 88.0, 142.0, 0.0, 45.0),           # armoured deck, cowl, hood, nose
                  (-hw, hw, 70.6, 88.0, 26.6, 45.0),            # rear deck lip over the hip hinges
                  (-48.0, 48.0, 100.6, 142.0, 26.8, 45.0)]      # front fender arches + shelves
    for s, n in ((1, "R"), (-1, "L")):
        def mir(b):
            x0, x1 = b[0], b[1]
            return b if s > 0 else (-x1, -x0) + tuple(b[2:])
        R[f"fore_{n}"] = [mir((26.9, 39.0, 62.6, 99.2, 0.0, 26.2))]
        R[f"thigh_{n}"] = [mir((1.15, 25.2, 49.6, 69.6, 18.0, 33.0))]
        R[f"shin_{n}"] = [mir((1.15, 25.2, 0.6, 38.6, 18.0, 34.0)), mir((-0.8 if s > 0 else 1.15, 25.2, 0.6, 12.6, 0.0, 34.0)),
                          mir((25.2, 42.0, 5.0, 38.6, 21.0, 40.0))]
    return R


def _level(name, bounds, fn):
    """Cached SDF -> manifold (the SDF does not depend on the joint clearance)."""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5((SDF_VERSION + name + repr(bounds) + repr(RES)).encode()).hexdigest()[:12]
    f = os.path.join(CACHE, f"{name}_{key}.pkl")
    if os.path.exists(f):
        v, t = pickle.load(open(f, "rb"))
        return M(Mesh(vert_properties=v, tri_verts=t))
    m = M.level_set(lambda x, y, z: -fn(x, y, z), list(bounds), RES)
    mm = m.to_mesh()
    pickle.dump((np.asarray(mm.vert_properties, np.float32), np.asarray(mm.tri_verts, np.uint32)), open(f, "wb"))
    return m


def dress(parts, joints, c=None):
    c = S.C if c is None else c
    T4.CORE_ONLY[0] = True
    wr0 = T4.WR
    T4.WR = WR5
    try:
        P = T4.dress(parts, joints, c)
    finally:
        T4.CORE_ONLY[0] = False
        T4.WR = wr0
    allj = joints + list(T4.WHEEL_JOINTS)
    ko = T4.keepout(allj, {j[0]: S.joint_radius(j[0]) for j in allj}, c)
    # wheel clearance (tyres spin; shells stay 1 mm off the tread and the sidewalls)
    wclr = None
    for wn, x0, x1, wy, wz, r in T4.WHEELS:
        cl = cylx(x0 - 0.8, x1 + 0.8, wy, wz, r + 1.0, 72)
        wclr = cl if wclr is None else wclr + cl
    core = None
    for k, m in P.items():
        core = m if core is None else core + m
    # evaluate the body once per region group (right half + torso), mirror the legs/arms to the left
    reg = regions(c)
    ARMOR.clear()
    pieces = {}
    for part, boxes in reg.items():
        if part.endswith("_L"):
            continue
        lo = np.min([[b[0], b[2], b[4]] for b in boxes], 0) - 0.6
        hi = np.max([[b[1], b[3], b[5]] for b in boxes], 0) + 0.6
        lvl = _level(part, (lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]), body)
        clip = None
        for b in boxes:
            bb = box(*b)
            clip = bb if clip is None else clip + bb
        pieces[part] = lvl ^ clip
    for part in list(pieces):
        if part.endswith("_R"):
            pieces[part[:-1] + "L"] = pieces[part].mirror([1, 0, 0]) ^ box(-200, -1.15, -200, 400, -200, 200)
    # pass B details: toe caps (vehicle: tail spoiler lip / robot: bigger footprint), bash bar, deck light bar + sensor dome
    for p_, s_ in (("shin_R", 1), ("shin_L", -1)):
        la, lb = sorted((s_ * 1.15, s_ * 25.0))
        toe = M.hull(box(la + 0.4, lb - 0.4, 0.6, 9.0, 25.0, 26.0) + box(la + 0.9, lb - 0.9, 0.6, 6.0, 31.6, 31.61))
        toe = toe - box(la - 1, lb + 1, 3.6, 4.1, 27.5, 40)
        pieces[p_] = pieces[p_] + toe
        zone(p_, "FRAME", la, lb, 0.5, 3.7, 27.2, 32.0)
    bar = tube((-23.0, 140.6, 10.5), (23.0, 140.6, 10.5), 1.5) + tube((-23.0, 140.6, 10.5), (-23.0, 137.0, 16.5), 1.3) \
        + tube((23.0, 140.6, 10.5), (23.0, 137.0, 16.5), 1.3)
    for sx in (-1, 1):
        bar = bar + cyl_y(sx * 17.0, 139.6, 142.4, 10.5, 2.6) - cyl_y(sx * 17.0, 142.0, 143.0, 10.5, 2.0)
        zone("torso", "LED", sx * 17.0 - 2.1, sx * 17.0 + 2.1, 141.9, 142.5, 8.3, 12.7)
    zone("torso", "FRAME", -24.6, 24.6, 135.4, 143.0, 8.6, 18.0)
    lbar = box(-11.0, 11.0, 117.2, 119.6, 32.2, 35.2)
    for k in range(4):
        lx = -7.5 + k * 5.0
        lbar = lbar - box(lx - 2.0, lx + 2.0, 119.1, 120.0, 32.8, 34.6)
        zone("torso", "LED", lx - 2.05, lx + 2.05, 119.0, 119.7, 32.75, 34.65)
    zone("torso", "FRAME", -11.1, 11.1, 117.1, 119.05, 32.1, 35.3)
    dome = M.sphere(4.2, 40).scale([1, 1, 0.7]).translate([0, 101.0, 35.2]) + M.cylinder(1.4, 4.6, 4.6, 40).translate([0, 101.0, 34.6])
    zone("torso", "STEEL", -4.8, 4.8, 96.0, 106.0, 34.5, 36.1)
    zone("torso", "GLASS", -4.3, 4.3, 96.6, 105.4, 36.1, 38.4)
    pieces["torso"] = pieces["torso"] + bar + lbar + dome
    # panel lines (0.5 mm grooves in the top skin) on the torso shell
    tp = pieces["torso"]
    skin = tp - tp.translate([0, 0, -0.55])
    slots = box(-30, 30, 118.6, 119.1, 0, 60) + box(-13.9, -13.5, 95.0, 117.0, 0, 60) + box(13.5, 13.9, 95.0, 117.0, 0, 60) \
        + box(-50, -25.8, 104.0, 104.5, 0, 60) + box(25.8, 50, 104.0, 104.5, 0, 60)
    pieces["torso"] = tp - (slots ^ skin)
    for part, sh in pieces.items():
        sh = sh - core - ko - wclr
        sh = sh ^ box(-200, 200, -200, 400, 0.0, 200)

        comps = [q for q in sh.decompose() if q.volume() > 3.0]
        if not comps:
            continue
        out = comps[0]
        for q in comps[1:]:
            out = out + q
        ARMOR[part] = out.simplify(0.03)
    # 0.35 mm air gap to every OTHER part (octahedral offset of their cores), then make it transformation-safe
    for part in list(ARMOR):
        a = ARMOR[part]
        ab = a.bounding_box()
        for k, m in P.items():
            if k == part:
                continue
            mb = m.bounding_box()
            if not all(ab[i] - 1 <= mb[i + 3] and mb[i] <= ab[i + 3] + 1 for i in range(3)):
                continue
            for d in ((0.35, 0, 0), (-0.35, 0, 0), (0, 0.35, 0), (0, -0.35, 0), (0, 0, 0.35), (0, 0, -0.35)):
                a = a - m.translate(list(d))
        ARMOR[part] = a.simplify(0.02)
    auto_clear(P, ARMOR, joints)
    _zones()
    return P


def auto_clear(P, A, joints, step=5, rounds=4):
    """Make the shells transformation-safe, targeted: sweep every limb joint (others at rest) with core + shells,
    and wherever a moving piece meets a fixed piece, carve the swept piece (that angle +-half a step) out of the
    shell involved (the fixed part's shell if it has one, else the moving part's shell, counter-rotated).
    Repeats until clean; the factory then re-checks every joint and pose."""
    import gc
    from skeleton import rotx, subtree
    for it in range(rounds):
        dirty = False
        for jn, pa, ch, y, z, x0, x1, (lo, hi) in joints:
            if jn.startswith("wheel"):
                continue
            sub = [ch] + subtree(joints, ch)
            rest = [k for k in P if k not in sub]
            full = {k: ((P[k] + A[k]) if k in A else P[k]) for k in P}
            angs = sorted(set([a for a in range(lo, hi + 1, step) if a != 0] + [a for a in (lo, hi) if a != 0]))
            for a in angs:
                for km in sub:
                    r1 = rotx(full[km], y, z, a)
                    b1 = r1.bounding_box()
                    for kf in rest:
                        if kf not in A and km not in A:
                            continue
                        b2 = full[kf].bounding_box()
                        if not all(b1[i] <= b2[i + 3] and b2[i] <= b1[i + 3] for i in range(3)):
                            continue
                        if (r1 ^ full[kf]).volume() <= 0.0:
                            continue
                        dirty = True
                        for da in (-step / 2.0, -step / 4.0, 0.0, step / 4.0, step / 2.0):
                            if kf in A:
                                A[kf] = A[kf] - rotx(full[km], y, z, a + da)
                            elif km in A:
                                A[km] = A[km] - rotx(full[kf], y, z, -(a + da))
                        full = {k: ((P[k] + A[k]) if k in A else P[k]) for k in P}
                        r1 = rotx(full[km], y, z, a)
            gc.collect()
        if not dirty:
            break
    for k in list(A):
        # pass C: carving leaves small orphan islands (critics: "floating fender shards"). A snap-on shell is one
        # piece per mount; keep only islands >= 30 % of the largest one, drop the rest.
        comps = sorted(A[k].decompose(), key=lambda q: -q.volume())
        comps = [q for q in comps if q.volume() > 3.0 and q.volume() >= 0.30 * comps[0].volume()]
        if not comps:
            del A[k]
            continue
        out = comps[0]
        for q in comps[1:]:
            out = out + q
        A[k] = out


def _cage():
    """Roll cage + LED bar on the armoured deck (black tube)."""
    hy, rt = 89.4, 1.6
    zb, z_k, z_top = 31.2, 40.0, 45.5
    x_post, x_top = 17.0, 11.6
    cage = None
    for sx in (-1, 1):
        part = tube((sx * x_post, hy, zb - 0.6), (sx * x_post, hy, z_k), rt) + tube((sx * x_post, hy, z_k), (sx * x_top, hy, z_top), rt) \
            + tube((sx * x_top, hy, z_top), (sx * (x_top + 2.2), hy + (z_top - 33.0), 33.4), rt)
        cage = part if cage is None else cage + part
    cage = cage + tube((-x_top, hy, z_top), (x_top, hy, z_top), rt)
    lb = box(-10.6, 10.6, hy - 1.6, hy + 1.6, z_top + 0.4, z_top + 3.4)
    for k in range(4):
        lx = -7.5 + k * 5.0
        lb = lb - box(lx - 2.0, lx + 2.0, hy + 1.1, hy + 2.0, z_top + 0.9, z_top + 2.9)
        zone("torso", "LED", lx - 2.05, lx + 2.05, hy + 1.0, hy + 1.7, z_top + 0.85, z_top + 2.95)
    zone("torso", "FRAME", -20.0, 20.0, hy - 3.0, hy + 2.95, 30.6, z_top + 3.6)
    for sx in (-1, 1):
        zone("torso", "FRAME", *sorted((sx * 9.0, sx * 16.5)), hy + 2.9, hy + 15.0, 32.6, z_top + 0.1)
    return cage + lb


def _zones():
    """Paint zones on the shells: sensor-deck slits (amber), headlights, fender lips (gunmetal), tail lights."""
    # pass C: flare-lip paint zones removed (per-triangle paint on the SDF mesh gave ragged black smears)
    zone("torso", "FRAME", -6.2, 6.2, 135.4, 140.0, 29.8, 32.2)                                   # hood intake mouth
    for p in ("thigh_R", "thigh_L"):
        zone(p, "FRAME", -21.2, 21.2, 51.0, 67.8, 27.5, 31.0)                                     # louvre bays
    for p in ("shin_R", "shin_L"):
        zone(p, "TAIL", -23.5, 23.5, 0.3, 1.0, 19.6, 21.4)            # full-width tail light strip
        zone(p, "FRAME", -25.5, 25.5, 0.3, 1.0, 7.0, 12.0)            # rear skid plate
