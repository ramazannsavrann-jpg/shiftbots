"""ShiftBot T-03 "Ridgeback" shell: premium off-road pickup <-> robot on the proven X-hinge skeleton (system/skeleton.py).
Same rules as shell_t01: added detail never enters a joint keep-out zone, nothing below the bed, everything is
re-validated by the factory. Vehicle mode = robot lying FACE UP (+Y = car front, +Z = up = robot front).

What changed vs T-01 (design-critic findings, 2026-12-12):
  * head deeper and higher in the torso (axis z 9, 16 mm deep) -> centred on the robot's shoulders, 24 mm wide,
    sculpted helmet: crest, V visor, faceplate, cheek guards, ear pods (bigger share of the robot height)
  * closed tonneau cover on the legs (robot: solid armoured thighs/shins; vehicle: one bed with a cover seam)
  * legs almost touching (2.8 mm seam) -> the bed reads as ONE bed
  * fender arches: front on the upper arms (robot: pauldron around the shoulder wheel), rear on the shins (calf armour)
  * cab greenhouse above the doors (side windows), raked split windshield, crowned hood with power dome
  * off-road front: steel bumper with the head hinge styled as a winch drum, grille + light bar, tow hooks
  * cab-rear sports bar (robot: waist plate in front of the hip hinges)
"""
import math, os, sys
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S
from skeleton import box, rotx
from shell_t01 import cylx, keepout, spin_wheel, WHEEL_TC, WHEEL_RC

ZONES = []          # (part, material, x0, x1, y0, y1, z0, z1) in the print pose
WHEEL_JOINTS = []
WHEELS = []
WR = 17.0
SEG = 48

PROPORTIONS = dict(TW=50.0, T_Y0=78.0, T_Y1=136.0, T_Z=39.0, HEAD_W=28.0, HEAD_Z=7.0, HEAD_AZ=11.5, HEAD_KY=1.4,
                   LEG_X=(0.9, 25.0), KNEE_Y=40.0, ARM_IN=1.6, ARM_W=11.0, SH_DROP=11.0, ELB_DROP=36.0, FOOT_Z=26.0,
                   WHEEL_R=WR, POCKET_Y=47.0, GABLE_A=26.0, HEAD_BUILDER=None, HEAD_DZ=4.0, HEAD_JX=19.0, HEAD_MID=29.4,
                   RANGES={'sh': (0, 90), 'hip': (0, 30), 'el': (-60, 0)})


def ell(cx, cy, cz, rx, ry, rz, seg=28):
    return M.sphere(1.0, seg).scale([rx, ry, rz]).translate([cx, cy, cz])


def prism_x(profile_yz, x0, x1):
    """Extrude a YZ polygon along X from x0 to x1."""
    cs = CS([profile_yz])
    if cs.area() <= 0:
        cs = CS([profile_yz[::-1]])
    return M.extrude(cs, x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def cyl_y(x, y0, y1, z, r, seg=40):
    return M.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def prism_y(profile_xz, y0, y1):
    cs = CS([profile_xz])
    if cs.area() <= 0:
        cs = CS([profile_xz[::-1]])
    return M.extrude(cs, y1 - y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def head_builder(c):
    """Robot-pose head (standing above the hinge axis, robot front = +Z). Returns (neck, helmet).
    Pass 2 (critic: Optimus-like): off-road 'roll-cage' helmet - painted dome, two raised cage ribs over the top,
    one wrap-around visor band, recessed grey jaw, flat side pods. No faceplate grille, no antennae, no ear fins."""
    ay, az0 = S.AXIS_HEAD
    HW, HZ = S.HEAD_W / 2, 9.0
    az = az0 + 2.0                                  # helmet centre sits forward of the hinge (robot front = +Z)
    y0 = ay + 5.5
    neck = box(-5.6, 5.6, ay, ay + 8.0, az0 - 4.6, az0 + 5.6)
    neck = neck + cylx(-6.4, 6.4, ay + 6.0, az0 + 1.0, 4.6, 48)

    def shell(d, seg=56):
        return M.batch_hull([ell(0, y0 + 2.6, az - 0.4, HW - 3.4 + d, 2.6 + d, HZ - 1.8 + d, seg),
                             ell(0, y0 + 10.0, az, HW - 0.8 + d, 4.6 + d, HZ - 0.4 + d, seg),
                             ell(0, y0 + 19.0, az, HW - 1.0 + d, 5.0 + d, HZ - 0.5 + d, seg),
                             ell(0, y0 + 26.8, az - 0.6, HW - 3.6 + d, 3.2 + d, HZ - 2.2 + d, seg)])
    sk = shell(0.0)
    inner = shell(-1.0, 40)
    inner = shell(-1.7, 40)
    vy0, vy1 = y0 + 13.2, y0 + 15.4
    helmet = sk - (box(-HW - 2, HW + 2, vy0, vy1, az - 2.5, az + HZ + 2) - inner)          # narrow deep wrap visor slot
    S.VISOR = (-HW - 1, HW + 1, vy0, vy1, az - 2.6, az + HZ + 1.0)
    big = shell(0.7, 40)
    helmet = helmet + ((big - sk) ^ box(-HW + 1.2, HW - 1.2, vy1, vy1 + 1.3, az - 1.5, az + HZ + 2))   # brow lip
    cage = None
    for xh in (-4.2, 4.2):                                                                    # roll-cage ribs
        rib = (shell(0.9, 40) - sk) ^ box(xh - 0.85, xh + 0.85, vy1 + 2.4, 1e3, az - HZ - 2, az + HZ + 2)
        cage = rib if cage is None else cage + rib
    cross = (shell(0.9, 40) - sk) ^ box(-HW + 2, HW - 2, y0 + 22.0, y0 + 23.6, az - 1.0, az + HZ + 2)   # cross bar
    helmet = helmet + cage + cross
    S.HEAD_CAGE = [(xh - 1.0, xh + 1.0) for xh in (-4.2, 4.2)]
    # plain armoured face (no mouthplate): two cheek vent rows only
    for k in range(3):
        yy = y0 + 4.0 + k * 1.8
        for sx in (-1, 1):
            helmet = helmet - box(min(sx * 6.6, sx * 9.6), max(sx * 6.6, sx * 9.6), yy, yy + 0.6, az + HZ - 3.0, az + HZ + 3)
    S.HEAD_FACE = (0, 0, 0, 0, 0, 0)
    # asymmetric snorkel (robot's right side of the helmet): air-intake tube + cap
    sxn = HW - 1.4
    helmet = helmet + M.cylinder(19.0, 1.25, 1.25, 24).rotate([-90, 0, 0]).translate([sxn, y0 + 10.0, az - 4.2])
    helmet = helmet + box(sxn - 1.3, sxn + 0.1, y0 + 27.6, y0 + 30.4, az - 5.8, az - 1.4)
    S.HEAD_SNORKEL = (sxn - 1.5, sxn + 1.5, y0 + 9.5, y0 + 30.6, az - 6.0, az - 1.2)
    for sx in (-1, 1):                                                                        # flat side pods
        xa_, xb_ = (HW - 1.6, HW + 0.6) if sx > 0 else (-HW - 0.6, -HW + 1.6)
        helmet = helmet + cylx(xa_, xb_, y0 + 10.5, az - 1.5, 3.4, 40) - cylx(xb_ - 0.5 if sx > 0 else xa_ - 0.1, xb_ + 0.1 if sx > 0 else xa_ + 0.5, y0 + 10.5, az - 1.5, 2.2, 32)
    S.HEAD_PODS = (HW - 1.7, y0 + 10.5, az - 1.5, 3.5)
    return neck, helmet


PROPORTIONS["HEAD_BUILDER"] = head_builder


def dress(parts, joints, c=None):
    c = S.C if c is None else c
    R_of = {j[0]: S.joint_radius(j[0]) for j in joints}
    ko = keepout(joints, R_of, c)
    P = dict(parts)
    ZONES.clear()
    TW, T0, T1, TZ = S.TW, S.T_Y0, S.T_Y1, S.T_Z
    hw = TW / 2
    ay, az = S.AXIS_HEAD
    roof_z, hood_z = TZ, TZ - 11.0
    ws0, ws1 = 98.0, 111.0                                    # windshield foot (roof end) / top (hood end)
    t = P["torso"]
    # ---------------- greenhouse: hood lower than the roof, raked split windshield
    t = t - box(-hw - 1, hw + 1, ws1, T1 + 5, hood_z, 60)
    wedge = M.hull(box(-hw - 1, hw + 1, ws0, ws0 + 0.01, roof_z, 60) + box(-hw - 1, hw + 1, ws1, ws1 + 0.01, hood_z, 60))
    t = t - wedge
    # crowned hood: centre power dome + sloped front edge (robot: sculpted upper chest)
    dome = M.hull(box(-9.5, 9.5, ws1 + 0.5, T1 - 5.5, hood_z - 0.01, hood_z + 0.2) + box(-7.0, 7.0, ws1 + 2.5, T1 - 7.5, hood_z - 0.01, hood_z + 1.8))
    t = t + dome
    for sx in (-1, 1):                                        # pectoral / hood side ridges
        xa_, xb_ = sorted((sx * 12.0, sx * 21.5))
        ridge = M.hull(box(xa_, xb_, ws1 + 1.0, T1 - 4.0, hood_z - 0.01, hood_z + 0.01) +
                       box(xa_ + 1.2, xb_ - 1.2, ws1 + 2.4, T1 - 6.0, hood_z - 0.01, hood_z + 0.8))
        t = t + ridge
        for k in range(5):                                    # hood vents (heat extractor louvres)
            vy = ws1 + 7.0 + k * 2.0
            t = t - M.hull(box(min(sx * 13.8, sx * 19.6), max(sx * 13.8, sx * 19.6), vy, vy + 0.7, hood_z + 0.3, hood_z + 1.2) +
                           box(min(sx * 14.4, sx * 19.0), max(sx * 14.4, sx * 19.0), vy + 0.2, vy + 0.5, hood_z - 0.4, hood_z + 0.3))
    # hood front slope (nose) and front edge chamfer
    t = t - M.hull(box(-hw - 1, hw + 1, T1 - 0.01, T1 + 1, hood_z - 2.2, 60) + box(-hw - 1, hw + 1, T1 - 6.0, T1 - 5.99, hood_z + 2.2, 60))
    # signature: the "ridge" - a raised dorsal spine along the hood centre (robot: keel down the chest), brushed metal
    spine = prism_y([(-1.6, hood_z + 1.7), (1.6, hood_z + 1.7), (0.35, hood_z + 4.0), (-0.35, hood_z + 4.0)], ws1 + 1.5, T1 - 6.5)
    spine = spine - M.hull(box(-3, 3, T1 - 6.6, T1 - 6.5, hood_z + 1.6, hood_z + 4.2) + box(-3, 3, T1 - 10.5, T1 - 6.5, hood_z + 4.1, hood_z + 4.2))
    t = t + spine
    ZONES.append(("torso", "ACCENT", -1.7, 1.7, ws1 + 1.4, T1 - 6.4, hood_z + 1.9, hood_z + 4.1))
    # windshield glass: recessed panes either side of a centre pillar (split / V windshield)
    glass = M.hull(box(-hw + 3.2, hw - 3.2, ws0 + 1.2, ws0 + 1.21, roof_z - 1.7, roof_z - 1.1) +
                   box(-hw + 3.2, hw - 3.2, ws1 - 1.2, ws1 - 1.19, hood_z + 0.5, hood_z + 1.1)).translate([0, 0, -0.5])
    t = t - glass
    t = t + M.hull(box(-0.9, 0.9, ws0 + 0.6, ws0 + 0.61, roof_z - 2.4, roof_z) + box(-0.9, 0.9, ws1 - 0.6, ws1 - 0.59, hood_z, hood_z + 1.3))
    ZONES.append(("torso", "GLASS", -hw + 3.0, hw - 3.0, ws0 + 0.9, ws1 - 0.9, hood_z - 0.5, roof_z - 0.8))
    for k in range(-4, 5):                                     # windshield guard slats (off-road armour)
        bx = k * 4.6
        if abs(bx) < 1.5:
            continue
        slat = M.hull(box(bx - 0.4, bx + 0.4, ws0 + 1.0, ws0 + 1.01, roof_z - 2.2, roof_z - 0.9) +
                      box(bx - 0.4, bx + 0.4, ws1 - 1.0, ws1 - 0.99, hood_z + 0.2, hood_z + 1.4))
        t = t + slat
        ZONES.append(("torso", "FRAME", bx - 0.45, bx + 0.45, ws0 + 0.8, ws1 - 0.8, hood_z - 0.2, roof_z - 0.6))
    ym = (ws0 + ws1) / 2
    zm = (roof_z + hood_z) / 2
    cross = M.hull(box(-hw + 3.2, hw - 3.2, ym - 0.5, ym + 0.5, zm - 0.6, zm + 0.9))
    t = t + cross
    ZONES.append(("torso", "FRAME", -hw + 3.1, hw - 3.1, ym - 0.6, ym + 0.6, zm - 0.7, zm + 1.0))
    # ---------------- cab sides above the doors: side windows (dark glass), B-pillar
    for sx in (-1, 1):
        xo = sx * hw
        for (ya, yb) in ((T0 + 4.0, 88.0), (89.6, ws0 - 0.4)):
            win = M.hull(box(min(xo, xo - sx * 0.7), max(xo, xo - sx * 0.7), ya, yb, 21.0, roof_z - 2.6) +
                         box(min(xo, xo - sx * 0.7), max(xo, xo - sx * 0.7), ya, yb + 2.0 if yb > 90 else yb, 21.0, 21.01))
            t = t - win
        ZONES.append(("torso", "GLASS", min(xo, xo - sx * 0.9), max(xo, xo - sx * 0.9), T0 + 3.8, ws0 + 2.0, 20.8, roof_z - 2.4))
        # body-side character line under the windows
        t = t + box(min(xo, xo + sx * 0.5), max(xo, xo + sx * 0.5), T0 + 1.0, T1 - 2.0, 19.4, 20.4)
    # roof: drip rails, rear window line, roof-mounted LED light bar at the windshield top
    for x in (-hw + 1.8, hw - 2.4):
        t = t - box(x, x + 0.6, T0 + 2, ws0, roof_z - 0.6, roof_z + 1)
    t = t + box(-17.0, 17.0, ws0 - 4.6, ws0 - 0.6, roof_z - 0.01, roof_z + 2.0)
    for k in range(5):
        lx = -13.6 + k * 6.8
        t = t - box(lx - 2.7, lx + 2.7, ws0 - 0.7, ws0 - 0.2, roof_z + 0.35, roof_z + 1.65)
        ZONES.append(("torso", "LED", lx - 2.75, lx + 2.75, ws0 - 1.0, ws0 - 0.1, roof_z + 0.3, roof_z + 1.7))
    ZONES.append(("torso", "FRAME", -17.1, 17.1, ws0 - 4.7, ws0 - 0.1, roof_z + 0.05, roof_z + 2.1))
    # roof panel ribs (robot: segmented abdomen)
    for k in range(3):
        ry = T0 + 6.0 + k * 4.6
        t = t + box(-11.0, 11.0, ry, ry + 2.2, roof_z - 0.01, roof_z + 0.6)
    # ---------------- cab-rear sports bar (robot: waist armour in front of the hip hinges)
    bar_z0 = S.FOOT_Z + 1.4
    bar = prism_x([(T0 + 2.0, roof_z - 0.3), (T0 - 8.5, roof_z - 0.3), (T0 - 8.5, bar_z0 + 1.8), (T0 - 6.7, bar_z0),
                   (T0 + 2.0, bar_z0 - 8.7)], -hw + 1.0, hw - 1.0)
    bar = bar - box(-hw + 5.0, hw - 5.0, T0 - 9.5, T0 - 4.5, bar_z0 + 1.6, roof_z - 2.4)            # open frame window
    t = t + bar
    ZONES.append(("torso", "FRAME", -hw + 0.9, hw - 0.9, T0 - 8.6, T0 + 0.2, bar_z0 - 0.1, roof_z))
    # ---------------- front: grille + headlights above the hinge, steel bumper either side of the winch drum
    front = T1
    g0, g1 = S.HEAD_AZ + S.HEAD_Z + c + 1.4, hood_z - 1.2
    gx = hw - 2.0
    t = t - box(-gx, gx, front - 1.4, front + 1, g0, g1)
    for k in range(int((g1 - g0 - 0.8) / 1.4)):
        zz = g0 + 0.7 + k * 1.4
        t = t + box(-gx + 7.5, gx - 7.5, front - 1.41, front - 0.6, zz, zz + 0.6)
    for vx in (-6.0, -2.0, 2.0, 6.0):
        t = t + box(vx - 0.35, vx + 0.35, front - 1.41, front - 0.4, g0, g1)
    ZONES.append(("torso", "FRAME", -gx + 7.4, gx - 7.4, front - 1.45, front - 0.35, g0, g1))
    for s in (-1, 1):
        lx = s * (gx - 3.6)
        t = t + box(lx - 3.4, lx + 3.4, front - 1.41, front - 0.7, g0 + 0.6, g1 - 0.6)
        ZONES.append(("torso", "LED", lx - 3.5, lx + 3.5, front - 0.8, front - 0.6, g0 + 0.5, g1 - 0.5))
        t = t + box(lx - 3.6, lx + 3.6, front - 1.41, front - 0.5, g0 + 0.2, g0 + 0.5)      # amber DRL strip
        ZONES.append(("torso", "AMBER", lx - 3.7, lx + 3.7, front - 0.6, front - 0.4, g0 + 0.1, g0 + 0.6))
        # steel bumper wing: chamfered block beside the drum + tow hook
        bx0, bx1 = sorted((s * (S.HEAD_W / 2 + c + 1.6), s * (hw + 0.4)))
        bump = M.hull(box(bx0, bx1, front - 0.3, front + 1.6, 1.4, 12.0) + box(bx0 + 0.6, bx1 - 0.6, front - 0.3, front + 2.6, 2.6, 10.6))
        t = t + bump
        ZONES.append(("torso", "FRAME", bx0 - 0.05, bx1 + 0.05, front - 0.1, front + 2.7, 1.3, 12.1))
    # body side chamfers (hood + roof edges)
    for sx in (-1, 1):
        xe = sx * hw
        th_ = M.hull(box(min(xe, xe + sx * 3), max(xe, xe + sx * 3), T0 - 1, ws0 + 2.0, 21.2, 60) +
                     box(min(xe - sx * 3.6, xe + sx * 3), max(xe - sx * 3.6, xe + sx * 3), T0 - 1, ws0 + 2.0, roof_z, 60))
        t = t - th_                                              # greenhouse tumblehome (robot: tapered abdomen)
        for (y0_, y1_, ztop, ch) in ((T0 - 1, ws0, roof_z, 1.4), (ws1, T1 + 1, hood_z, 3.6)):
            t = t - M.hull(box(min(xe, xe + sx), max(xe, xe + sx), y0_, y1_, ztop - ch, ztop + 3) +
                           box(min(xe - sx * ch, xe + sx), max(xe - sx * ch, xe + sx), y0_, y1_, ztop, ztop + 3))
    # front fender bulge on the shoulder blocks (in front of the shoulder joints): rounded flares (robot: shoulder tops)
    pad_y0 = S.SH[0] + 9.0 + c + 0.8
    for sx in (-1, 1):
        xin, xout = sx * (hw - 3.0), sx * (S.ARM_X[1] - 0.3)
        flare = M.hull(box(min(xin, xout), max(xin, xout), pad_y0, pad_y0 + 0.01, 1.4, 14.0) +
                       box(min(xin, xout) + 0.6, max(xin, xout) - 0.6, pad_y0 + 3.6, pad_y0 + 3.61, 2.2, 12.0) +
                       box(min(xin, xout), max(xin, xout), pad_y0, pad_y0 + 2.4, 1.4, 13.2))   # bumper end cap (robot: shoulder top)
        flare = flare - box(min(xin, xout) - 1, max(xin, xout) + 1, pad_y0 + 1.6, pad_y0 + 2.0, 12.6, 30)    # panel line
        ZONES.append(("torso", "FRAME", min(xin, xout) - 0.1, max(xin, xout) + 0.1, pad_y0 - 0.1, pad_y0 + 3.8, 1.3, 14.2))
        t = t + flare + box(min(sx * (hw - 4.0), sx * hw), max(sx * (hw - 4.0), sx * hw), T1 - 2.0, pad_y0 + 1.0, 0.8, 21.5)
        fx = sx * (abs(xin) + abs(xout)) / 2
        t = t - cyl_y(fx, pad_y0 + 3.2, pad_y0 + 4.2, 7.2, 2.6)
        t = t + cyl_y(fx, pad_y0 + 3.0, pad_y0 + 3.55, 7.2, 2.2)
        ZONES.append(("torso", "LED", fx - 2.4, fx + 2.4, pad_y0 + 3.3, pad_y0 + 3.8, 4.8, 9.6))
        mk = (min(xout, xout - sx * 4.5), max(xout, xout - sx * 4.5))

    P["torso"] = t
    # ---------------- head: winch drum grooves on the hinge knuckle (vehicle front, robot neck)
    h = P["head"]
    for gxx in np.arange(-9.1, 9.2, 1.4):
        h = h - (cylx(gxx - 0.3, gxx + 0.3, ay, az, S.HEAD_Z + 1.0, 64) - cylx(gxx - 1, gxx + 1, ay, az, S.HEAD_Z - 0.35, 64))
    P["head"] = h
    ZONES.append(("head", "FRAME", -S.HEAD_JX - 0.5, S.HEAD_JX + 0.5, ay - S.HEAD_Z - 0.6, ay + S.HEAD_Z + 0.3, -1, az + S.HEAD_Z + 0.5))
    def fold(x0, x1, y0_, y1_, z0, z1):
        return (x0, x1, 2 * ay - y1_, 2 * ay - y0_, 2 * az - z1, 2 * az - z0)
    ZONES.append(("head", "FRAME") + fold(*S.HEAD_SNORKEL))
    for xa_, xb_ in S.HEAD_CAGE:
        ZONES.append(("head", "FRAME") + fold(xa_, xb_, ay + 5.5 + 16.0 + 2.0, ay + 60, 0, 60))
    ZONES.append(("head", "FRAME") + fold(-S.HEAD_W / 2, S.HEAD_W / 2, ay + 5.5 + 21.6, ay + 5.5 + 24.0, S.AXIS_HEAD[1] + 2.0 + 2.0, 60))
    px, py, pz, pr = S.HEAD_PODS
    ZONES.append(("head", "STEEL") + fold(-S.HEAD_W, -px, py - pr, py + pr, pz - pr, pz + pr))
    ZONES.append(("head", "STEEL") + fold(px, S.HEAD_W, py - pr, py + pr, pz - pr, pz + pr))
    vx0, vx1, vy0, vy1, vz0, vz1 = S.VISOR
    ZONES.append(("head", "EYE", vx0 - 0.2, vx1 + 0.2, 2 * ay - vy1 - 0.1, 2 * ay - vy0 + 0.1, 2 * az - vz1 - 0.1, 2 * az - vz0 + 0.1))
    # ---------------- arms: doors (vehicle) / armour (robot)
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        xo = xb if s > 0 else xa
        up, fo = P[f"upper_{n}"], P[f"fore_{n}"]
        bu, bf = up.bounding_box(), fo.bounding_box()
        # door panel line on the forearm (vehicle: rear door / robot: forearm plate) + handle on the upper arm
        y0, y1 = S.T_Y0 - 8.0, S.ELB[0] - 9.0 - 1.5
        ring = box(min(xo, xo - s * 0.6), max(xo, xo - s * 0.6), y0, y1, 2.2, 16.2) - box(min(xo, xo - s * 0.7), max(xo, xo - s * 0.7), y0 + 0.6, y1 - 0.6, 2.8, 15.6)
        fo = fo - ring
        fo = fo - box(min(xo, xo - s * 0.5), max(xo, xo - s * 0.5) + 1 if s > 0 else max(xo, xo - s * 0.5), y1 - 7.0, y1 - 3.0, 12.2, 13.8)   # recessed door handle
        fo = fo + box(min(xo, xo - s * 0.5), max(xo, xo - s * 0.5), y1 - 6.4, y1 - 3.6, 12.6, 13.0)
        ZONES.append((f"fore_{n}", "STEEL", min(xo, xo - s * 0.6) - 0.05, max(xo, xo - s * 0.6) + 0.05, y1 - 7.1, y1 - 2.9, 12.1, 13.9))
        # gauntlet: raised chamfered armour on the robot-front face of the forearm (vehicle: door top rail)
        gz = 18.0
        g = M.hull(box(xa + 0.6, xb - 0.6, S.T_Y0 - 7.0, S.ELB[0] - 11.5, gz - 0.01, gz + 0.01) +
                   box(xa + 1.6, xb - 1.6, S.T_Y0 - 6.0, S.ELB[0] - 12.5, gz - 0.01, gz + 1.4))
        fo = fo + g - box(xa, xb, (S.T_Y0 + S.ELB[0]) / 2 - 2.6, (S.T_Y0 + S.ELB[0]) / 2 - 2.0, gz + 0.8, gz + 2)
        # fist (pass 2): rounded gunmetal fist with knuckle row, finger grooves on the front and outer side, thumb
        fy0, fy1 = S.T_Y0 - 25.5, S.T_Y0 - 15.8
        fo = fo + box(xa, xb, fy1 - 0.5, S.T_Y0 - 9.0, 0.0, 18.0)        # forearm extension (+6 mm)
        fo = fo - box(xa - 1, xb + 1, fy0 - 8, fy1, -1, 25)
        rr = 1.6
        corners = [ell(x_, y_, z_, rr, rr, rr, 20) for x_ in (xa + 0.3 + rr, xb - 0.3 - rr) for y_ in (fy0 + rr, fy1 - 0.2)
                   for z_ in (2.6 + rr, 15.2 - rr)]
        fist = M.batch_hull(corners) + box(xa + 0.3, xb - 0.3, fy1 - 1.0, fy1 + 0.6, 2.6, 15.2)
        knuck = M.batch_hull([ell(x_, fy0 + 3.2, 15.0, 1.3, 1.6, 1.0, 20) for x_ in (xa + 1.8, xb - 1.8)])
        fist = fist + knuck
        for k in range(3):                                              # finger grooves (front + outer side)
            gx_ = xa + 0.3 + (xb - xa - 0.6) * (k + 1) / 4.0
            fist = fist - box(gx_ - 0.25, gx_ + 0.25, fy0 - 1, fy0 + 6.0, 13.6, 20)
        xi_f = xa + 0.3 if s > 0 else xb - 0.3
        thumb = M.hull(box(min(xi_f, xi_f - s * 0.5), max(xi_f, xi_f - s * 0.5), fy0 + 3.0, fy1 - 1.5, 9.0, 14.0) +
                       box(min(xi_f, xi_f + s * 1.0), max(xi_f, xi_f + s * 1.0), fy0 + 2.5, fy1 - 1.0, 8.5, 14.5))
        fo = fo + fist + thumb
        ZONES.append((f"fore_{n}", "JOINT", xa - 0.8, xb + 0.8, fy0 - 0.6, fy0 + 6.2, 13.4, 16.6))
        # upper arm: front fender around the shoulder wheel (robot: pauldron plate in front of the shoulder wheel).
        # Solid over the arm's outer 4.2 mm, a 1.4 mm lip over the tyre; only over the wheel's front 2/3 so the
        # forearm can still fold up 90 deg at the elbow; shoulders swing backward only (0..90) so it never meets the torso.
        WY = S.SH[0] - 11.0
        fy_a = S.ELB[0] + 8.8
        ar_in, ar_out = (xb - 4.2, xb) if s > 0 else (xa, xa + 4.2)
        fend = (cylx(ar_in, ar_out, WY, WR, WR + 2.9, 72) ^ box(ar_in, ar_out, fy_a, S.SH[0] - 0.4, 17.9, 60))
        lx0, lx1 = (xb - 0.01, xb + 1.5) if s > 0 else (xa - 1.5, xa + 0.01)
        lip = (cylx(lx0, lx1, WY, WR, WR + 2.9, 72) - cylx(lx0 - 1, lx1 + 1, WY, WR, WR + 1.5, 72)) ^ box(lx0, lx1, fy_a, S.SH[0] - 0.4, 17.9, 60)
        fend = fend + lip + box(ar_in, ar_out, fy_a, S.SH[0] - 10.6, 12.0, 18.5)        # anchor into the arm
        gx0, gx1 = (lx1 - 0.5, lx1 + 1) if s > 0 else (lx0 - 1, lx0 + 0.5)
        fend = fend - (cylx(gx0, gx1, WY, WR, WR + 2.9, 72) - cylx(gx0 - 1, gx1 + 1, WY, WR, WR + 2.5, 72))   # flare edge groove
        up = up + fend
        ZONES.append((f"upper_{n}", "FRAME", min(ar_in, lx0) - 0.1, max(ar_out, lx1) + 0.1, fy_a - 0.1, S.SH[0] - 0.3, WR + 3.0, WR + 4.0))
        P[f"upper_{n}"], P[f"fore_{n}"] = up, fo
    # ---------------- legs: tonneau-covered bed (robot: armoured thighs/shins), rear arches, tailgate feet
    for s, n in ((1, "R"), (-1, "L")):
        la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
        lo_ = lb if s > 0 else la
        th = P[f"thigh_{n}"]
        top = S.FOOT_Z - 0.6                       # tonneau surface height
        y_a, y_b = S.KNEE[0] + 9.0 + 1.5, S.HIP[0] - 9.0 - 1.5
        th = th + box(la, lb, y_a, y_b, 17.9, top)                                       # cover body
        th = th - box(la + 1.6, lb - 1.6, y_a + 4.0, y_a + 4.5, top - 0.5, top + 1)     # cover fold seams
        th = th - box(la + 1.6, lb - 1.6, y_b - 4.5, y_b - 4.0, top - 0.5, top + 1)
        th = th + box(min(lo_, lo_ - s * 2.0), max(lo_, lo_ - s * 2.0), y_a - 0.5, y_b + 0.5, top - 0.01, S.FOOT_Z)   # bed rail
        th = th - box(la + 3.2, lb - 3.2, y_a + 1.6, y_b - 1.6, top - 1.6, top + 1)       # bed tub / armour inset
        for k in range(int((lb - la - 6.4) / 3.0)):
            rx = la + 4.6 + k * 3.0
            th = th + box(rx, rx + 1.0, y_a + 1.6, y_b - 1.6, top - 1.61, top - 0.9)
        ZONES.append((f"thigh_{n}", "FRAME", la + 3.1, lb - 3.1, y_a + 1.5, y_b - 1.5, top - 1.7, top - 0.8))
        # bed side: raised panel + stake-pocket caps
        th = th + box(min(lo_, lo_ + s * 0.5), max(lo_, lo_ + s * 0.5), y_a + 1.0, y_b - 1.0, 4.0, top - 2.0)
        P[f"thigh_{n}"] = th
        sh = P[f"shin_{n}"]
        sy_a, sy_b = 12.5, S.KNEE[0] - 9.0 - 1.5
        sh = sh + box(la, lb, sy_a, sy_b, 17.9, top)
        sh = sh - box(la + 1.6, lb - 1.6, sy_b - 4.5, sy_b - 4.0, top - 0.5, top + 1)
        sh = sh - box(la + 3.2, lb - 3.2, sy_a + 1.6, sy_b - 5.6, top - 1.6, top + 1)
        for k in range(int((lb - la - 6.4) / 3.0)):
            rx = la + 4.6 + k * 3.0
            sh = sh + box(rx, rx + 1.0, sy_a + 1.6, sy_b - 5.6, top - 1.61, top - 0.9)
        ZONES.append((f"shin_{n}", "FRAME", la + 3.1, lb - 3.1, sy_a + 1.5, sy_b - 5.5, top - 1.7, top - 0.8))
        sh = sh + box(min(lo_, lo_ - s * 2.0), max(lo_, lo_ - s * 2.0), 2.0, sy_b + 0.5, top - 0.01, S.FOOT_Z)
        # tailgate (foot rear face y = 2 = robot sole): panel line, handle, tail lights flush with the sole
        sh = sh - box(la - 1, lb + 1, 1.4, 2.6, S.FOOT_Z - 6.2, S.FOOT_Z - 5.7)           # tailgate crease (continuous)
        sh = sh - box(la - 1, lb + 1, 1.4, 2.6, 4.3, 4.8)                                   # rear step bumper line
        ZONES.append((f"shin_{n}", "FRAME", la - 0.1, lb + 0.1, 1.0, 3.2, -0.1, 4.9))
        tlx = lb - 3.8 if s > 0 else la + 0.8
        sh = sh - box(tlx, tlx + 3.0, 1.5, 2.6, 6.0, S.FOOT_Z - 1.4)
        sh = sh + box(tlx + 0.3, tlx + 2.7, 2.0, 2.8, 6.3, S.FOOT_Z - 1.7)
        ZONES.append((f"shin_{n}", "TAIL", tlx + 0.2, tlx + 2.8, 1.9, 2.9, 6.2, S.FOOT_Z - 1.6))
        # robot toe: chamfer the foot's front top edge
        sh = sh - M.hull(box(la - 1, lb + 1, 12.6, 12.7, S.FOOT_Z - 5.0, S.FOOT_Z + 0.5) + box(la - 1, lb + 1, 9.0, 12.7, S.FOOT_Z + 0.1, S.FOOT_Z + 0.5))
        # knee armour on the shin top (gold) just below the knee
        ky = S.KNEE[0]
        cap = M.hull(box(la + 1.2, lb - 1.2, ky - 16.0, ky - 9.0 - 1.4, top - 0.01, top + 0.2) + box(la + 2.4, lb - 2.4, ky - 15.0, ky - 9.0 - 2.0, top - 0.01, top + 1.4))
        sh = sh + cap
        ZONES.append((f"shin_{n}", "ACCENT", la + 1.1, lb - 1.1, ky - 16.1, ky - 10.3, top + 0.15, top + 1.6))
        # rear fender around the rear wheel (robot: calf armour): solid over the shin's outer 4.2 mm + lip
        WYb = 21.0
        ar_in, ar_out = (lb - 4.2, lb) if s > 0 else (la, la + 4.2)
        fend = cylx(ar_in, ar_out, WYb, WR, WR + 2.9, 72) ^ box(ar_in, ar_out, 4.0, sy_b + 0.5, top - 1.0, 60)
        lx0, lx1 = (lb - 0.01, lb + 1.5) if s > 0 else (la - 1.5, la + 0.01)
        lip = (cylx(lx0, lx1, WYb, WR, WR + 2.9, 72) - cylx(lx0 - 1, lx1 + 1, WYb, WR, WR + 1.5, 72)) ^ box(lx0, lx1, 4.0, sy_b + 0.5, top - 1.0, 60)
        fend = fend + lip
        gx0, gx1 = (lx1 - 0.5, lx1 + 1) if s > 0 else (lx0 - 1, lx0 + 0.5)
        fend = fend - (cylx(gx0, gx1, WYb, WR, WR + 2.9, 72) - cylx(gx0 - 1, gx1 + 1, WYb, WR, WR + 2.5, 72))
        sh = sh + fend
        ZONES.append((f"shin_{n}", "FRAME", min(ar_in, lx0) - 0.1, max(ar_out, lx1) + 0.1, 4.0, sy_b + 0.6, WR + 3.0, WR + 4.0))
        P[f"shin_{n}"] = sh
    # ---------------- limb armour edges: 2 mm chamfers on the robot-front (vehicle-top) long edges, outside keep-outs
    def chamfer(part, xe, sgn, y0, y1, ztop, ch):
        w = M.hull(box(min(xe, xe + sgn), max(xe, xe + sgn), y0, y1, ztop - ch, ztop + 2) +
                   box(min(xe - sgn * ch, xe + sgn), max(xe - sgn * ch, xe + sgn), y0, y1, ztop, ztop + 2))
        P[part] = P[part] - (w - ko)
    for s_, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s_ * S.ARM_X[0], s_ * S.ARM_X[1]))
        for xe, sg in ((xa, -1), (xb, 1)):
            chamfer(f"fore_{n}", xe, sg, S.T_Y0 - 20.0, S.ELB[0], 18.0, 1.8)
        la, lb = sorted((s_ * S.LEG_X[0], s_ * S.LEG_X[1]))
        lo_ = lb if s_ > 0 else la
        chamfer(f"thigh_{n}", lo_, s_, S.KNEE[0], S.HIP[0], S.FOOT_Z, 1.6)
        chamfer(f"shin_{n}", lo_, s_, 0.0, S.KNEE[0], S.FOOT_Z, 1.6)
    # ---------------- underbody: 45 deg undercut on the outer bottom edges (shadow line = ground clearance, prints fine)
    def undercut(part, xe, sgn, y0, y1, ch):
        w = M.hull(box(min(xe, xe + sgn), max(xe, xe + sgn), y0, y1, -1, ch) +
                   box(min(xe - sgn * (ch + 1), xe + sgn), max(xe - sgn * (ch + 1), xe + sgn), y0, y1, -1, 0))
        P[part] = P[part] - (w - ko)
    for s_, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s_ * S.ARM_X[0], s_ * S.ARM_X[1]))
        xo = xb if s_ > 0 else xa
        undercut(f"fore_{n}", xo, s_, S.T_Y0 - 21.0, S.ELB[0], 2.2)
        la, lb = sorted((s_ * S.LEG_X[0], s_ * S.LEG_X[1]))
        lo_ = lb if s_ > 0 else la
        undercut(f"thigh_{n}", lo_, s_, S.KNEE[0], S.HIP[0], 2.2)
    for s_, n in ((1, "R"), (-1, "L")):
        la, lb = sorted((s_ * S.LEG_X[0], s_ * S.LEG_X[1]))
        w = M.hull(box(la - 1, lb + 1, 1.0, 2.01, -1, 2.4) + box(la - 1, lb + 1, 1.0, 4.4, -1, 0.0))   # tailgate bottom
        P[f"shin_{n}"] = P[f"shin_{n}"] - (w - ko)
    # ---------------- spinning wheels: front on the upper arms (shoulder wheels), rear on the shins
    WHEELS.clear()
    axles, wheel_parts, new_joints = {}, {}, []
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        xo = xb if s > 0 else xa
        WY = S.SH[0] - 11.0
        for part, xo_, W, wy in ((f"upper_{n}", xo, 5.4, WY), (f"shin_{n}", (S.LEG_X[1] if s > 0 else -S.LEG_X[1]), 8.0, 21.0)):
            ax, wh = spin_wheel(xo_, s, W, wy, WR, WR, c)
            # beadlock ring + 10 bolt heads on the rim face (inside the 0.8 mm rim recess)
            xb_ = c + W                                   # local outer face
            Xw = (lambda a_, b_: (xo_ + a_, xo_ + b_)) if s > 0 else (lambda a_, b_: (xo_ - b_, xo_ - a_))
            ring = cylx(*Xw(xb_ - 0.85, xb_ - 0.3), wy, WR, 0.62 * WR, 72) - cylx(*Xw(xb_ - 1, xb_), wy, WR, 0.53 * WR, 72)
            wh = wh + ring
            for k in range(10):
                a_ = 2 * math.pi * k / 10 + 0.15
                by, bz = wy + 0.575 * WR * math.cos(a_), WR + 0.575 * WR * math.sin(a_)
                wh = wh + cylx(*Xw(xb_ - 0.5, xb_ - 0.08), by, bz, 0.42, 16)
                bx0, bx1 = Xw(xb_ - 0.32, xb_)
                ZONES.append((("wheel_F" if part.startswith("upper") else "wheel_B") + n, "CHROME", bx0 - 0.05, bx1 + 0.05, by - 0.5, by + 0.5, bz - 0.5, bz + 0.5))
            wn = ("wheel_F" if part.startswith("upper") else "wheel_B") + n
            axles[part] = ax
            wheel_parts[wn] = wh
            x0w, x1w = sorted((xo_ + s * c, xo_ + s * (c + W)))
            WHEELS.append((wn, x0w, x1w, wy, WR, WR))
            new_joints.append((wn, part, wn, wy, WR, x0w, x1w, (0, 60)))
            xc0, xc1 = sorted((xo_ + s * (W + c - 0.35 - WHEEL_TC - 0.05), xo_ + s * (W + c - 0.3)))
            ZONES.append((part, "CHROME", xc0, xc1, wy - WHEEL_RC - 0.1, wy + WHEEL_RC + 0.1, WR - WHEEL_RC - 0.1, WR + WHEEL_RC + 0.1))
    WHEEL_JOINTS[:] = new_joints
    for k in P:
        orig = parts[k]
        add = P[k] - orig
        keep = P[k] ^ orig
        P[k] = (keep + (add - ko)) ^ box(-200, 200, -200, 400, 0, 200)
        pcs = [p for p in P[k].decompose() if p.volume() > 0.5]
        out = pcs[0]
        for p in pcs[1:]:
            out = out + p
        P[k] = out
    for k, ax in axles.items():
        P[k] = P[k] + ax
    P.update(wheel_parts)
    return P
