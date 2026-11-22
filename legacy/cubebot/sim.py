import sys, itertools, numpy as np
import cubebot as cb

def rot_about(m, ang, y, z):
    return m.translate([0, -y, -z]).rotate([ang, 0, 0]).translate([0, y, z])

def assemble(a, b, legs=range(4)):
    body = None
    parts = []
    bd = cb.body()
    for k in range(4):
        ba, bc, th, ft = cb.leg_local()
        bd = bd - cb.place(bc, k) + cb.place(ba, k)
        bridge = cb.bridge_local()
        bd += cb.place(bridge - bc, k)
        if k in legs:
            ftp = rot_about(rot_about(ft, b, cb.LT, cb.R), a, 0, cb.R)
            thp = rot_about(th, a, 0, cb.R)
            parts.append((cb.place(thp, k), cb.place(ftp, k)))
    return bd, parts

def check(a, b):
    bd, parts = assemble(a, b)
    out = []
    names = []
    solids = [("body", bd)]
    for k, (t, f) in enumerate(parts):
        solids += [(f"thigh{k}", t), (f"foot{k}", f)]
    for (n1, s1), (n2, s2) in itertools.combinations(solids, 2):
        v = (s1 ^ s2).volume()
        if v > 1e-3:
            out.append((n1, n2, round(v, 2)))
    return out

if __name__ == "__main__":
    # sweep cube transform path then robot path
    for a in range(0, 91, 15):
        r = check(a, 0); print("cube thigh", a, r[:3])
    for b in range(0, 91, 15):
        r = check(90, b); print("cube foot", b, r[:3])
    for a in range(0, -91, -15):
        r = check(a, 0); print("robot thigh", a, r[:3])
    for b in range(0, 91, 30):
        r = check(-90, b); print("robot foot", b, r[:3])
