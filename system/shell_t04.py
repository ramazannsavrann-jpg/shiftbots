"""ShiftBot T-04 "Sirocco" shell: autonomous desert-racing buggy <-> robot on the proven X-hinge skeleton.
Vehicle mode = robot lying FACE UP (+Y = car front, +Z = up = robot front). Same rules as shell_t01/t03: added detail
never enters a joint keep-out zone, nothing below the bed, the factory re-validates everything.

Why a buggy (T-03 critic plateau 6.3, structural blockers of a pickup on this skeleton):
  * a pickup needs a tall closed cab -> here the vehicle is an OPEN buggy: no cab, no windshield (no "windshield on
    the robot chest" trope); the top of the torso is an armoured power-core module inside a roll cage
  * wheels outside the body read as fins on a pickup -> on a buggy they are authentic: front wheels on A-arms with
    coil-over shocks (= the robot's upper arms), rear wheels on trailing arms beside the engine (= the shins)
  * legs side by side read as two crates -> the two thighs form one flat-4 boxer engine (one cylinder bank per leg,
    the seam between the legs = the crankcase split), exhausts and muffler on the shins
"""
import math, os, sys
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S
from skeleton import box, rotx
from shell_t01 import cylx, keepout, spin_wheel, WHEEL_TC, WHEEL_RC
from shell_t03 import ell, prism_x, prism_y, cyl_y


def tube(p0, p1, r, seg=14):
    """Round bar between two points (hull of two spheres)."""
    return M.hull(M.sphere(r, seg).translate(list(p0)) + M.sphere(r, seg).translate(list(p1)))


def head_builder(c):
    """Robot-pose head (stands above the hinge axis, face = +Z). Desert-runner helmet: rounded dome, dark face
    recess with two round goggle lenses (glow), respirator with twin side filters ('mandibles'), goggle strap,
    neck scarf panel with folds at the back. Original: no faceplate grille/crest/antennae (no Transformers face)."""
    ay, az0 = S.AXIS_HEAD
    HW = S.HEAD_W / 2
    az = az0 + 2.0
    y0 = ay + 5.5
    HZ = 9.0
    HEAD_ZONES.clear()
    neck = box(-5.6, 5.6, ay, ay + 8.0, az0 - 4.6, az0 + 5.6) + cylx(-6.4, 6.4, ay + 6.0, az0 + 1.0, 4.6, 48)

    def shell(d, seg=56):
        return M.batch_hull([ell(0, y0 + 3.0, az - 0.6, HW - 2.8 + d, 3.0 + d, HZ - 1.6 + d, seg),
                             ell(0, y0 + 11.0, az, HW - 0.4 + d, 5.0 + d, HZ - 0.2 + d, seg),
                             ell(0, y0 + 19.5, az - 0.2, HW - 0.6 + d, 5.4 + d, HZ - 0.5 + d, seg),
                             ell(0, y0 + 26.5, az - 1.2, HW - 3.4 + d, 3.6 + d, HZ - 2.4 + d, seg)])
    sk = shell(0.0)
    zf = az + HZ                                       # face plane (robot front)
    # face recess (dark): goggles band + respirator, framed by the helmet rim
    face = M.hull(box(-HW + 2.6, HW - 2.6, y0 + 4.0, y0 + 19.6, zf - 3.2, zf + 3) + box(-HW + 4.2, HW - 4.2, y0 + 2.0, y0 + 21.0, zf - 1.8, zf + 3))
    helmet = sk - face
    HEAD_ZONES.append(("FRAME", (-HW + 2.4, HW - 2.4, y0 + 1.8, y0 + 21.2, zf - 3.4, zf + 3)))
    # goggles: two round lens barrels + steel rims, strap band around the dome
    gy = y0 + 15.2
    for gx in (-5.2, 5.2):
        barrel = M.cylinder(3.0, 3.7, 3.7, 40).translate([gx, gy, zf - 3.3])
        rim = M.cylinder(0.8, 3.9, 3.9, 40).translate([gx, gy, zf - 0.8]) - M.cylinder(2, 3.0, 3.0, 40).translate([gx, gy, zf - 1.0])
        lens = M.cylinder(0.6, 3.0, 3.0, 40).translate([gx, gy, zf - 0.9])
        helmet = helmet + barrel + rim + lens
        HEAD_ZONES.append(("STEEL", (gx - 4.0, gx + 4.0, gy - 4.0, gy + 4.0, zf - 0.85, zf + 0.1)))
        HEAD_ZONES.append(("EYE", (gx - 3.05, gx + 3.05, gy - 3.05, gy + 3.05, zf - 0.95, zf - 0.25)))
    helmet = helmet + box(-1.4, 1.4, gy - 1.2, gy + 1.2, zf - 3.3, zf - 1.0)          # goggle bridge
    strap = (shell(0.55, 48) - sk) ^ box(-HW - 2, HW + 2, gy - 1.5, gy + 1.5, az - HZ - 2, zf - 2.0)
    helmet = helmet + strap
    HEAD_ZONES.append(("FRAME", (-HW - 1.5, HW + 1.5, gy - 1.6, gy + 1.6, az - HZ - 2, zf - 1.9)))
    # respirator: rounded centre canister with slots + twin angled side filters
    ry = y0 + 7.6
    resp = M.hull(box(-3.4, 3.4, ry - 3.4, ry + 3.0, zf - 3.2, zf - 2.0) + box(-2.6, 2.6, ry - 2.6, ry + 2.3, zf - 0.6, zf - 0.5))
    for k in range(4):
        resp = resp - box(-2.2, 2.2, ry - 2.0 + k * 1.2, ry - 1.6 + k * 1.2, zf - 1.2, zf + 1)
    helmet = helmet + resp
    HEAD_ZONES.append(("STEEL", (-3.6, 3.6, ry - 3.6, ry + 3.2, zf - 3.3, zf - 0.4)))
    for sx in (-1, 1):
        flt = M.cylinder(3.0, 2.0, 2.0, 32).rotate([0, sx * 28, 0]).translate([sx * 6.6, ry - 0.6, zf - 3.4])
        flt = flt - M.cylinder(1.0, 1.2, 1.2, 24).rotate([0, sx * 28, 0]).translate([sx * 7.4, ry - 0.6, zf - 1.2])
        helmet = helmet + flt
        HEAD_ZONES.append(("ACCENT", (sx * 6.6 - 3.2, sx * 6.6 + 3.2, ry - 2.8, ry + 1.6, zf - 3.5, zf + 0.2)))
    # helmet ridge (single low dorsal ridge front-to-back, not a crest) + ear vents
    ridge = (shell(0.8, 48) - sk) ^ box(-0.9, 0.9, y0 + 20.0, y0 + 40, az - HZ, zf + 2)
    helmet = helmet + ridge
    for sx in (-1, 1):
        for k in range(3):
            helmet = helmet - box(min(sx * (HW - 1.5), sx * (HW + 2)), max(sx * (HW - 1.5), sx * (HW + 2)), y0 + 9.5 + k * 1.6, y0 + 10.2 + k * 1.6, az - 3.0, az + 2.0)
    # neck scarf (shemagh) at the back/bottom: draped panel with folds
    scarf = M.hull(box(-HW + 1.0, HW - 1.0, y0 - 1.0, y0 + 6.0, az0 - 4.4, az - 2.0) + box(-HW + 3.0, HW - 3.0, y0 + 7.5, y0 + 8.0, az0 - 4.0, az - 4.0))
    for k in range(5):
        fx = -HW + 4.0 + k * (2 * HW - 8.0) / 4
        scarf = scarf + tube((fx, y0 - 0.6, az0 - 4.0), (fx * 0.9, y0 + 7.0, az0 - 3.4), 0.8, 10)
    helmet = helmet + scarf
    HEAD_ZONES.append(("CLOTH", (-HW - 0.5, HW + 0.5, y0 - 1.6, y0 + 8.4, az0 - 6, az - 1.8)))
    S.VISOR = (0, 0, 0, 0, 0, 0)
    return neck, helmet

ZONES = []          # (part, material, x0, x1, y0, y1, z0, z1) in the print pose
ARMOR = {}          # snap-on armour per part (print pose), printed separately (hybrid scheme, T-04 pass 3)
HEAD_ZONES = []     # (material, box in ROBOT pose) for the head, folded in dress()
CORE_ONLY = [False]  # T-05 reuses this dress for the mechanical core only (body styling comes from SDF armour)
WHEEL_JOINTS = []
WHEELS = []
WR = 17.0

PROPORTIONS = dict(TW=50.0, T_Y0=78.0, T_Y1=136.0, T_Z=34.0, HEAD_W=28.0, HEAD_Z=7.0, HEAD_AZ=11.5, HEAD_KY=1.4,
                   LEG_X=(0.9, 25.0), KNEE_Y=40.0, ARM_IN=1.6, ARM_W=11.0, SH_DROP=11.0, ELB_DROP=36.0, FOOT_Z=26.0,
                   WHEEL_R=WR, POCKET_Y=47.0, GABLE_A=26.0, HEAD_BUILDER=head_builder, HEAD_DZ=4.0, HEAD_JX=19.0,
                   HEAD_MID=29.4, RANGES={'sh': (0, 90), 'hip': (0, 30), 'el': (-60, 0)})

DECK = 30.0          # side deck height (vehicle top beside the core)
REAR = 32.0          # rear deck / firewall height
CORE_TOP = 34.6      # power-core module top (robot: chest plate)
HOOP_Y = (87.8, 91.0)


def zone(part, mat, *b):
    ZONES.append((part, mat) + tuple(b))


def dress(parts, joints, c=None):
    c = S.C if c is None else c
    R_of = {j[0]: S.joint_radius(j[0]) for j in joints}
    ko = keepout(joints, R_of, c)
    P = dict(parts)
    ZONES.clear()
    TW, T0, T1, TZ = S.TW, S.T_Y0, S.T_Y1, S.T_Z
    hw = TW / 2
    ay, az = S.AXIS_HEAD
    t = P["torso"]
    # ================================================================ torso = buggy chassis front + power core + cage
    if not CORE_ONLY[0]:
        # body top profile (full width): rear deck REAR, step down to the side deck, cowl, nose sloping to the front
        air = prism_x([(T0 - 12, REAR), (93.0, REAR), (95.0, DECK), (118.0, DECK), (124.0, DECK - 1.0), (T1 + 3, 24.0),
                       (T1 + 3, 70), (T0 - 12, 70)], -60, 60)
        t = t - air
        # power-core module (robot: chest plate): 45 deg chamfered plateau, centre keel, glowing cooling slits
        cy0, cy1 = 95.5, 117.5
        core = M.hull(box(-14.5, 14.5, cy0, cy1, DECK - 0.01, DECK) + box(-14.5 + (CORE_TOP - DECK), 14.5 - (CORE_TOP - DECK),
                      cy0 + (CORE_TOP - DECK), cy1 - (CORE_TOP - DECK), CORE_TOP - 0.01, CORE_TOP))
        t = t + core
        zt = CORE_TOP
        for k, yy in enumerate((103.0, 106.4, 109.8)):                     # three transverse cooling slits (amber glow)
            w_ = 6.2 - 0.0 * k
            t = t - box(-w_, w_, yy - 0.55, yy + 0.55, zt - 1.0, zt + 1)
            t = t + box(-w_ + 0.3, w_ - 0.3, yy - 0.35, yy + 0.35, zt - 1.01, zt - 0.55)
            zone("torso", "AMBER", -w_, w_, yy - 0.6, yy + 0.6, zt - 1.05, zt - 0.5)
        # armour panel seams on the core top + bolt heads in the four corners
        for xx in (-7.6, 7.6):
            t = t - box(xx - 0.25, xx + 0.25, cy0 + 5.4, cy1 - 5.4, zt - 0.5, zt + 1)
        for xx in (-8.6, 8.6):
            for yy in (cy0 + 6.2, cy1 - 6.2):
                t = t + M.cylinder(0.5, 0.75, 0.75, 16).translate([xx, yy, zt - 0.01])
                zone("torso", "STEEL", xx - 0.9, xx + 0.9, yy - 0.9, yy + 0.9, zt - 0.02, zt + 0.6)
        zone("torso", "ACCENT", -0.9, 0.9, cy0 + 3.0, cy1 - 3.0, zt - 0.2, zt + 1.3)
        t = t + M.hull(box(-0.8, 0.8, cy0 + 4.0, cy1 - 4.0, zt - 0.01, zt + 0.01) + box(-0.3, 0.3, cy0 + 5.0, cy1 - 5.0, zt - 0.01, zt + 0.9))
        # core side armour: dark grille bands on the 45 deg flanks (robot: chest vents)
        for sx in (-1, 1):
            for k in range(5):
                yy = cy0 + 6.0 + k * 2.2
                xa_ = sx * 12.6
                t = t - M.hull(box(min(xa_, xa_ - sx * 0.01), max(xa_, xa_ - sx * 0.01), yy, yy + 0.8, DECK + 1.0, DECK + 1.01) +
                               box(min(sx * 10.6, sx * 10.61), max(sx * 10.6, sx * 10.61), yy, yy + 0.8, DECK + 3.2, DECK + 3.21) +
                               box(min(sx * 14.0, sx * 15.0), max(sx * 14.0, sx * 15.0), yy, yy + 0.8, DECK + 0.6, DECK + 0.61))
            zone("torso", "FRAME", min(sx * 10.0, sx * 15.2), max(sx * 10.0, sx * 15.2), cy0 + 5.6, cy0 + 16.8, DECK - 0.1, DECK + 3.8)
        # ---------------- roll cage (black tube): main hoop behind the core, 45 deg down-tubes beside the core
        hy = sum(HOOP_Y) / 2
        rt = 1.6
        x_post, x_top, z_k, z_top = 16.6, 11.8, 41.0, 46.0
        cage = None
        for sx in (-1, 1):
            post = tube((sx * x_post, hy, REAR - 1.0), (sx * x_post, hy, z_k), rt)
            knee = tube((sx * x_post, hy, z_k), (sx * x_top, hy, z_top), rt)
            down = tube((sx * x_top, hy, z_top), (sx * (x_top + 2.6), hy + (z_top - DECK + 0.5), DECK - 0.5), rt)
            foot = M.cylinder(1.4, 2.6, 2.6, 24).translate([sx * x_post, hy, REAR - 0.6])            # hoop base plates
            foot2 = M.cylinder(1.2, 2.4, 2.4, 24).translate([sx * (x_top + 2.6), hy + (z_top - DECK + 0.5), DECK - 0.4])
            part = post + knee + down + foot + foot2
            cage = part if cage is None else cage + part
        cage = cage + tube((-x_top, hy, z_top), (x_top, hy, z_top), rt)
        # LED light bar on the hoop top (4 pods, facing the car front = robot up)
        lb = box(-11.0, 11.0, HOOP_Y[0], HOOP_Y[1], z_top + 0.4, z_top + 3.6)
        lb = lb + M.hull(box(-11.0, 11.0, HOOP_Y[0] + 0.6, HOOP_Y[1], z_top + 0.4, z_top + 0.41) + box(-9.0, 9.0, HOOP_Y[0] + 1.2, HOOP_Y[1] - 0.2, z_top - 1.0, z_top - 0.99))
        cage = cage + lb
        for k in range(4):
            lx = -7.8 + k * 5.2
            cage = cage - box(lx - 2.0, lx + 2.0, HOOP_Y[1] - 0.5, HOOP_Y[1] + 1, z_top + 1.0, z_top + 3.0)
            zone("torso", "LED", lx - 2.05, lx + 2.05, HOOP_Y[1] - 0.6, HOOP_Y[1] + 0.05, z_top + 0.95, z_top + 3.05)
        t = t + cage
        zone("torso", "FRAME", -x_post - 3.0, x_post + 3.0, HOOP_Y[0] - 2.8, HOOP_Y[1] + 2.8, REAR - 0.8, z_top + 3.7)
        for sx in (-1, 1):
            x0_, x1_ = sorted((sx * (x_top - 2.0), sx * (x_top + 5.0)))
            zone("torso", "FRAME", x0_, x1_, HOOP_Y[1] - 0.2, hy + (z_top - DECK + 0.5) + 2.7, DECK - 0.8, z_top + 0.1)
        # rear deck: fuel cell filler cap + twin tie-down rails (robot: belt buckle area)
        t = t + M.cylinder(0.8, 2.6, 2.6, 32).translate([0, 83.0, REAR - 0.01])
        t = t - M.cylinder(1.0, 1.6, 1.6, 24).translate([0, 83.0, REAR + 0.4])
        zone("torso", "STEEL", -2.8, 2.8, 80.2, 85.8, REAR - 0.05, REAR + 1.0)
        for xx in (-9.0, 9.0):
            t = t + box(xx - 0.6, xx + 0.6, T0 + 1.2, HOOP_Y[0] - 1.8, REAR - 0.01, REAR + 0.8)
        # ---------------- nose: hood scoop, rally lamps, grille strip, skid plate, tube bumper wings
        hood = lambda y: DECK if y <= 118 else (DECK - (y - 118) / 6.0 if y <= 124 else DECK - 1.0 - (y - 124) * 5.0 / (T1 + 3 - 124))
        scoop = M.hull(box(-7.5, 7.5, 117.0, 118.0, DECK - 0.01, DECK + 2.4) + box(-6.0, 6.0, 126.5, 127.0, hood(127) - 0.01, hood(127) + 0.2))
        t = t + scoop
        t = t - M.hull(box(-6.0, 6.0, 117.6, 117.61, DECK + 0.4, DECK + 2.0) + box(-6.0, 6.0, 121.0, 121.01, DECK + 0.4, DECK + 1.0))
        zone("torso", "FRAME", -6.3, 6.3, 116.8, 121.2, DECK + 0.2, DECK + 2.6)
        for sx in (-1, 1):                                                    # round rally lamps on the nose corners
            lx = sx * 17.5
            zc = hood(128) + 1.8
            lamp = cyl_y(lx, 124.5, 131.0, zc, 3.3, 40)
            t = t + lamp - cyl_y(lx, 130.4, 132.0, zc, 2.5, 40)
            t = t + cyl_y(lx, 130.0, 130.45, zc, 2.4, 40)
            zone("torso", "LED", lx - 2.6, lx + 2.6, 129.9, 130.5, zc - 2.6, zc + 2.6)
            zone("torso", "FRAME", lx - 3.4, lx + 3.4, 124.4, 131.1, zc - 3.4, zc + 3.4)
            zone("torso", "LED", lx - 2.6, lx + 2.6, 129.9, 130.5, zc - 2.6, zc + 2.6)
        # front fascia above the head drum: grille slots
        g0, g1 = S.HEAD_AZ + S.HEAD_Z + c + 1.6, 23.6
        for k in range(7):
            gx = -9.0 + k * 3.0
            t = t - box(gx - 0.8, gx + 0.8, T1 - 1.2, T1 + 4, g0, g1)
        zone("torso", "FRAME", -10.0, 10.0, T1 - 1.4, T1 + 4, g0 - 0.1, g1 + 0.1)
        # bumper wings either side of the drum (dark skid plate) + tow eyes
        for s in (-1, 1):
            bx0, bx1 = sorted((s * (S.HEAD_W / 2 + c + 1.6), s * (hw + 0.4)))
            bump = M.hull(box(bx0, bx1, T1 - 0.3, T1 + 1.6, 1.4, 12.0) + box(bx0 + 0.6, bx1 - 0.6, T1 - 0.3, T1 + 2.6, 2.6, 10.6))
            t = t + bump
            zone("torso", "FRAME", bx0 - 0.05, bx1 + 0.05, T1 - 0.1, T1 + 2.7, 1.3, 12.1)
        # shoulder blocks = front corners: rounded caps with a tow eye (robot: shoulder tops)
        pad_y0 = S.SH[0] + 9.0 + c + 0.8
        for sx in (-1, 1):
            xin, xout = sx * (hw - 3.0), sx * (S.ARM_X[1] - 0.3)
            cap = M.hull(box(min(xin, xout), max(xin, xout), pad_y0, pad_y0 + 0.01, 1.4, 14.0) +
                         box(min(xin, xout) + 0.6, max(xin, xout) - 0.6, pad_y0 + 3.6, pad_y0 + 3.61, 2.2, 12.0) +
                         box(min(xin, xout), max(xin, xout), pad_y0, pad_y0 + 2.4, 1.4, 13.2))
            cap = cap - box(min(xin, xout) - 1, max(xin, xout) + 1, pad_y0 + 1.6, pad_y0 + 2.0, 12.6, 30)
            zone("torso", "FRAME", min(xin, xout) - 0.1, max(xin, xout) + 0.1, pad_y0 - 0.1, pad_y0 + 3.8, 1.3, 14.2)
            t = t + cap + box(min(sx * (hw - 4.0), sx * hw), max(sx * (hw - 4.0), sx * hw), T1 - 2.0, pad_y0 + 1.0, 0.8, 21.5)
            fx = sx * (abs(xin) + abs(xout)) / 2
            t = t - cyl_y(fx, pad_y0 + 3.2, pad_y0 + 4.2, 7.2, 2.4)
            t = t + cyl_y(fx, pad_y0 + 3.0, pad_y0 + 3.55, 7.2, 2.0)
            zone("torso", "AMBER", fx - 2.2, fx + 2.2, pad_y0 + 3.3, pad_y0 + 3.8, 5.0, 9.4)
        # ---------------- chassis sides: exposed space-frame bay (recess + triangulated tubes) between the wheels
        for sx in (-1, 1):
            xo = sx * hw
            y_a, y_b, z_a, z_b = 99.5, 117.0, 19.4, 27.6
            rec = box(min(xo, xo - sx * 1.6), max(xo, xo - sx * 1.6) + (0 if sx > 0 else 0), y_a, y_b, z_a, z_b)
            rec = rec + box(min(xo, xo + sx * 2), max(xo, xo + sx * 2), y_a, y_b, z_a, z_b)
            t = t - rec
            xt = xo - sx * 0.7
            rails = tube((xt, y_a + 1.0, z_a + 1.4), (xt, y_b - 1.0, z_a + 1.4), 0.95) + tube((xt, y_a + 1.0, z_b - 1.4), (xt, y_b - 1.0, z_b - 1.4), 0.95)
            n = 3
            for k in range(n):
                ya_ = y_a + 1.0 + k * (y_b - y_a - 2.0) / n
                yb_ = y_a + 1.0 + (k + 1) * (y_b - y_a - 2.0) / n
                za_, zb_ = (z_a + 1.4, z_b - 1.4) if k % 2 == 0 else (z_b - 1.4, z_a + 1.4)
                rails = rails + tube((xt, ya_, za_), (xt, yb_, zb_), 0.85)
            t = t + rails
            zone("torso", "FRAME", min(xo, xo - sx * 1.7) - 0.05, max(xo, xo - sx * 1.7) + 0.05, y_a - 0.05, y_b + 0.05, z_a - 0.05, z_b + 0.05)
            # side deck edge chamfer (robot: tapered chest edges)
            ch = 2.4
            t = t - M.hull(box(min(xo, xo + sx), max(xo, xo + sx), T0 - 1, 124.0, DECK - ch, DECK + 6) +
                           box(min(xo - sx * ch, xo + sx), max(xo - sx * ch, xo + sx), T0 - 1, 124.0, DECK, DECK + 6))
            t = t - M.hull(box(min(xo, xo + sx), max(xo, xo + sx), T0 - 1, 93.0, REAR - ch, REAR + 6) +
                           box(min(xo - sx * ch, xo + sx), max(xo - sx * ch, xo + sx), T0 - 1, 93.0, REAR, REAR + 6))
        # waist: the chassis narrows behind the side frame (robot: V chest -> waist -> hip block)
        for sx in (-1, 1):
            wx = 18.4
            cut = M.hull(box(min(sx * wx, sx * 40), max(sx * wx, sx * 40), 88.2, 93.0, -1, 60) +
                         box(min(sx * hw, sx * 40), max(sx * hw, sx * 40), 88.2, 99.4, -1, 60))
            t = t - cut
            zone("torso", "FRAME", min(sx * (wx - 0.1), sx * 40), max(sx * (wx - 0.1), sx * 40), 88.1, 99.5, -1, 60)
        # rear deck lip over the hip hinges (robot: waist armour plate in front of the hip knuckles)
        lip = prism_x([(T0 + 1.0, REAR), (T0 - 7.5, REAR), (T0 - 7.5, 29.2), (T0 - 5.8, 27.6), (T0 + 1.0, 24.0)], -hw + 1.0, hw - 1.0)
        t = t + lip
        zone("torso", "FRAME", -hw + 0.9, hw - 0.9, T0 - 7.6, T0 - 4.4, 27.4, REAR + 0.05)

    P["torso"] = t
    # ---------------- head: drum grooves on the hinge knuckle (vehicle: front winch / robot: neck)
    h = P["head"]
    for gxx in np.arange(-9.1, 9.2, 1.4):
        h = h - (cylx(gxx - 0.3, gxx + 0.3, ay, az, S.HEAD_Z + 1.0, 64) - cylx(gxx - 1, gxx + 1, ay, az, S.HEAD_Z - 0.35, 64))
    P["head"] = h
    zone("head", "FRAME", -S.HEAD_JX - 0.5, S.HEAD_JX + 0.5, ay - S.HEAD_Z - 0.6, ay + S.HEAD_Z + 0.3, -1, az + S.HEAD_Z + 0.5)

    def fold(x0, x1, y0_, y1_, z0, z1):
        return (x0, x1, 2 * ay - y1_, 2 * ay - y0_, 2 * az - z1, 2 * az - z0)
    for mat, bb in HEAD_ZONES:
        zone("head", mat, *fold(*bb))
    # ================================================================ arms: front suspension (upper) + side pods (fore)
    WY = S.SH[0] - 11.0
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        xo, xi = (xb, xa) if s > 0 else (xa, xb)
        up, fo = P[f"upper_{n}"], P[f"fore_{n}"]
        # A-arm: two raised tubes from the inner pivots to the wheel hub carrier on the upper arm top
        ztop = 18.0
        hub = (xo - s * 2.2, WY)
        ya0, ya1 = S.ELB[0] + 9.0 + c + 1.2, S.SH[0] - 9.0 - c - 1.2
        aarm = tube((xi + s * 1.4, ya0, ztop + 0.2), (hub[0], hub[1] - 1.5, ztop + 0.2), 1.25) + \
            tube((xi + s * 1.4, ya1, ztop + 0.2), (hub[0], hub[1] + 1.5, ztop + 0.2), 1.25)
        up = up + aarm
        up = up + M.cylinder(1.4, 1.9, 1.9, 24).translate([hub[0], hub[1], ztop - 0.01])          # ball-joint boss
        zone(f"upper_{n}", "FRAME", min(xi, xo) - 0.1, max(xi, xo) + 0.1, ya0 - 1.5, ya1 + 1.5, ztop + 0.3, ztop + 1.6)
        zone(f"upper_{n}", "STEEL", hub[0] - 2.0, hub[0] + 2.0, hub[1] - 2.0, hub[1] + 2.0, ztop + 0.3, ztop + 1.5)
        # coil-over shock: 45 deg from the hub carrier up toward the chassis (robot: hydraulic bicep)
        sb = (xo - s * 2.6, WY + 4.6, ztop - 0.6)
        st = (xi + s * 2.4, WY + 4.6, ztop + (abs(sb[0] - (xi + s * 2.4))))
        body = tube(sb, st, 1.0, 16)
        up = up + body
        L = math.dist(sb, st)
        for k in range(7):                                             # spring coils (discs normal to the shock axis)
            f = 0.18 + 0.1 * k
            p = [sb[i] + (st[i] - sb[i]) * f for i in range(3)]
            disc = M.cylinder(0.55, 2.0, 2.0, 24, center=True).rotate([0, -45 * s, 0]).translate(p)
            up = up + disc
        cap_ = M.sphere(1.5, 16).translate(list(st))
        up = up + cap_
        zone(f"upper_{n}", "ACCENT", min(sb[0], st[0]) - 2.2, max(sb[0], st[0]) + 2.2, WY + 2.2, WY + 7.0, ztop - 0.7, st[2] + 2.0)
        if not CORE_ONLY[0]:
            # side pods on the forearms: raised pod top with intake + nerf rail on the outer face
            py0, py1 = S.T_Y0 - 14.0, S.ELB[0] - 11.5
            pod = M.hull(box(xa + 0.4, xb - 0.4, py0, py1, ztop - 0.01, ztop) + box(xa + 1.8, xb - 1.8, py0 + 2.0, py1 - 1.4, ztop + 1.8, ztop + 1.81))
            fo = fo + pod
            fo = fo - M.hull(box(xa + 2.6, xb - 2.6, py1 - 1.5, py1 - 1.49, ztop + 0.4, ztop + 1.5) + box(xa + 2.6, xb - 2.6, py1 - 6.0, py1 - 5.99, ztop + 1.3, ztop + 1.5))
            zone(f"fore_{n}", "FRAME", xa + 2.4, xb - 2.4, py1 - 6.2, py1 - 1.3, ztop + 0.2, ztop + 1.9)
            rail_x = xo - s * 0.9
            fo = fo - box(min(xo, xo - s * 1.8), max(xo, xo - s * 1.8), py0 - 6.0, py1 + 3.0, 1.8, 5.6)
            fo = fo + tube((rail_x, py0 - 5.0, 3.7), (rail_x, py1 + 2.0, 3.7), 1.05)
            for yy in np.linspace(py0 - 3.0, py1, 4):
                fo = fo + box(min(xo, xo - s * 1.9), max(xo, xo - s * 1.9), yy - 0.5, yy + 0.5, 1.8, 5.6)
            zone(f"fore_{n}", "FRAME", min(xo, xo - s * 2.0) - 0.05, max(xo, xo - s * 2.0) + 0.05, py0 - 6.1, py1 + 3.1, 1.7, 5.7)
        # fist (gunmetal): rounded, knuckle row, finger grooves (vehicle: side-pod air box with louvres)
        fy0, fy1 = S.T_Y0 - 25.5, S.T_Y0 - 15.8
        fo = fo + box(xa, xb, fy1 - 0.5, S.T_Y0 - 9.0, 0.0, 18.0)
        fo = fo - box(xa - 1, xb + 1, fy0 - 8, fy1, -1, 25)
        rr = 1.6
        corners = [ell(x_, y_, z_, rr, rr, rr, 20) for x_ in (xa + 0.3 + rr, xb - 0.3 - rr) for y_ in (fy0 + rr, fy1 - 0.2)
                   for z_ in (2.6 + rr, 15.2 - rr)]
        fist = M.batch_hull(corners) + box(xa + 0.3, xb - 0.3, fy1 - 1.0, fy1 + 0.6, 2.6, 15.2)
        knuck = M.batch_hull([ell(x_, fy0 + 3.2, 15.0, 1.3, 1.6, 1.0, 20) for x_ in (xa + 1.8, xb - 1.8)])
        fist = fist + knuck
        for k in range(3):
            gx_ = xa + 0.3 + (xb - xa - 0.6) * (k + 1) / 4.0
            fist = fist - box(gx_ - 0.25, gx_ + 0.25, fy0 - 1, fy0 + 6.0, 13.6, 20)
        xi_f = xa + 0.3 if s > 0 else xb - 0.3
        thumb = M.hull(box(min(xi_f, xi_f - s * 0.5), max(xi_f, xi_f - s * 0.5), fy0 + 3.0, fy1 - 1.5, 9.0, 14.0) +
                       box(min(xi_f, xi_f + s * 1.0), max(xi_f, xi_f + s * 1.0), fy0 + 2.5, fy1 - 1.0, 8.5, 14.5))
        fo = fo + fist + thumb
        zone(f"fore_{n}", "JOINT", xa - 0.8, xb + 0.8, fy0 - 0.6, fy1 + 0.7, -1, 18.0)
        P[f"upper_{n}"], P[f"fore_{n}"] = up, fo
    # ================================================================ legs: boxer engine (thighs) + exhaust (shins)
    if not CORE_ONLY[0]:
        for s, n in ((1, "R"), (-1, "L")):
            la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
            li, lo_ = (la, lb) if s > 0 else (lb, la)          # inner (centre seam) / outer x
            X = lambda d: li + s * d                             # distance from the centre seam
            th = P[f"thigh_{n}"]
            zb = 18.0
            y_a, y_b = S.KNEE[0] + 9.0 + 1.5, S.HIP[0] - 9.0 - 1.5
            # crankcase half (centre), two finned cylinders pointing outward, cylinder heads + valve cover
            case = M.hull(box(*sorted((X(0.0), X(7.0))), y_a, y_b, zb - 0.01, zb + 4.5) + box(*sorted((X(0.0), X(5.6))), y_a + 1.0, y_b - 1.0, zb + 5.8, zb + 5.81))
            th = th + case
            cyl_r, zc = 3.4, zb + 3.6
            heads = None
            for yc in (y_a + 4.3, y_b - 4.3):
                barrel = cylx(*sorted((X(6.5), X(17.5))), yc, zc, cyl_r, 32)
                fins = None
                for k in range(7):
                    fx = 7.6 + k * 1.45
                    fin = cylx(*sorted((X(fx), X(fx + 0.7))), yc, zc, cyl_r + 1.0, 32)
                    fins = fin if fins is None else fins + fin
                th = th + ((barrel + fins) ^ box(-99, 99, -99, 999, zb - 0.01, 99))
                head = M.hull(box(*sorted((X(17.5), X(21.8))), yc - 4.0, yc + 4.0, zb - 0.01, zb + 7.2) +
                              box(*sorted((X(17.5), X(21.0))), yc - 3.4, yc + 3.4, zb + 7.8, zb + 7.81))
                heads = head if heads is None else heads + head
            heads = M.hull(heads)
            th = th + heads
            vc = M.hull(box(*sorted((X(21.8), X(23.4))), y_a + 0.6, y_b - 0.6, zb + 0.6, zb + 6.4) + box(*sorted((X(21.8), X(22.6))), y_a + 1.2, y_b - 1.2, zb + 6.4, zb + 7.2))
            th = th + vc
            for yy in np.linspace(y_a + 2.0, y_b - 2.0, 4):
                th = th + cylx(*sorted((X(23.3), X(23.7))), yy, zb + 3.6, 0.55, 12)
            zone(f"thigh_{n}", "STEEL", min(X(6.2), X(17.6)), max(X(6.2), X(17.6)), y_a - 0.1, y_b + 0.1, zb - 0.2, zc + cyl_r + 1.2)
            zone(f"thigh_{n}", "FRAME", min(X(21.7), X(24.2)), max(X(21.7), X(24.2)), y_a + 0.4, y_b - 0.4, zb + 0.4, zb + 7.4)
            # air filter (vertical canister) on the crankcase + carb stack
            af = M.cylinder(5.2, 3.0, 3.0, 40).translate([X(3.6), (y_a + y_b) / 2, zb + 4.0])
            af = af + M.cylinder(0.6, 3.4, 3.4, 40).translate([X(3.6), (y_a + y_b) / 2, zb + 6.0])
            th = th + af
            for k in range(3):
                th = th - (M.cylinder(0.35, 3.1, 3.1, 40) - M.cylinder(0.35, 2.7, 2.7, 40)).translate([X(3.6), (y_a + y_b) / 2, zb + 7.2 + k * 0.6])
            zone(f"thigh_{n}", "ACCENT", min(X(0.2), X(7.2)), max(X(0.2), X(7.2)), (y_a + y_b) / 2 - 3.6, (y_a + y_b) / 2 + 3.6, zb + 3.9, zb + 9.4)
            # exhaust headers from each head down along the outer edge, toward the knee (robot: thigh hydraulics)
            for yc in (y_a + 4.3, y_b - 4.3):
                th = th + tube((X(19.6), yc, zb + 0.9), (X(19.6), y_a - 0.4, zb + 0.9), 0.95)
            zone(f"thigh_{n}", "CHROME", min(X(18.4), X(20.8)), max(X(18.4), X(20.8)), y_a - 1.6, y_b + 0.5, zb - 0.2, zb + 2.0)
            # engine bay floor (thigh body top) in dark
            P[f"thigh_{n}"] = th
            sh = P[f"shin_{n}"]
            sy_a, sy_b = 12.5, S.KNEE[0] - 9.0 - 1.5
            # muffler canister across the shin top + heat shield ribs, tail pipe out of the foot
            mz, mr = zb + 2.6, 3.2
            muff = cylx(*sorted((X(4.0), X(19.0))), (sy_a + sy_b) / 2 + 1.0, mz, mr, 40) ^ box(-99, 99, -99, 999, zb - 0.01, 99)
            sh = sh + muff
            for k in range(5):
                sh = sh - (cylx(*sorted((X(6.0 + k * 2.6), X(6.5 + k * 2.6))), (sy_a + sy_b) / 2 + 1.0, mz, mr + 1, 40) -
                           cylx(*sorted((X(5.0 + k * 2.6), X(7.5 + k * 2.6))), (sy_a + sy_b) / 2 + 1.0, mz, mr - 0.35, 40))
            zone(f"shin_{n}", "STEEL", min(X(3.9), X(19.1)), max(X(3.9), X(19.1)), sy_a - 0.1, sy_b + 0.1, zb - 0.2, mz + mr + 0.2)
            # trailing-arm rail along the outer shin top (robot: shin armour edge)
            sh = sh + M.hull(box(*sorted((X(20.0), X(24.1))), sy_a + 0.5, sy_b, zb - 0.01, zb + 0.01) + box(*sorted((X(20.8), X(23.4))), sy_a + 1.2, sy_b - 0.8, zb + 2.0, zb + 2.01))
            zone(f"shin_{n}", "FRAME", min(X(19.9), X(24.2)), max(X(19.9), X(24.2)), sy_a + 0.4, sy_b + 0.1, zb - 0.1, zb + 2.1)
            # foot = rear bumper/tail panel: tail lamps on the rear face (y = 2, the robot sole), exhaust tip, tow bar
            tlx = lb - 4.2 if s > 0 else la + 1.2
            sh = sh - box(tlx, tlx + 3.0, 1.5, 2.6, 13.0, S.FOOT_Z - 2.4)
            sh = sh + box(tlx + 0.3, tlx + 2.7, 2.0, 2.8, 13.3, S.FOOT_Z - 2.7)
            zone(f"shin_{n}", "TAIL", tlx + 0.2, tlx + 2.8, 1.9, 2.9, 13.2, S.FOOT_Z - 2.6)
            ex = X(6.0)
            sh = sh - cyl_y(ex, 1.0, 4.0, 9.0, 2.2, 32)
            sh = sh + (cyl_y(ex, 2.6, 3.2, 9.0, 2.6, 32) - cyl_y(ex, 1.0, 4.0, 9.0, 2.0, 32))
            zone(f"shin_{n}", "CHROME", ex - 2.8, ex + 2.8, 1.0, 3.4, 6.2, 11.8)
            sh = sh - box(la - 1, lb + 1, 1.4, 2.6, 4.3, 4.8)                                   # rear step line
            zone(f"shin_{n}", "FRAME", la - 0.1, lb + 0.1, 1.0, 3.2, -0.1, 4.9)
            # robot toe: chamfer the foot's front top edge; knee armour plate below the knee
            sh = sh - M.hull(box(la - 1, lb + 1, 12.6, 12.7, S.FOOT_Z - 5.0, S.FOOT_Z + 0.5) + box(la - 1, lb + 1, 9.0, 12.7, S.FOOT_Z + 0.1, S.FOOT_Z + 0.5))
            P[f"shin_{n}"] = sh
    # ---------------- limb armour edges: chamfers on the robot-front (vehicle-top) long edges, outside keep-outs
    def chamfer(part, xe, sgn, y0, y1, ztop, ch):
        w = M.hull(box(min(xe, xe + sgn), max(xe, xe + sgn), y0, y1, ztop - ch, ztop + 2) +
                   box(min(xe - sgn * ch, xe + sgn), max(xe - sgn * ch, xe + sgn), y0, y1, ztop, ztop + 2))
        P[part] = P[part] - (w - ko)
    for s_, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s_ * S.ARM_X[0], s_ * S.ARM_X[1]))
        for xe, sg in ((xa, -1), (xb, 1)):
            chamfer(f"fore_{n}", xe, sg, S.T_Y0 - 20.0, S.ELB[0], 18.0, 1.4)
    # ---------------- underbody: 45 deg undercut on the outer bottom edges (shadow line = ground clearance)
    def undercut(part, xe, sgn, y0, y1, ch):
        w = M.hull(box(min(xe, xe + sgn), max(xe, xe + sgn), y0, y1, -1, ch) +
                   box(min(xe - sgn * (ch + 1), xe + sgn), max(xe - sgn * (ch + 1), xe + sgn), y0, y1, -1, 0))
        P[part] = P[part] - (w - ko)
    for s_, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s_ * S.ARM_X[0], s_ * S.ARM_X[1]))
        undercut(f"fore_{n}", xb if s_ > 0 else xa, s_, S.T_Y0 - 21.0, S.ELB[0], 1.6)
    for s_, n in ((1, "R"), (-1, "L")):
        la, lb = sorted((s_ * S.LEG_X[0], s_ * S.LEG_X[1]))
        w = M.hull(box(la - 1, lb + 1, 1.0, 2.01, -1, 2.4) + box(la - 1, lb + 1, 1.0, 4.4, -1, 0.0))
        P[f"shin_{n}"] = P[f"shin_{n}"] - (w - ko)
    # ================================================================ spinning wheels (beadlock rims, knobby tyres)
    WHEELS.clear()
    axles, wheel_parts, new_joints = {}, {}, []
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        xo = xb if s > 0 else xa
        for part, xo_, W, wy in ((f"upper_{n}", xo, 7.0, WY), (f"shin_{n}", (S.LEG_X[1] if s > 0 else -S.LEG_X[1]), 10.0, 21.0)):
            ax, wh = spin_wheel(xo_, s, W, wy, WR, WR, c)
            xb_ = c + W
            Xw = (lambda a_, b_: (xo_ + a_, xo_ + b_)) if s > 0 else (lambda a_, b_: (xo_ - b_, xo_ - a_))
            ring = cylx(*Xw(xb_ - 0.85, xb_ - 0.3), wy, WR, 0.62 * WR, 72) - cylx(*Xw(xb_ - 1, xb_), wy, WR, 0.53 * WR, 72)
            wh = wh + ring
            wn = ("wheel_F" if part.startswith("upper") else "wheel_B") + n
            for k in range(10):
                a_ = 2 * math.pi * k / 10 + 0.15
                by, bz = wy + 0.575 * WR * math.cos(a_), WR + 0.575 * WR * math.sin(a_)
                wh = wh + cylx(*Xw(xb_ - 0.5, xb_ - 0.08), by, bz, 0.42, 16)
                bx0, bx1 = Xw(xb_ - 0.32, xb_)
                zone(wn, "CHROME", bx0 - 0.05, bx1 + 0.05, by - 0.5, by + 0.5, bz - 0.5, bz + 0.5)
            axles[part] = ax
            wheel_parts[wn] = wh
            x0w, x1w = sorted((xo_ + s * c, xo_ + s * (c + W)))
            WHEELS.append((wn, x0w, x1w, wy, WR, WR))
            new_joints.append((wn, part, wn, wy, WR, x0w, x1w, (0, 60)))
            xc0, xc1 = sorted((xo_ + s * (W + c - 0.35 - WHEEL_TC - 0.05), xo_ + s * (W + c - 0.3)))
            zone(part, "CHROME", xc0, xc1, wy - WHEEL_RC - 0.1, wy + WHEEL_RC + 0.1, WR - WHEEL_RC - 0.1, WR + WHEEL_RC + 0.1)
    WHEEL_JOINTS[:] = new_joints
    ARMOR.clear()
    if not CORE_ONLY[0]:
        # ================================================================ snap-on armour (hybrid scheme, printed separately)
        ARMOR.clear()
        arm = {}

        def add(part, shape, mat=None, bb=None):
            arm[part] = shape if part not in arm else arm[part] + shape
            if mat:
                zone(part, mat, *bb)

        def arch(x0, x1, wy, wz, r0, r1, y_lo, y_hi, z_lo):
            a = cylx(x0, x1, wy, wz, r1, 96) - cylx(x0 - 1, x1 + 1, wy, wz, r0, 96)
            return a ^ box(x0 - 1, x1 + 1, y_lo, y_hi, z_lo, 80)
        for s, n in ((1, "R"), (-1, "L")):
            # front fender + shoulder flare on the torso (vehicle: wheel arch over the front wheel / robot: broad shoulder pad)
            x_in, x_w = s * (hw - 0.2), s * (S.ARM_X[1] + 0.3 + 7.0 + 1.6)        # torso side .. beyond the tyre
            xa_, xb_ = sorted((s * (S.ARM_X[1] - 1.5), x_w))
            fa = arch(xa_, xb_, WY, WR, WR + 1.6, WR + 4.4, WY - 12.0, S.T_Y1 - 3.5, 27.0)
            shelf = M.hull(box(*sorted((x_in, s * (S.ARM_X[1] - 1.0))), WY - 9.5, WY + 14.0, 27.6, 30.6) +
                           box(*sorted((x_in, s * (S.ARM_X[1] - 3.0))), WY - 8.0, WY + 11.0, 30.6, 32.0))
            lip = arch(*sorted((x_w - s * 1.2, x_w + s * 0.4)), WY, WR, WR + 1.6, WR + 5.2, WY - 12.0, S.T_Y1 - 3.5, 27.0)
            f = fa + shelf + lip
            f = f - (arch(*sorted((x_w - s * 0.9, x_w - s * 0.5)), WY, WR, WR + 4.9, WR + 6, WY - 16, S.T_Y1, 26) )
            for k in range(4):                                                   # louvres on the shelf (brake cooling)
                yy = WY - 6.0 + k * 3.2
                f = f - box(*sorted((s * (hw + 2.5), s * (S.ARM_X[1] - 4.0))), yy, yy + 1.0, 31.2, 40)
            add("torso", f)
            zone("torso", "ACCENT", *sorted((x_w - s * 1.3, x_w + s * 0.5)), WY - 16, S.T_Y1 - 3, WR + 1.0, WR + 5.4)
            # rear fender + calf guard on the shin (vehicle: rear wheel arch / robot: armoured calf)
            la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
            lo_ = lb if s > 0 else la
            WYb = 21.0
            xr = s * (S.LEG_X[1] + 0.3 + 10.0 + 1.6)
            ra = arch(*sorted((s * (S.LEG_X[1] - 2.0), xr)), WYb, WR, WR + 1.6, WR + 4.6, 3.0, 37.5, 27.0)
            rlip = arch(*sorted((xr - s * 1.2, xr + s * 0.4)), WYb, WR, WR + 1.6, WR + 5.4, 3.0, 37.5, 27.0)
            web = M.hull(box(*sorted((s * (S.LEG_X[1] - 2.0), s * (S.LEG_X[1] + 0.2))), 8.0, 34.0, 18.0, 30.0) +
                         box(*sorted((s * (S.LEG_X[1] - 2.0), s * (S.LEG_X[1] - 0.6))), 10.0, 32.0, 30.0, 36.0))
            rf = ra + rlip + web
            add(f"shin_{n}", rf)
            zone(f"shin_{n}", "ACCENT", *sorted((xr - s * 1.3, xr + s * 0.5)), 2.5, 38, WR + 1.0, WR + 5.6)
            # foot cap (vehicle: tail spoiler lip / robot: armoured toe cap)
            toe = M.hull(box(la + 0.4, lb - 0.4, 2.0, 12.0, S.FOOT_Z - 0.6, S.FOOT_Z) + box(la + 0.8, lb - 0.8, 2.0, 9.0, S.FOOT_Z + 3.4, S.FOOT_Z + 3.41))
            toe = toe - box(la - 1, lb + 1, 5.2, 5.7, S.FOOT_Z + 1.6, 40)
            add(f"shin_{n}", toe)
            zone(f"shin_{n}", "FRAME", la, lb, 1.9, 5.3, S.FOOT_Z + 0.2, S.FOOT_Z + 3.6)
            # knee guard on the shin top just below the knee
            kg = M.hull(box(la + 2.0, lb - 2.0, 29.0, 38.4, 17.99, 18.0) + box(la + 3.2, lb - 3.2, 30.5, 37.2, 23.4, 23.41))
            kg = kg - box(la - 1, lb + 1, 33.4, 33.9, 21.0, 30)
            add(f"shin_{n}", kg)
            zone(f"shin_{n}", "ACCENT", la + 3.0, lb - 3.0, 30.2, 37.6, 22.8, 23.6)
        for k, a in arm.items():
            a = (a - ko) ^ box(-200, 200, -200, 400, 0, 200)
            a = a - P[k]
            pcs = [p for p in a.decompose() if p.volume() > 2.0]
            out = pcs[0]
            for p in pcs[1:]:
                out = out + p
            ARMOR[k] = out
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
