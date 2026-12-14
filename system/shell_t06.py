"""ShiftBot T-06 "Dune Runner": new transformation layout (owner, 2026-12-13: "T-06'ya başla").

Why (HANDOFF "SON DURUM", T-01..T-05c): only layout changes ever moved the critic score, and the T-05 layout plateaued
at 4.8-5.0. The critics' five recurring objections are all caused by the layout itself:
  1. no cockpit / roll cage, the car reads as a flat sled      -> the robot's BACK is the car's top: cage + cockpit
  2. two foot blocks at the car's tail, fists on the sides      -> legs fold UNDER the chassis into chest channels,
                                                                  hands fold INTO the forearms
  3. G1 formula (shoulder wheels, hood = chest, goggle head)    -> chest = car underside, no wheels on the shoulders,
                                                                  new head
  4./5. boxy primitives, narrow stiff stance                   -> (armour / SDF pass after the layout is checked)

Frame (print pose = vehicle mode): X = width, Y = robot height axis (car front = +Y), Z = up from the bed.
In robot mode the robot's FRONT is -Z (car underside) and its back is +Z (car top). Everything is built in ROBOT pose
with the generic knuckle hinges (skeleton.knuckles), then folded into the print pose:
  head  torso -> head   folds 180 deg chin-first (via -Z) into a pocket in the torso nose, in front of the legs
  hip   torso -> thigh  folds 180 deg (via -Z) so the whole leg lies in a channel under the chassis
  kn    thigh -> shin   robot knee (shin swings toward the robot's back)
  sh/el torso -> upper -> fore   arms = side pods; rear wheels on the forearms, front wheels on the upper arms
  wr    fore -> hand    the hand folds 180 deg into a slot in the forearm (no fist visible in vehicle mode)
Joint ranges are stored in print-pose terms (0 = vehicle). Robot pose = POSES["robot_stand"].
Evidence: every claim about collisions/printability is class C (simulated geometry), checked by system/factory.py.
"""
import math, os, sys
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S
from skeleton import box, rotx, knuckles
from shell_t01 import cylx, spin_wheel

ZONES = []
WHEEL_JOINTS = []
WHEELS = []
ARMOR = {}
PROPORTIONS = {}          # the generic skeleton is not used (dress() builds its own core)

# ------------------------------------------------------------------ layout (mm, robot pose)
D = 18.0                  # limb depth (z 0..18), joint axes at z = 9
T_Y0, T_Y1 = 64.0, 148.0  # torso (hips .. nose)
TW = 48.0                 # torso width
T_Z = 34.0                # torso height (car body)
LEG_X = (9.8, 22.6)       # each leg |x|
KNEE_Y, SOLE_Y = 32.0, 2.0
ARM_X = (TW / 2 + 0.8, TW / 2 + 10.4)
SH_Y, EL_Y, WR_Y, HAND_Y = 138.0, 110.0, 82.0, 71.0
HEAD_AX = (T_Y1 - 4.0, 9.0)
HEAD_HW, HEAD_L, HEAD_R = 9.0, 23.5, 7.0      # head half-width, length beyond the neck, hinge radius
WR_ = 15.0                # tyre radius = axle height in vehicle mode
WW = 8.0                  # tyre width
WY_F, WY_R = 128.0, 88.0  # wheel centres (y): front on the upper arm, rear on the forearm
ROOF_GAP = 1.3            # vertical gap over a flat top (printcheck DEPTH = 1.2)

DETENTS = {"head": (0, 180), "sh": (-90, 0, 90), "el": (0, 45, 90), "hip": (-180, 0), "kn": (-90, -45, 0), "wr": (-180, 0)}
ROBOT = {"head": 180, "hip_L": -180, "hip_R": -180, "wr_L": -180, "wr_R": -180}
HERO = dict(ROBOT, **{"sh_L": 15, "el_L": 40, "sh_R": -20, "el_R": 20, "hip_R": -165, "kn_R": -20})
ROBOT_YAW = 162
VEHICLE_CAM = (1.25, -2.1, 0.75, 0.2)
POSES = {
    "robot_stand": dict(ROBOT),
    "action_arms": dict(ROBOT, sh_L=-90, sh_R=90, el_L=90, el_R=90),
    "action_legs": dict(ROBOT, hip_L=-150, kn_L=-90, hip_R=-170, kn_R=-45),
    "vehicle": {},
    "all_min": None, "all_max": None,
}


def gable(x0, x1, y0, y1, zb, ztop=80.0):
    """Cut volume over a channel x0..x1: vertical walls up to zb, then a 45 deg roof (apex at the centre).
    Self-supporting ceiling over a part whose flat top is ROOF_GAP below zb."""
    h = (x1 - x0) / 2
    prof = [(x0, -1.0), (x1, -1.0), (x1, zb), (x0 + h, zb + h), (x0, zb)]
    cs = CS([prof])
    if cs.area() <= 0:
        cs = CS([prof[::-1]])
    m = M.extrude(cs, y1 - y0)                       # profile in (x, z') extruded along local z
    return m.rotate([90, 0, 0]).translate([0, y1, 0]) ^ box(x0 - 1, x1 + 1, y0, y1, -2, ztop)


def _limbs_robot(c):
    """Robot-pose arms, legs, hands (boxes; detail comes later). Returns parts dict and joint specs."""
    P, J = {}, []
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * ARM_X[0], s * ARM_X[1]))
        P[f"upper_{n}"] = box(xa, xb, EL_Y, SH_Y, 0, D)
        P[f"fore_{n}"] = box(xa, xb, WR_Y, EL_Y, 0, D)
        hx0, hx1 = (xa + 2.6, xb - 2.6)
        hand = box(hx0, hx1, HAND_Y, WR_Y, 2.0, 16.0)
        for k in range(3):
            hand = hand - box(hx0 - 1, hx1 + 1, HAND_Y + 1.6 + 2.6 * k, HAND_Y + 2.2 + 2.6 * k, 1.0, 2.6)   # finger grooves (palm = -Z)
        P[f"hand_{n}"] = hand
        J.append((f"sh_{n}", "torso", f"upper_{n}", SH_Y, 9.0, xa, xb, (-90, 90), 9.0, 1, 0.42))
        J.append((f"el_{n}", f"upper_{n}", f"fore_{n}", EL_Y, 9.0, xa, xb, (0, 90), 9.0, 1, 0.42))
        J.append((f"wr_{n}", f"fore_{n}", f"hand_{n}", WR_Y, 9.0, xa, xb, (0, 180), 7.0, 1, (hx1 - hx0 - 0.2) / (xb - xa)))
        la, lb = sorted((s * LEG_X[0], s * LEG_X[1]))
        P[f"thigh_{n}"] = box(la, lb, KNEE_Y, T_Y0, 0, D)
        P[f"shin_{n}"] = box(la, lb, SOLE_Y, KNEE_Y, 0, D)
        J.append((f"hip_{n}", "torso", f"thigh_{n}", T_Y0, 9.0, la, lb, (0, 180), 9.0, 1, 0.42))
        J.append((f"kn_{n}", f"thigh_{n}", f"shin_{n}", KNEE_Y, 9.0, la, lb, (-90, 0), 9.0, 1, 0.42))
        # surface detail (cuts only, away from the joint bands): armour panels, ankle seam, toe/heel bevels
        def panel(x0, x1, y0, y1, zface, d=0.8):
            return box(x0, x1, y0, y1, zface - d, zface + d)
        sh = P[f"shin_{n}"]
        sh = sh - panel(la + 2.0, lb - 2.0, 14.0, 21.5, 0.0) - box(la - 1, lb + 1, 11.0, 11.8, -1, 1.0)
        sh = sh - wedge_x(la - 1, lb + 1, ((SOLE_Y - 1, -1), (SOLE_Y - 1, 4.0), (SOLE_Y + 4.0, -1)))          # toe bevel
        P[f"shin_{n}"] = sh
        P[f"thigh_{n}"] = P[f"thigh_{n}"] - panel(la + 2.0, lb - 2.0, 43.0, 53.0, 0.0) - panel(la + 2.0, lb - 2.0, 45.0, 51.0, D)
        P[f"upper_{n}"] = P[f"upper_{n}"] - panel(xa + 1.8, xb - 1.8, 119.0, 127.0, 0.0)
        P[f"fore_{n}"] = P[f"fore_{n}"] - panel(xa + 1.8, xb - 1.8, 94.0, 101.0, 0.0) - panel(xa + 1.8, xb - 1.8, 94.0, 101.0, D)
    return P, J


def _head_robot():
    """Robot head, built pointing +Y from its hinge (face = -Z). Faceted helmet, crest, cheek fins, visor + mouth vents."""
    ay, az = HEAD_AX
    y0 = ay + HEAD_R + 1.9
    neck = box(-3.6, 3.6, ay, y0 + 0.6, az - 5.0, az + 5.0)
    helm = M.hull(box(-HEAD_HW + 1.0, HEAD_HW - 1.0, y0, y0 + 0.01, az - 5.5, az + 6.5) +
                  box(-HEAD_HW, HEAD_HW, y0 + 3.0, y0 + 9.0, az - 7.0, az + 7.0) +
                  box(-HEAD_HW + 2.5, HEAD_HW - 2.5, ay + HEAD_L - 0.01, ay + HEAD_L, az - 5.0, az + 6.0))
    crest = M.hull(box(-1.1, 1.1, y0 + 4.0, ay + HEAD_L, az + 6.0, az + 7.0) + box(-1.1, 1.1, y0 + 9.0, ay + HEAD_L, az - 3.0, az + 7.0))
    helm = helm + crest
    for s in (1, -1):                                                     # cheek fins sweeping back
        helm = helm + M.hull(box(s * (HEAD_HW - 1.2) - 0.6, s * (HEAD_HW - 1.2) + 0.6, y0 + 1.0, y0 + 2.0, az - 6.0, az + 5.0) +
                             box(s * (HEAD_HW - 0.6) - 0.6, s * (HEAD_HW - 0.6) + 0.6, y0 + 6.0, y0 + 7.5, az - 2.0, az + 3.0))
    helm = helm - box(-HEAD_HW + 2.0, HEAD_HW - 2.0, y0 + 6.2, y0 + 8.0, az - 8, az - 5.6)          # visor slot (face = -Z)
    for k in range(3):                                                     # mouth vents
        x = -2.4 + 2.4 * k
        helm = helm - box(x - 0.5, x + 0.5, y0 + 1.6, y0 + 4.4, az - 8, az - 5.8)
    return neck + helm


def hullp(*pts):
    return M.hull_points([list(map(float, q)) for q in pts])


def capsule(a, b, r, n=20):
    return M.hull(M.sphere(r, n).translate(list(a)) + M.sphere(r, n).translate(list(b)))


def wedge_x(x0, x1, yz):
    """Prism along X with the (y, z) polygon yz (convex)."""
    return hullp(*[(x, y, z) for x in (x0, x1) for y, z in yz])


def style_torso(t):
    """Vehicle body styling on the fixed torso (car top = +Z = robot back). All cuts open upward/outward."""
    hx = TW / 2
    # top edge chamfers along the body (45 deg, 5 mm) and a raked nose / rear deck
    for s in (1, -1):
        t = t - hullp(*[(s * x, y, z) for y in (T_Y0 - 1, T_Y1 + 3) for x, z in ((hx + 1, T_Z - 6), (hx + 1, T_Z + 1), (hx - 7, T_Z + 1))])
    t = t - wedge_x(-hx - 1, hx + 1, ((T_Y1 - 16, T_Z + 0.01), (T_Y1 + 3, T_Z + 0.01), (T_Y1 + 3, T_Z - 6.5)))   # hood rake
    t = t - wedge_x(-hx - 1, hx + 1, ((T_Y0 + 10, T_Z + 0.01), (T_Y0 - 1, T_Z + 0.01), (T_Y0 - 1, T_Z - 5)))     # rear deck
    # rear skirt over the hip hinges (robot: waist armour; vehicle: rear deck over the hip drums), 45 deg underside
    t = t + wedge_x(-hx, hx, ((T_Y0 + 0.5, D + ROOF_GAP), (T_Y0 + 0.5, T_Z - 5.0), (T_Y0 - 9.0, T_Z - 5.0), (T_Y0 - 9.0, D + ROOF_GAP + 9.5)))
    # chest / underbody panel lines on the bed face (0.8 mm grooves, open to the bed): V chevrons + ab segments
    for k in range(3):
        y = 104.0 - 9.0 * k
        for s in (1, -1):
            t = t - hullp(*[(s * x, yy + dy, z) for x, yy in ((0.0, y), (7.0, y + 5.0)) for dy in (-0.5, 0.5) for z in (-1.0, 0.8)])
    for y in (72.0, 79.0):
        t = t - box(-7.0, 7.0, y - 0.5, y + 0.5, -1.0, 0.8)
    # cockpit tub between the leg channels (open to the sky), with a seat back
    t = t - box(-7.0, 7.0, 90.0, 120.0, 24.0, T_Z + 1)
    t = t + box(-6.0, 6.0, 90.5, 95.0, 24.0, 31.0)
    t = t - hullp(*[(x, y, z) for x in (-7.0, 7.0) for y, z in ((120.0, 24.0), (120.0, T_Z + 1), (126.0, T_Z + 1))])  # dash slope
    # roll cage: rear hoop (posts + 45 deg shoulders + short top bar), front hoop raked forward, rear braces
    r = 1.6
    def hoop(y0, y1, zt, w=13.0):
        pts = [(w, y0, T_Z - 1), (w, y0 + 0.3 * (y1 - y0), zt - (w - 6)), (6.0, y1, zt), (-6.0, y1, zt),
               (-w, y0 + 0.3 * (y1 - y0), zt - (w - 6)), (-w, y0, T_Z - 1)]
        m = None
        for a, b in zip(pts, pts[1:]):
            cap = capsule(a, b, r)
            m = cap if m is None else m + cap
        return m
    cage = hoop(88.0, 88.0, 52.0) + hoop(124.0, 116.0, 48.0, 12.5)
    for s in (1, -1):
        cage = cage + capsule((s * 6.0, 88.0, 52.0), (s * 6.0, 116.0, 48.0), r)            # roof bars (short bridge)
        cage = cage + capsule((s * 12.0, 88.0, 44.0), (s * 12.0, 74.0, T_Z - 1), r)        # rear braces (45 deg)
    t = t + cage
    # headlight bezels and a grille on the nose face (shallow, 0.8 mm)
    for s in (1, -1):
        t = t - box(s * 13.5 - 4.0, s * 13.5 + 4.0, T_Y1 - 0.8, T_Y1 + 1, 21.0, 27.0)
    return t


def build(c):
    """Core in print pose. Returns parts, joints (8-tuples, print-pose ranges)."""
    P, J = _limbs_robot(c)
    torso = box(-TW / 2, TW / 2, T_Y0, T_Y1, 0, T_Z)
    for s, n in ((1, "R"), (-1, "L")):                       # shoulder blocks reach out to the arms
        xa, xb = sorted((s * ARM_X[0], s * ARM_X[1]))
        bx0, bx1 = (TW / 2 - 1, xb) if s > 0 else (xa, -TW / 2 + 1)
        torso = torso + box(bx0, bx1, SH_Y, SH_Y + 12.5, 0, D)
    P["torso"] = style_torso(torso)
    P["head"] = _head_robot()
    ay, az = HEAD_AX
    J.append(("head", "torso", "head", ay, az, -HEAD_HW, HEAD_HW, (-180, 0), HEAD_R, -1, 7.2 / (2 * HEAD_HW)))
    # ---- cavities, cut in the (fixed) torso/forearm frame BEFORE the knuckles so the prongs stay attached
    g = c + 0.35
    t = P["torso"]
    for s in (1, -1):                       # leg channels: open toward the bed (= robot chest), 45 deg roof
        la, lb = sorted((s * LEG_X[0], s * LEG_X[1]))
        t = t - gable(la - g, lb + g, T_Y0 - 1.0, T_Y0 + math.hypot(T_Y0 - SOLE_Y, 9.0) + 2.0, D + ROOF_GAP)
    t = t - gable(-HEAD_HW - g, HEAD_HW + g, ay - math.hypot(HEAD_L, 7.0) - g, ay, az + 7.0 + ROOF_GAP)   # head pocket (nose)
    P["torso"] = t
    for s, n in ((1, "R"), (-1, "L")):      # hand slots in the forearms
        xa, xb = sorted((s * ARM_X[0], s * ARM_X[1]))
        hx0, hx1 = (xa + 2.6, xb - 2.6)
        P[f"fore_{n}"] = P[f"fore_{n}"] - gable(hx0 - g, hx1 + g, WR_Y - 1.0, WR_Y + math.hypot(WR_Y - HAND_Y, 7.0) + g + 0.3, 16.0 + ROOF_GAP)
    S.JMETA.clear()
    for name, pa, ch, y, z, x0, x1, rng, R, pdir, mf in J:
        S.JMETA[name] = dict(R=R, pdir=pdir, mid_frac=mf)
        a_add, a_cut, c_add, c_cut = knuckles(x0, x1, y, z, R, c, parent_dir=pdir, fold=rng, mid_frac=mf)
        P[pa] = (P[pa] + a_add) - a_cut
        P[ch] = (P[ch] + c_add) - c_cut
    # ---- prongs of the 180-deg folds (hips, head) sit inside the cavity the child folds into: the child swings
    # back out via -Z, so drop the prongs' half-box below the axis and hang them from the roof instead (+Z bridge)
    for name, pa, ch, y, z, x0, x1, rng, R, pdir, mf in J:
        if name.split("_")[0] not in ("hip", "head"):
            continue
        W = x1 - x0; ga = c + 0.1; Lm = W * mf; Lo = (W - Lm - 2 * ga) / 2
        yl, yh = sorted((y, y + pdir * (R + 0.6)))
        yt0, yt1 = sorted((y + pdir * (R + 0.6), y + pdir * (R + 3.0)))
        for xa, xb in ((x0, x0 + Lo), (x1 - Lo, x1)):
            cyl = M.cylinder(xb - xa + 0.02, R, R, 64).rotate([0, 90, 0]).translate([xa - 0.01, y, z])
            P[pa] = P[pa] - (box(xa, xb, yl - (3.0 if pdir < 0 else 0.01), yh + (3.0 if pdir > 0 else 0.01), z - R - 1, z) - cyl) - box(xa, xb, yt0, yt1, z - R - 1, z + R + 1)
            P[pa] = P[pa] + box(xa, xb, yl, yh, z + R - 1.5, 30.0)       # hang the prong from the roof
    # ---- fold into the print pose (vehicle)
    for s, n in ((1, "R"), (-1, "L")):
        P[f"thigh_{n}"] = rotx(P[f"thigh_{n}"], T_Y0, 9.0, 180)
        P[f"shin_{n}"] = rotx(P[f"shin_{n}"], T_Y0, 9.0, 180)
        P[f"hand_{n}"] = rotx(P[f"hand_{n}"], WR_Y, 9.0, 180)
    P["head"] = rotx(P["head"], ay, az, -180)
    # the helmet leaves through a low slot in the nose (front wall kept above it): cut its actual sweep there
    g = c + 0.35
    helm = P["head"].minkowski_sum(M.sphere(g, 8))
    sw = None
    for a in range(0, 181, 4):
        r_ = rotx(helm, ay, az, a)
        sw = r_ if sw is None else sw + r_
    P["torso"] = P["torso"] - (sw ^ box(-60, 60, ay - 0.2, ay + 60, -60, 80))
    joints = []
    conv = {"hip": lambda r: (-180, 0), "wr": lambda r: (-180, 0), "head": lambda r: (0, 180)}
    for name, pa, ch, y, z, x0, x1, rng, R, pdir, mf in J:
        k = name.split("_")[0]
        if k == "kn":
            y = 2 * T_Y0 - y                                   # knee axis moved with the folded leg
        rng = conv[k](rng) if k in conv else rng
        joints.append((name, pa, ch, y, z, x0, x1, rng))
    return P, joints


def dress(parts, joints, c=None):
    """Ignores the generic skeleton; builds the T-06 core + spinning wheels."""
    c = S.C if c is None else c
    S.DETENTS.clear(); S.DETENTS.update(DETENTS)
    S.HEAD_R, S.HEAD_Z, S.WHEEL_R = HEAD_R, HEAD_R, WR_
    S.AXIS_HEAD = HEAD_AX
    P, J = build(c)
    ZONES.clear(); WHEELS.clear()
    new = []
    for s, n in ((1, "R"), (-1, "L")):
        xo = s * ARM_X[1]
        for part, wy, tag in ((f"upper_{n}", WY_F, "F"), (f"fore_{n}", WY_R, "B")):
            ax, wh = spin_wheel(xo, s, WW, wy, WR_, WR_, c)
            if tag == "F":                  # keep the axle root out of the shoulder's fold band (torso prongs pass there)
                bx = sorted((xo, xo - s * 5.0))
                ax = ax - box(bx[0], bx[1], SH_Y - 9.0 - c - 0.61, SH_Y + 1.0, -60, 60)
            P[part] = P[part] + ax
            wn = f"wheel_{tag}{n}"
            P[wn] = wh
            x0w, x1w = sorted((xo + s * c, xo + s * (c + WW)))
            WHEELS.append((wn, x0w, x1w, wy, WR_, WR_))
            new.append((wn, part, wn, wy, WR_, x0w, x1w, (0, 60)))
    WHEEL_JOINTS[:] = new
    return P, J
