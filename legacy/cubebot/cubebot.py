"""ShiftBot C1 - print-in-place cube <-> 4-legged walker robot.
Body prints on the bed, 4 legs (thigh + foot) lie flat around it.
Thigh up + foot over top = cube.  Thigh down + foot out = walker.
"""
import sys, numpy as np, manifold3d as m3

C = float(sys.argv[1]) if len(sys.argv) > 1 else 0.30   # clearance
SEG = 64
R, PIN_R, T = 3.0, 1.5, 2.4
S, H = 34.0, 24.0          # body side, height
WL = 16.0                  # leg width
LT = float(sys.argv[2]) if len(sys.argv) > 2 else 26.0  # body axis -> knee axis
LF = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0  # knee axis -> toe

M = m3.Manifold


def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_x(r, x0, x1, y, z):
    return M.cylinder(x1 - x0, r, r, SEG).rotate([0, 90, 0]).translate([x0, y, z])


def leg_local():
    """Leg in local frame: body edge axis along X at y=0,z=R; leg extends +Y.
    Returns (body_add, body_cut, thigh, foot)."""
    w = WL / 2
    seg = (WL - 2 * C) / 3
    xa = [-w, -w + seg + C, -w + 2 * (seg + C)]           # segment starts
    # ---- body hinge: outer segs belong to body, middle to thigh
    body_add = M()
    for i in (0, 2):
        body_add += cyl_x(R, xa[i], xa[i] + seg, 0, R)
    body_add += cyl_x(PIN_R, -w, w, 0, R)                   # pin
    body_cut = cyl_x(R + C, xa[1] - C, xa[1] + seg + C, 0, R)
    # ---- thigh
    th = cyl_x(R, xa[1], xa[1] + seg, 0, R)
    th += box(xa[1], xa[1] + seg, 0, R + C + 1, 0, T)       # connector
    th += box(-w, w, R + C, LT - R - C, 0, T)               # plate
    th -= cyl_x(PIN_R + C, -w - 1, w + 1, 0, R)
    # knee: outer segs thigh, middle foot
    for i in (0, 2):
        th += cyl_x(R, xa[i], xa[i] + seg, LT, R)
        th += box(xa[i], xa[i] + seg, LT - R - C - 0.5, LT, 0, T)
    th += cyl_x(PIN_R, -w, w, LT, R)
    # ---- foot
    ft = cyl_x(R, xa[1], xa[1] + seg, LT, R)
    ft += box(xa[1], xa[1] + seg, LT, LT + R + C + 1, 0, T)
    ft += box(-w, w, LT + R + C, LT + LF, 0, T)
    ft -= cyl_x(PIN_R + C, -w - 1, w + 1, LT, R)
    # toe grip ridge
    ft += box(-w, w, LT + LF - 1.6, LT + LF, T, T + 1.0)
    return body_add, body_cut, th, ft


def bridge_local():
    w = WL / 2
    seg = (WL - 2 * C) / 3
    return (box(-w, -w + seg, -(R + C), 0, 0, 2 * R)
            + box(w - seg, w, -(R + C), 0, 0, 2 * R))


def body():
    h = S / 2
    b = box(-h, h, -h, h, 0, H)
    # chamfer-like bevel on top edges via cutting rotated boxes
    for k in range(4):
        cutter = M.cube([S + 10, 4, 4], True).rotate([45, 0, 0]).translate([0, h, H]).rotate([0, 0, 90 * k])
        b -= cutter
    # visor (front, -Y face) and vents on top
    b -= box(-10, 10, -h - 1, -h + 0.8, H - 9, H - 5)
    for i in range(-2, 3):
        b -= box(i * 4.5 - 1, i * 4.5 + 1, -8, 8, H - 0.8, H + 1)
    return b


def place(m, k):
    """move local leg frame to body side k (0:+Y,1:-X,2:-Y,3:+X)."""
    return m.translate([0, S / 2 + R + C, 0]).rotate([0, 0, 90 * k])


def build():
    b = body()
    thighs, feet = [], []
    for k in range(4):
        ba, bc, th, ft = leg_local()
        b = b - place(bc, k) + place(ba, k)
        # bridge body to its knuckles
        h = S / 2
        bridge = bridge_local()
        b += place(bridge - bc, k)
        thighs.append(place(th, k)); feet.append(place(ft, k))
    return b, thighs, feet


if __name__ == "__main__":
    b, th, ft = build()
    print("body", b.volume(), [t.volume() for t in th][:1], [f.volume() for f in ft][:1])
