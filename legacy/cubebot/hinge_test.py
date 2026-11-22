"""ShiftBots hinge clearance test card (print-in-place).
Five hinges, clearance 0.20-0.40 mm. Axis along X, prints flat, no supports.
"""
import cadquery as cq

R = 3.5          # knuckle outer radius
PIN_R = 1.75     # pin radius
T = 2.4          # leaf thickness
L = 30.0         # hinge length
W = 14.0         # flap width (Y)
GAPS = [0.20, 0.25, 0.30, 0.35, 0.40]
PITCH = 34.0     # spacing between hinges along X
BASE_W = 12.0    # shared base strip width


def cyl_x(r, x0, length, z=R):
    return (cq.Workplane("YZ").workplane(offset=x0)
            .center(0, z).circle(r).extrude(length))


def hinge(c, x_off):
    seg = (L - 4 * c) / 5
    xs = [x_off + i * (seg + c) for i in range(5)]
    fixed = None
    moving = None
    for i, x0 in enumerate(xs):
        k = cyl_x(R, x0, seg)
        if i % 2 == 0:
            # fixed knuckle + leaf toward -Y
            leaf = cq.Workplane("XY").box(seg, R + BASE_W, T, centered=False) \
                .translate((x0, -(R + BASE_W), 0))
            part = k.union(leaf)
            fixed = part if fixed is None else fixed.union(part)
        else:
            leaf = cq.Workplane("XY").box(seg, R + W, T, centered=False) \
                .translate((x0, 0, 0))
            part = k.union(leaf).cut(cyl_x(PIN_R + c, x0 - 1, seg + 2))
            moving = part if moving is None else moving.union(part)
    # fixed leaf under moving knuckles must clear them: cut a clearance shell
    for i, x0 in enumerate(xs):
        if i % 2 == 1:
            fixed = fixed.cut(cyl_x(R + c, x0 - c / 2 + 0.0001, seg + c - 0.0002))
    fixed = fixed.union(cyl_x(PIN_R, x_off, L))
    # moving flap: solid plate across full length beyond the knuckles
    flap = cq.Workplane("XY").box(L, W - c, T, centered=False) \
        .translate((x_off, R + c, 0))
    moving = moving.union(flap)
    # label engraved on flap
    label = (cq.Workplane("XY").workplane(offset=T - 0.6)
             .center(x_off + L / 2, R + c + W / 2)
             .text(f"{c:.2f}", 5.5, 0.6, kind="bold"))
    moving = moving.cut(label)
    return fixed, moving


fixed_all, moving_all = None, None
for n, c in enumerate(GAPS):
    f, m = hinge(c, n * PITCH)
    fixed_all = f if fixed_all is None else fixed_all.union(f)
    moving_all = m if moving_all is None else moving_all.union(m)

# shared base strip joins fixed leaves
total = (len(GAPS) - 1) * PITCH + L
base = cq.Workplane("XY").box(total, BASE_W - 1.0, T, centered=False) \
    .translate((0, -(R + BASE_W), 0))
fixed_all = fixed_all.union(base)
title = (cq.Workplane("XY").workplane(offset=T - 0.6)
         .center(total / 2, -(R + BASE_W / 2))
         .text("SHIFTBOTS HINGE TEST  mm", 5, 0.6, kind="bold"))
fixed_all = fixed_all.cut(title)

import os
os.makedirs("out", exist_ok=True)
comp = cq.Compound.makeCompound([fixed_all.val(), moving_all.val()])
cq.exporters.export(cq.Workplane().add(comp), "out/ShiftBots_Hinge_Test.stl", tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(cq.Workplane().add(comp), "out/ShiftBots_Hinge_Test.step")
cq.exporters.export(fixed_all, "out/_fixed.stl", tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(moving_all, "out/_moving.stl", tolerance=0.01, angularTolerance=0.1)
print("done", total)
