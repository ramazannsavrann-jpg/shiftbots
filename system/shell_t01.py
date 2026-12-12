"""ShiftBot T-01 shell pass 1: pickup-truck skin on the validated skeleton (system/skeleton.py).
Rules: details are only added outside the joint keep-out zones (cylinder R+c+0.8 around every axis over the joint's
x-span, plus the cleared bands), parts stay inside the print envelope (z >= 0), and the whole thing is re-validated.
Vehicle mode = robot lying face up; +Y = car front. Detail map:
  torso : hood (bonnet) with a centre power-bulge gap for the head, raked windshield + cab roof, grille + headlights on
          the front face (y max), A-pillars; front wheel housings on the shoulder blocks with front wheels
  head  : its robot-back (vehicle top when folded) is styled as a hood scoop; robot face (prints on the bed side):
          visor groove + jaw vents (shallow, bed-side engravings only 0.6 mm deep)
  arms  : door panels on the outside faces (panel lines + door handle) - they are the cab sides
  thighs: bed side walls with a rail on top; shins: rear wheels on the outer faces; feet: tailgate + tail lights
"""
import json, math, os, sys
import numpy as np
from manifold3d import Manifold as M
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S
from skeleton import box, rotx

HERE = os.path.dirname(os.path.abspath(__file__))
SEG = 48
ZONES = []    # (part, material, x0, x1, y0, y1, z0, z1) print pose; triangles whose centroid is inside get that paint
WHEEL_JOINTS = []   # spin joints added by dress(): (name, parent, child, y, z, x0, x1, range)
WHEELS = []   # (part, x0, x1, y, z, r) in the print pose, filled by dress(); used by the renderer for tyre paint


def cylx(x0, x1, y, z, r, seg=SEG):
    return M.cylinder(x1 - x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])


def keepout(joints, R_of, c=None):
    c = S.C if c is None else c
    """Union of the zones no added detail may enter."""
    ko = None
    for jn, pa, ch, y, z, x0, x1, rng in joints:
        R = R_of[jn]
        k = cylx(x0 - 0.6, x1 + 0.6, y, z, R + c + 0.8)
        ko = k if ko is None else ko + k
    return ko


def teardrop_x(r, x0, x1, y, z):
    return S.teardrop_x(r, x0, x1, y, z)


WHEEL_RP, WHEEL_RC, WHEEL_TC = 1.8, 3.0, 1.0
WR = 13.5          # tyre radius = axle height (bottom on the bed); pass 9: 12 -> 13.5 (critic: off-road wheels)      # axle pin radius, hub-cap radius, hub-cap thickness


def spin_wheel(xo, side, W, y, z, r, c):
    """Print-in-place spinning wheel on the outer face x = xo of a part (side = +1 right / -1 left).
    Returns (axle, wheel): axle (pin + hub cap) belongs to the parent part, the wheel is its own body that spins
    on it with clearance c everywhere (bore and counterbore are teardrops, so no hole ceiling needs a bridge).
    The tyre's inner bottom edge is chamfered so the first layers stay >= 1 mm from the parent (elephant's foot)."""
    def X(a, b):                     # local x (0 = parent face, + = outward) -> world interval
        return (xo + a, xo + b) if side > 0 else (xo - b, xo - a)
    xa, xb = c, c + W                # wheel occupies local [c, c+W]
    tyre = cylx(*X(xa, xb), y, z, r, 72)
    ch = 0.7                         # tyre edge chamfers (outer edges, both sides)
    for e in (xa, xb):
        a0, a1 = (e - 0.01, e + ch) if e == xa else (e - ch, e + 0.01)
        cone = M.cylinder(ch + 0.01, r - ch if e == xa else r, r if e == xa else r - ch, 72)
        cone = cone.rotate([0, 90, 0]).translate([0, y, z])
        cone = cone.translate([X(a0, a1)[0], 0, 0]) if side > 0 else cone.mirror([1, 0, 0]).translate([X(a0, a1)[1], 0, 0])
        tyre = (tyre - cylx(*X(a0, a1), y, z, r + 1, 72)) + (cone ^ cylx(*X(a0, a1), y, z, r + 1, 72))
    rim_r = r * 0.62
    tyre = tyre - cylx(*X(xb - 0.8, xb + 0.2), y, z, rim_r, 64)                    # rim recess
    hub_r = WHEEL_RC + c + 0.9
    for k in range(5):                                                               # 5 spokes
        a = 72 * k + 18
        sp = box(*X(xb - 0.8 - 0.01, xb - 0.35), -0.8, 0.8, hub_r - 0.5, rim_r + 0.2).rotate([a, 0, 0]).translate([0, y, z])
        tyre = tyre + sp
    tyre = tyre + cylx(*X(xb - 0.8 - 0.01, xb - 0.35), y, z, hub_r, 48)             # hub ring
    n_lug = 16                                                                       # off-road lugs: staggered
    for k in range(n_lug):                                                           # half-width grooves
        a = 360.0 * k / n_lug + 360.0 / n_lug / 2
        mid = (xa + xb) / 2
        g1 = box(*X(xa - 0.2, mid + 0.4), -0.55, 0.55, r - 0.9, r + 0.5).rotate([a, 0, 0]).translate([0, y, z])
        g2 = box(*X(mid - 0.4, xb + 0.2), -0.55, 0.55, r - 0.9, r + 0.5).rotate([a + 180.0 / n_lug, 0, 0]).translate([0, y, z])
        tyre = tyre - g1 - g2
    tyre = tyre - (cylx(*X((xa + xb) / 2 - 0.3, (xa + xb) / 2 + 0.3), y, z, r + 1, 72) - cylx(*X(xa, xb), y, z, r - 0.5, 72))   # centre rib groove
    # bore + hub-cap counterbore (teardrops point up: printable hole ceilings)
    tyre = tyre - teardrop_x(WHEEL_RP + c, *X(xa - 1, xb + 1), y, z)
    cb0 = xb - 0.35 - WHEEL_TC - c
    tyre = tyre - teardrop_x(WHEEL_RC + c, *X(cb0, xb + 1), y, z)
    # elephant's-foot relief: chamfer the inner bottom edge of the tyre
    relief = M.hull(box(*X(xa - 0.5, xa + 0.9), y - 8, y + 8, -1, -0.99) + box(*X(xa - 0.5, xa - 0.49), y - 8, y + 8, -1, 1.4))
    tyre = tyre - relief
    axle = cylx(*X(-0.6, cb0 + c + 0.01), y, z, WHEEL_RP, 40) + cylx(*X(cb0 + c, xb - 0.35), y, z, WHEEL_RC, 48)
    return axle, tyre


def dress(parts, joints, c=None):
    c = S.C if c is None else c
    R_of = {j[0]: S.joint_radius(j[0]) for j in joints}
    ko = keepout(joints, R_of, c)
    P = dict(parts)
    TW, T0, T1, TZ = S.TW, S.T_Y0, S.T_Y1, S.T_Z
    hw = S.HEAD_W / 2 + c + 0.6
    # ---------------- torso: lower the cab front into hood + windshield, grille + lights on the front face
    t = P["torso"]
    roof_z = TZ
    hood_z = TZ - 7.0
    ws0, ws1 = 98.0, 108.0                                  # windshield foot/top along Y
    # hood region (y > ws1): cut down to hood height, leave a 1.2 mm raised centre rim around the head bulge gap
    t = t - box(-TW / 2 - 1, TW / 2 + 1, ws1, T1 + 5, hood_z, 40)
    # hood power-bulge + panel line (head is hidden underneath now)
    t = t + box(-7, 7, ws1 + 2, T1 - 3, hood_z - 0.01, hood_z + 1.2)
    # pass 9c: ShiftBots chest emblem on the bulge - raised gold chevron badge (robot chest / vehicle hood badge)
    from manifold3d import CrossSection as CS_
    ey = (ws1 + 2 + T1 - 3) / 2 + 2.0
    badge = CS_([[(-5.2, 3.2), (0.0, -3.6), (5.2, 3.2), (3.4, 3.2), (0.0, -1.2), (-3.4, 3.2)]])
    badge = M.extrude(badge, 0.7).translate([0, ey, hood_z + 1.19])
    t = t + badge
    ZONES.append(("torso", "ACCENT", -5.4, 5.4, ey - 3.8, ey + 3.4, hood_z + 1.25, hood_z + 2.1))
    t = t - box(-TW / 2 + 3, TW / 2 - 3, T1 - 2.0, T1 - 1.4, hood_z - 0.6, hood_z + 2)
    # raked windshield: wedge from roof (y=ws0) down to hood (y=ws1)
    wedge = M.hull(box(-TW / 2 - 1, TW / 2 + 1, ws0, ws0 + 0.01, roof_z, 40) + box(-TW / 2 - 1, TW / 2 + 1, ws1, ws1 + 0.01, hood_z, 40)
                   + box(-TW / 2 - 1, TW / 2 + 1, ws1, ws1 + 0.01, 40, 41))
    t = t - wedge
    ZONES.clear()
    ZONES.append(("torso", "GLASS", -TW / 2 + 2.7, TW / 2 - 2.7, ws0 + 0.7, ws1 - 0.7, hood_z - 0.6, roof_z))
    for sx in (-1, 1):
        ZONES.append(("torso", "GLASS", min(sx * TW / 2, sx * (TW / 2 - 0.75)), max(sx * TW / 2, sx * (TW / 2 - 0.75)),
                      T0 + 3.9, ws0 - 0.9, hood_z + 0.5, roof_z - 1.5))
    ay, az = S.AXIS_HEAD
    vx0, vx1, vy0, vy1, vz0, vz1 = S.VISOR                  # robot pose -> folded 180 about the head axis
    ZONES.append(("head", "STEEL", -S.HEAD_W / 2 - 0.5, S.HEAD_W / 2 + 0.5, ay - 5.9, ay + S.HEAD_Z + 0.3, -1, 2 * S.HEAD_Z + 2))   # neck / hinge knuckle: dark
    ZONES.append(("head", "EYE", vx0 - 0.2, vx1 + 0.2, 2 * ay - vy1 - 0.1, 2 * ay - vy0 + 0.1, 2 * az - vz1 - 0.1, 2 * az - vz0 + 0.1))
    # pass 6: raised gold hood stripes (chest stripes in robot mode) + side hood vents
    for sx in (-1, 1):
        xa_, xb_ = sorted((sx * 9.0, sx * 11.5))
        t = t + box(xa_, xb_, ws1 + 2, T1 - 3, hood_z - 0.01, hood_z + 0.5)
        ZONES.append(("torso", "ACCENT", xa_ - 0.05, xb_ + 0.05, ws1 + 1.9, T1 - 2.9, hood_z + 0.05, hood_z + 0.6))
        for k in range(4):
            vx = sx * (14.8 + k * 1.6)
            t = t - box(vx - 0.4, vx + 0.4, ws1 + 5, ws1 + 14, hood_z - 0.6, hood_z + 1)
    # windshield glass recess + A-pillars (glass recessed 0.8 mm, pillars 2.5 mm stay proud)
    glass = M.hull(box(-TW / 2 + 2.8, TW / 2 - 2.8, ws0 + 1.0, ws0 + 1.01, roof_z - 1.6, roof_z - 1.0) +
                   box(-TW / 2 + 2.8, TW / 2 - 2.8, ws1 - 1.0, ws1 - 0.99, hood_z + 0.6, hood_z + 1.2)).translate([0, 0, -0.5])
    t = t - (glass - box(-hw - 1.0, hw + 1.0, 0, 1e3, -1, 1e3) * 0 if False else glass)
    # pass 9: split windshield (centre pillar) and an off-road light bar on the roof front edge (robot: upper belly)
    t = t + M.hull(box(-0.8, 0.8, ws0 + 0.5, ws0 + 0.51, roof_z - 2.0, roof_z) + box(-0.8, 0.8, ws1 - 0.5, ws1 - 0.49, hood_z, hood_z + 1.2))
    t = t + box(-16.0, 16.0, ws0 - 4.2, ws0 - 0.8, roof_z - 0.01, roof_z + 1.8)
    for k in range(4):
        lx = -12.0 + k * 8.0
        t = t - box(lx - 3.0, lx + 3.0, ws0 - 0.9, ws0 - 0.4, roof_z + 0.3, roof_z + 1.5)
        ZONES.append(("torso", "LED", lx - 3.05, lx + 3.05, ws0 - 1.2, ws0 - 0.3, roof_z + 0.25, roof_z + 1.55))
    # roof drip-rail grooves + rear cab window line
    for x in (-TW / 2 + 1.6, TW / 2 - 2.2):
        t = t - box(x, x + 0.6, T0 + 2, ws0, roof_z - 0.6, roof_z + 1)
    t = t - box(-TW / 2 + 4, TW / 2 - 4, T0 + 3.0, T0 + 3.6, roof_z - 0.6, roof_z + 1)
    for sx in (-1, 1):
        xw = sx * TW / 2
        t = t - box(min(xw, xw - sx * 0.6), max(xw, xw - sx * 0.6), T0 + 4.0, ws0 - 1.0, hood_z + 0.6, roof_z - 1.6)
    # pass 9 front: the head hinge knuckle sits low in the middle of the front face (robot mode: the neck), so the
    # grille is a band ABOVE it (z 15.6 .. hood - 1.4, clear of the head's swing) with the headlights at its ends,
    # chrome bumper bars flank the knuckle, the dark knuckle reads as the lower air intake.
    front = T1
    g0, g1 = 15.6, hood_z - 1.4
    gx = TW / 2 - 2.0
    t = t - box(-gx, gx, front - 1.2, front + 1, g0, g1)                                   # grille opening
    for k in range(int((g1 - g0 - 0.8) / 1.5)):                                            # horizontal grille bars
        zz = g0 + 0.8 + k * 1.5
        t = t + box(-gx + 0.6, gx - 0.6, front - 1.21, front - 0.5, zz, zz + 0.7)
    t = t + box(-0.6, 0.6, front - 1.21, front - 0.3, g0, g1)                             # centre bar
    ZONES.append(("torso", "FRAME", -gx + 0.05, gx - 0.05, front - 1.25, front - 0.25, g0 + 0.05, g1 - 0.05))
    ZONES.append(("torso", "CHROME", -0.65, 0.65, front - 1.3, front + 0.05, g0, g1))
    for s in (-1, 1):
        lx = s * (gx - 4.6)
        t = t - box(lx - 4.0, lx + 4.0, front - 1.6, front + 1, g0 + 0.4, g1 - 0.4)       # headlight pod recess
        t = t + box(lx - 3.6, lx + 3.6, front - 1.61, front - 0.6, g0 + 0.8, g1 - 0.8)    # lens
        ZONES.append(("torso", "LED", lx - 3.7, lx + 3.7, front - 0.7, front - 0.5, g0 + 0.7, g1 - 0.7))
        # chrome bumper bar beside the knuckle (outside the head's swing: |x| > head half-width + 1)
        bx0, bx1 = sorted((s * (S.HEAD_W / 2 + 1.4), s * (TW / 2 - 0.8)))
        bar = M.hull(box(bx0, bx1, front - 0.2, front + 1.2, 1.2, 6.8) + box(bx0 + 0.3, bx1 - 0.3, front - 0.2, front + 1.8, 2.0, 6.0))
        t = t + bar
        ZONES.append(("torso", "CHROME", bx0 - 0.05, bx1 + 0.05, front + 0.05, front + 1.85, 1.1, 6.9))
    P["torso"] = t
    # ---------------- front wheels on the shoulder blocks (outer faces), wheel arch cut first
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        # the shoulder block spans the arm x range for y in [SH, T1]; put the wheel at y=T1-6 (outside the shoulder keep-out?)
    # (wheels added below with keep-out subtraction)
    # ---------------- head: hood scoop on its vehicle-top (z max when folded), face on the bed side
    h = P["head"]
    hb = h.bounding_box()
    hx0, hy0, hz0, hx1, hy1, hz1 = hb
    # face (bed side, z = hz0): visor groove + two jaw vents, 0.6 mm deep engravings
    h = h - box(-6.0, 6.0, hy0 + 5.0, hy0 + 7.0, hz0 - 1, hz0 + 0.6)
    for x in (-3.0, 0.0, 3.0):
        h = h - box(x - 0.5, x + 0.5, hy0 + 1.5, hy0 + 3.5, hz0 - 1, hz0 + 0.6)
    # ribbed hinge drum (vehicle: winch/skid drum under the grille; robot: neck): three 0.5 mm circumferential grooves
    ay_, az_ = S.AXIS_HEAD
    for gxx in (-6.0, 0.0, 6.0):
        h = h - (cylx(gxx - 0.45, gxx + 0.45, ay_, az_, S.HEAD_Z + 1.0, 64) - cylx(gxx - 1, gxx + 1, ay_, az_, S.HEAD_Z - 0.5, 64))
    P["head"] = h
    # ---------------- arms: door panels on the outer faces (cab sides)
    for s, n in ((1, "R"), (-1, "L")):
        for part in (f"upper_{n}", f"fore_{n}"):
            m = P[part]
            bb = m.bounding_box()
            xo = bb[3] if s > 0 else bb[0]
            # panel line groove rectangle + handle
            y0, y1 = bb[1] + 2.5, bb[4] - 2.5
            ring = box(min(xo, xo - s * 0.6), max(xo, xo - s * 0.6), y0, y1, 2.0, 16.0) - box(min(xo, xo - s * 0.7), max(xo, xo - s * 0.7), y0 + 0.6, y1 - 0.6, 2.6, 15.4)
            m = m - ring
            if part.startswith("fore"):
                ZONES.append((part, "STEEL", bb[0] - 0.1, bb[3] + 0.1, S.T_Y0 - 19.5, S.T_Y0 - 9.6, 2.5, 14.5))   # gunmetal fists
                ZONES.append((part, "ACCENT", bb[0] - 0.1, bb[3] + 0.1, S.T_Y0 - 19.5, S.T_Y0 - 9.6, 13.2, 14.6))  # gold knuckle guard
            if part.startswith("upper"):
                m = m + box(min(xo, xo + s * 0.6), max(xo, xo + s * 0.6), y0 + 4, y0 + 8, 11.0, 12.2)
            P[part] = m
    # ---------------- legs: bed rail on top of the thighs (vehicle top), rear wheels on the shins, tailgate on feet
    for s, n in ((1, "R"), (-1, "L")):
        la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
        th = P[f"thigh_{n}"]
        bb = th.bounding_box()
        th = th + box(la if s < 0 else lb - 1.6, la + 1.6 if s < 0 else lb, S.KNEE[0] + 9.0 + 2.5, S.HIP[0] - 9.0 - 2.5, 18.0, S.FOOT_Z)   # bed wall + rail (clear of both joint bands)
        xo_ = lb if s > 0 else la
        th = th + box(min(xo_, xo_ + s * 1.6), max(xo_, xo_ + s * 1.6), S.KNEE[0] + 9.0 + 1.5, S.HIP[0] - 9.0 - 1.5, 1.0, S.FOOT_Z - 0.6)
        # bed: inner part of the leg top lowered to a floor at z=11, 2.4 mm outer wall stays (bed side)
        wx0, wx1 = (la + 2.4, lb - 0.0) if s < 0 else (la, lb - 2.4)
        th = th - box(wx0 + (0.0 if s < 0 else 0.0), wx1, S.KNEE[0] + 9.0 + 1.2, S.HIP[0] - 9.0 - 1.2, 11.0, 40)
        # floor ribs
        for k in range(3):
            yy = S.KNEE[0] + 12.0 + k * 4.5
            th = th + box(wx0 + 0.6, wx1 - 0.6, yy, yy + 1.2, 10.9, 11.8)
        # (2026-12-12) the thigh knee-cover plate was removed: it bridged 8 mm over the shin at a 0.35 mm gap and
        # would sag and fuse (printcheck.ceilings). Knee armour now sits on the shin (see below).
        P[f"thigh_{n}"] = th
        sh = P[f"shin_{n}"]
        wx0, wx1 = (la + 2.4, lb) if s < 0 else (la, lb - 2.4)
        sh = sh - box(wx0 + 1.0, wx1 - 1.0, 16.0, S.KNEE[0] - 9.0 - 2.5, 17.4, 40)   # shallow tonneau-cover panel line
        sh = sh + box(la if s < 0 else lb - 2.4, la + 2.4 if s < 0 else lb, 12.5, S.KNEE[0] - 9.0 - 1.2, 18.0, S.FOOT_Z)   # bed wall + rail
        # tailgate panel lines + tail light on the foot's rear face (y = 2)
        sh = sh - (box(la + 1.5, lb - 1.5, 1.4, 2.5, 3.0, S.FOOT_Z - 1.5) - box(la + 2.1, lb - 2.1, 1.0, 3.0, 3.6, S.FOOT_Z - 2.1))   # tailgate panel line
        toe = M.hull(box(la - 1, lb + 1, 12.6, 12.7, S.FOOT_Z - 6.5, S.FOOT_Z + 0.5) + box(la - 1, lb + 1, 7.5, 12.7, S.FOOT_Z + 0.1, S.FOOT_Z + 0.5))
        sh = sh - toe
        tlx = lb - 4.0 if s > 0 else la + 1.0
        sh = sh - box(tlx, tlx + 3.0, 1.5, 2.6, S.FOOT_Z - 7.5, S.FOOT_Z - 1.5)
        ZONES.append((f"shin_{n}", "TAIL", tlx + 0.2, tlx + 2.8, 1.9, 2.9, S.FOOT_Z - 7.3, S.FOOT_Z - 1.7))
        sh = sh + box(tlx + 0.3, tlx + 2.7, 2.0, 2.8, S.FOOT_Z - 7.2, S.FOOT_Z - 1.8)   # lens flush with the sole (robot stands on it)
        # knee armour on the shin top just below the knee (prints on the shin, no overhang); keep-out trims it
        ky = S.KNEE[0]
        cap = M.hull(box(la + 1.0, lb - 1.0, ky - 15.0, ky - 7.0, 17.9, 19.4) + box(la + 2.2, lb - 2.2, ky - 14.0, ky - 8.0, 17.9, 20.6))
        cap = cap - box(la, lb, ky - 11.3, ky - 10.8, 20.0, 21)
        sh = sh + cap
        ZONES.append((f"shin_{n}", "ACCENT", la + 0.9, lb - 0.9, ky - 15.1, ky - 6.9, 19.3, 21.0))      # gold knee armour top
        P[f"shin_{n}"] = sh
    # ---------------- pass 8: shoulder pads (robot V-taper / vehicle front fender flares) + chest edge chamfers
    t = P["torso"]
    pad_y0 = S.SH[0] + 9.0 + c + 0.7            # above the arm's +-90 deg swing slab
    for sx in (-1, 1):
        xin, xmid, xout = sx * 22.6, sx * 29.0, sx * (S.ARM_X[1] - 0.3)   # stops before the shoulder wheel (it sweeps above at -90)
        pad = M.hull(box(min(xin, xmid), max(xin, xmid), pad_y0, pad_y0 + 4.2, 0.8, 19.5) +
                     box(min(xin, xout), max(xin, xout), pad_y0, pad_y0 + 1.6, 1.6, 18.7))
        pad = pad - box(min(xin, xout) - 1, max(xin, xout) + 1, pad_y0 + 2.4, pad_y0 + 2.9, 17.4, 30)   # panel line
        t = t + pad
        # tie the pad into the torso body (inside |x| <= TW/2, clear of the arm sweep): at c >= 0.35 the pad starts
        # in front of the torso face and was a separate floating body (found by the factory 2026-12-12)
        t = t + box(min(sx * (TW / 2 - 4.0), sx * TW / 2), max(sx * (TW / 2 - 4.0), sx * TW / 2), T1 - 1.0, pad_y0 + 1.0, 0.8, 19.5)
        # chest / roof edge chamfers along Y (vehicle: rounded body sides)
        xe = sx * TW / 2
        for (y0_, y1_, ztop) in ((T0 - 1, ws0, roof_z), (ws1, T1 + 1, hood_z)):
            wedge = M.hull(box(min(xe, xe + sx), max(xe, xe + sx), y0_, y1_, ztop - 2.6, ztop + 1) +
                           box(min(xe - sx * 2.6, xe + sx), max(xe - sx * 2.6, xe + sx), y0_, y1_, ztop, ztop + 1))
            t = t - wedge
    # pass 9: crotch armour between the thighs (vehicle: centre tunnel between the two bed halves); |x| <= 2.6 keeps
    # 0.9 mm from the thighs' inner faces, which only move in their own planes
    crotch = M.hull(box(-2.6, 2.6, T0 - 12.0, T0 + 0.5, 3.0, 15.0) + box(-1.8, 1.8, T0 - 13.0, T0 + 0.5, 4.0, 14.0))
    t = t + crotch
    ZONES.append(("torso", "FRAME", -2.7, 2.7, T0 - 13.1, T0 - 0.2, 2.9, 15.1))
    P["torso"] = t
    # ---------------- spinning wheels: front on the upper arms (shoulder wheels in robot mode), rear on the shins
    WHEELS.clear()
    axles, wheel_parts, new_joints = {}, {}, []
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        xo = xb if s > 0 else xa
        for part, xo_, W, WY in ((f"upper_{n}", xo, 4.0, 111.0), (f"shin_{n}", (S.LEG_X[1] if s > 0 else -S.LEG_X[1]), 6.0, 24.0)):
            ax, wh = spin_wheel(xo_, s, W, WY, WR, WR, c)
            wn = ("wheel_F" if part.startswith("upper") else "wheel_B") + n
            axles[part] = ax
            wheel_parts[wn] = wh
            x0w, x1w = sorted((xo_ + s * c, xo_ + s * (c + W)))
            WHEELS.append((wn, x0w, x1w, WY, WR, WR))
            new_joints.append((wn, part, wn, WY, WR, x0w, x1w, (0, 60)))
            xc0, xc1 = sorted((xo_ + s * (W + c - 0.35 - WHEEL_TC - 0.05), xo_ + s * (W + c - 0.3)))
            ZONES.append((part, "CHROME", xc0, xc1, WY - WHEEL_RC - 0.1, WY + WHEEL_RC + 0.1, WR - WHEEL_RC - 0.1, WR + WHEEL_RC + 0.1))
    WHEEL_JOINTS[:] = new_joints
    # additions may never enter a joint keep-out zone; nothing below the bed; drop zero-volume slivers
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


if __name__ == "__main__":
    parts, joints = S.build()
    P = dress(parts, joints)
    joints = joints + list(WHEEL_JOINTS)
    rep = S.validate(P, joints, step=int(os.environ.get("STEP", 10)))
    print(json.dumps(rep, indent=1))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    for pn, ang in (("vehicle", {}), ("robot", {"head": 180})):
        Q = S.pose(P, joints, ang)
        for n, p in Q.items():
            S.save(p, os.path.join(HERE, "out", f"sh_{pn}_{n}.stl"))
    json.dump(rep, open(os.path.join(HERE, "out", "shell_report.json"), "w"), indent=1)
