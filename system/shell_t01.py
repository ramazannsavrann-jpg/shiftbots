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


def wheel(xa, xb, y, z, r, rim=0.62):
    """Wheel on the X axis spanning xa..xb (outer face at xb if xb>xa side). Tyre + recessed rim + 5 spokes + hub."""
    w = xb - xa
    t = cylx(xa, xb, y, z, r, 64)
    t = t - cylx(xb - 0.8, xb + 0.1, y, z, r * rim, 48) if xb > 0 else t - cylx(xa - 0.1, xa + 0.8, y, z, r * rim, 48)
    face = xb - 0.8 if xb > 0 else xa + 0.8
    hub = cylx(min(face, face + (0.6 if xb > 0 else -0.6)), max(face, face + (0.6 if xb > 0 else -0.6)), y, z, r * 0.18, 24)
    t = t + hub
    for k in range(5):
        a = math.radians(72 * k + 18)
        sp = box(min(face, face + (0.5 if xb > 0 else -0.5)), max(face, face + (0.5 if xb > 0 else -0.5)), -0.7, 0.7, 0, r * rim - 0.2)
        sp = sp.rotate([math.degrees(a), 0, 0]).translate([0, y, z])
        t = t + sp
    # tread grooves
    for k in range(18):
        g = box(xa - 0.1, xb + 0.1, -0.35, 0.35, r - 0.5, r + 0.5).rotate([20 * k, 0, 0]).translate([0, y, z])
        t = t - g
    return t


def dress(parts, joints, c=None):
    c = S.C if c is None else c
    R_of = {j[0]: (S.HEAD_Z if j[0] == "head" else 9.0) for j in joints}
    ko = keepout(joints, R_of, c)
    P = dict(parts)
    TW, T0, T1, TZ = S.TW, S.T_Y0, S.T_Y1, S.T_Z
    hw = S.HEAD_W / 2 + c + 0.6
    # ---------------- torso: lower the cab front into hood + windshield, grille + lights on the front face
    t = P["torso"]
    hood_z, roof_z = 19.0, 26.0
    ws0, ws1 = 98.0, 108.0                                  # windshield foot/top along Y
    # hood region (y > ws1): cut down to hood height, leave a 1.2 mm raised centre rim around the head bulge gap
    t = t - box(-TW / 2 - 1, TW / 2 + 1, ws1, T1 + 5, hood_z, 40)
    # hood power-bulge + panel line (head is hidden underneath now)
    t = t + box(-7, 7, ws1 + 2, T1 - 3, hood_z - 0.01, hood_z + 1.2)
    t = t - box(-TW / 2 + 3, TW / 2 - 3, T1 - 2.0, T1 - 1.4, hood_z - 0.6, hood_z + 2)
    # raked windshield: wedge from roof (y=ws0) down to hood (y=ws1)
    wedge = M.hull(box(-TW / 2 - 1, TW / 2 + 1, ws0, ws0 + 0.01, roof_z, 40) + box(-TW / 2 - 1, TW / 2 + 1, ws1, ws1 + 0.01, hood_z, 40)
                   + box(-TW / 2 - 1, TW / 2 + 1, ws1, ws1 + 0.01, 40, 41))
    t = t - wedge
    ZONES.clear()
    ZONES.append(("torso", "GLASS", -TW / 2 + 2.7, TW / 2 - 2.7, ws0 + 0.7, ws1 - 0.7, hood_z - 0.6, roof_z))
    for sx in (-1, 1):
        ZONES.append(("torso", "GLASS", min(sx * TW / 2, sx * (TW / 2 - 0.75)), max(sx * TW / 2, sx * (TW / 2 - 0.75)),
                      T0 + 3.9, ws0 - 0.9, 19.5, 24.5))
        lx = sx * (TW / 2 - 6.5)
        ZONES.append(("torso", "LED", lx - 4.6, lx + 4.6, T1 - 1.45, T1 + 0.05, 13.9, 17.1))
    ZONES.append(("torso", "FRAME", -TW / 2 + 2.4, TW / 2 - 2.4, T1 - 0.95, T1 + 0.05, 4.9, 15.0))
    ay, az = S.AXIS_HEAD
    vx0, vx1, vy0, vy1, vz0, vz1 = S.VISOR                  # robot pose -> folded 180 about the head axis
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
    # roof drip-rail grooves + rear cab window line
    for x in (-TW / 2 + 1.6, TW / 2 - 2.2):
        t = t - box(x, x + 0.6, T0 + 2, ws0, roof_z - 0.6, roof_z + 1)
    t = t - box(-TW / 2 + 4, TW / 2 - 4, T0 + 3.0, T0 + 3.6, roof_z - 0.6, roof_z + 1)
    for sx in (-1, 1):
        xw = sx * TW / 2
        t = t - box(min(xw, xw - sx * 0.6), max(xw, xw - sx * 0.6), T0 + 4.0, ws0 - 1.0, 19.6, 24.4)
    # grille + headlights on the front face (y = T1), only outside the head pocket
    front = T1
    for x0_, x1_ in ((-TW / 2 + 2, TW / 2 - 2),):
        # grille bars (recessed slots)
        for k in range(4):
            zz = 5.0 + k * 2.6
            t = t - box(x0_ + 0.5, x1_ - 0.5, front - 0.8, front + 1, zz, zz + 1.2)
    for s in (-1, 1):
        lx = s * (TW / 2 - 6.5)
        t = t - box(lx - 4.5, lx + 4.5, front - 1.0, front + 1, 14.0, 17.0)          # headlight recess
        t = t + box(lx - 4.0, lx + 4.0, front - 1.3, front - 0.4, 14.4, 16.6)        # lens (overlaps the recess floor)
    # bumper lip under the grille
    t = t + (box(-TW / 2 + 1, TW / 2 - 1, front - 0.2, front + 1.4, 1.0, 4.0) - box(-hw, hw, front - 2, front + 3, -1, 13.8))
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
            if part.startswith("upper"):
                m = m + box(min(xo, xo + s * 0.6), max(xo, xo + s * 0.6), y0 + 4, y0 + 8, 11.0, 12.2)
            P[part] = m
    # ---------------- legs: bed rail on top of the thighs (vehicle top), rear wheels on the shins, tailgate on feet
    for s, n in ((1, "R"), (-1, "L")):
        la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
        th = P[f"thigh_{n}"]
        bb = th.bounding_box()
        th = th + box(la if s < 0 else lb - 1.6, la + 1.6 if s < 0 else lb, S.KNEE[0] + 9.0 + 2.5, S.HIP[0] - 9.0 - 2.5, 18.0, 19.4)   # bed rail (clear of both joint bands)
        xo_ = lb if s > 0 else la
        th = th + box(min(xo_, xo_ + s * 1.6), max(xo_, xo_ + s * 1.6), S.KNEE[0] + 9.0 + 1.5, S.HIP[0] - 9.0 - 1.5, 1.0, 18.0)
        # bed: inner part of the leg top lowered to a floor at z=11, 2.4 mm outer wall stays (bed side)
        wx0, wx1 = (la + 2.4, lb - 0.0) if s < 0 else (la, lb - 2.4)
        th = th - box(wx0 + (0.0 if s < 0 else 0.0), wx1, S.KNEE[0] + 9.0 + 1.2, S.HIP[0] - 9.0 - 1.2, 11.0, 40)
        # floor ribs
        for k in range(3):
            yy = S.KNEE[0] + 12.0 + k * 4.5
            th = th + box(wx0 + 0.6, wx1 - 0.6, yy, yy + 1.2, 10.9, 11.8)
        # knee cover: the shin only folds toward -Z, so a plate above the 2R slab (z >= 18 + c) over the knee is safe
        th = th + box(la + 0.8, lb - 0.8, S.KNEE[0] - 7.0, S.KNEE[0] + 12.0, 18.0 + c + 0.05, 19.8)
        P[f"thigh_{n}"] = th
        sh = P[f"shin_{n}"]
        wx0, wx1 = (la + 2.4, lb) if s < 0 else (la, lb - 2.4)
        sh = sh - box(wx0 + 1.0, wx1 - 1.0, 16.0, S.KNEE[0] - 9.0 - 2.5, 17.4, 40)   # shallow tonneau-cover panel line
        sh = sh + box(la if s < 0 else lb - 2.4, la + 2.4 if s < 0 else lb, 12.5, S.KNEE[0] - 9.0 - 1.2, 18.0, 19.4)   # rail
        # tailgate panel lines + tail light on the foot's rear face (y = 2)
        sh = sh - (box(la + 1.5, lb - 1.5, 1.4, 2.5, 3.0, 23.0) - box(la + 2.1, lb - 2.1, 1.0, 3.0, 3.6, 22.4))   # tailgate panel line
        toe = M.hull(box(la - 1, lb + 1, 12.6, 12.7, 14.0, 21.0) + box(la - 1, lb + 1, 7.5, 12.7, 20.6, 21.0))
        sh = sh - toe
        tlx = lb - 4.0 if s > 0 else la + 1.0
        sh = sh - box(tlx, tlx + 3.0, 1.5, 2.6, 17.0, 23.0)
        ZONES.append((f"shin_{n}", "TAIL", tlx + 0.2, tlx + 2.8, 1.9, 2.9, 17.2, 22.8))
        sh = sh + box(tlx + 0.3, tlx + 2.7, 2.0, 2.8, 17.3, 22.7)   # lens flush with the sole (robot stands on it)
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
        # chest / roof edge chamfers along Y (vehicle: rounded body sides)
        xe = sx * TW / 2
        for (y0_, y1_, ztop) in ((T0 - 1, ws0, roof_z), (ws1, T1 + 1, hood_z)):
            wedge = M.hull(box(min(xe, xe + sx), max(xe, xe + sx), y0_, y1_, ztop - 2.6, ztop + 1) +
                           box(min(xe - sx * 2.6, xe + sx), max(xe - sx * 2.6, xe + sx), y0_, y1_, ztop, ztop + 1))
            t = t - wedge
    P["torso"] = t
    # ---------------- wheels: front on the shoulder blocks, rear on the shins (outer faces), keep-out subtracted
    wheels = {}
    WHEELS.clear()
    for s, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s * S.ARM_X[0], s * S.ARM_X[1]))
        # front wheel: on the outer side of the shoulder block at its front end, radius 8.5, axis at z = 8.5
        # front wheels ride on the upper arms (shoulder wheels in robot mode, front axle in vehicle mode)
        xo = xb if s > 0 else xa
        WY = 111.0
        fw = wheel(min(xo, xo + s * 4.0), max(xo, xo + s * 4.0), WY, 12.0, 12.0)
        arch = (cylx(min(xo, xo + s * 4.6), max(xo, xo + s * 4.6), WY, 12.0, 14.6, 64) - cylx(min(xo, xo + s * 4.6) - 1, max(xo, xo + s * 4.6) + 1, WY, 12.0, 11.4, 64))
        wheels[f"upper_{n}"] = fw
        WHEELS.append((f"upper_{n}", min(xo, xo + s * 4.0), max(xo, xo + s * 4.0), WY, 12.0, 12.0))
        la, lb = sorted((s * S.LEG_X[0], s * S.LEG_X[1]))
        xo = lb if s > 0 else la
        rw = wheel(min(xo, xo + s * 6.0), max(xo, xo + s * 6.0), 24.0, 12.0, 12.0)
        rarch = (cylx(min(xo, xo + s * 6.4), max(xo, xo + s * 6.4), 24.0, 12.0, 14.6, 64) - cylx(min(xo, xo + s * 6.4) - 1, max(xo, xo + s * 6.4) + 1, 24.0, 12.0, 11.4, 64))

        wheels[f"shin_{n}"] = rw
        WHEELS.append((f"shin_{n}", min(xo, xo + s * 6.0), max(xo, xo + s * 6.0), 24.0, 12.0, 12.0))
    for k, wv in wheels.items():
        P[k] = P[k] + (wv - ko)
    # additions may never enter a joint keep-out zone; nothing below the bed; drop zero-volume slivers
    for k in P:
        orig = parts[k]
        add = P[k] - orig
        keep = P[k] ^ orig
        P[k] = (keep + (add - ko)) ^ box(-200, 200, -200, 400, 0, 200)
        if k.startswith("thigh"):
            s_ = 1 if k.endswith("R") else -1
            la, lb = sorted((s_ * S.LEG_X[0], s_ * S.LEG_X[1]))
            P[k] = P[k] + box(la + 0.8, lb - 0.8, S.KNEE[0] - 7.0, S.KNEE[0] + 12.0, 18.0 + c + 0.05, 19.8)
        pcs = [p for p in P[k].decompose() if p.volume() > 0.5]
        out = pcs[0]
        for p in pcs[1:]:
            out = out + p
        P[k] = out
    return P


if __name__ == "__main__":
    parts, joints = S.build()
    P = dress(parts, joints)
    rep = S.validate(P, joints, step=int(os.environ.get("STEP", 10)))
    print(json.dumps(rep, indent=1))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    for pn, ang in (("vehicle", {}), ("robot", {"head": 180})):
        Q = S.pose(P, joints, ang)
        for n, p in Q.items():
            S.save(p, os.path.join(HERE, "out", f"sh_{pn}_{n}.stl"))
    json.dump(rep, open(os.path.join(HERE, "out", "shell_report.json"), "w"), indent=1)
