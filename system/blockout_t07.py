"""T-07 blockout: two-legged piloted desert mech ("roller-dash" heel wheels, cockpit chest, sensor turret head).
Jointless look-test only (no print joints). Same rigid parts posed two ways by forward kinematics, so the vehicle is
an honest re-arrangement of the robot. Render:  python3 system/blockout_t07.py --name t07a [--res 900 --spp 40]
"""
import argparse, math, os, sys
import numpy as np
from manifold3d import Manifold as M

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


# ------------------------------------------------------------------ primitives (mm, robot frame: Z up, front = -Y)
def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cbox(x0, x1, y0, y1, z0, z1, c=1.2):
    """Chamfered box: hull of three boxes, each inset on two axes."""
    c = min(c, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
    return M.batch_hull([box(x0 + c, x1 - c, y0 + c, y1 - c, z0, z1), box(x0, x1, y0 + c, y1 - c, z0 + c, z1 - c),
                         box(x0 + c, x1 - c, y0, y1, z0 + c, z1 - c)])


def hullp(*pts):
    return M.hull_points([list(map(float, p)) for p in pts])


def cyl_x(x0, x1, y, z, r, n=40):
    return M.cylinder(x1 - x0, r, r, n).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_y(y0, y1, x, z, r, n=40):
    return M.cylinder(y1 - y0, r, r, n).rotate([-90, 0, 0]).translate([x, y0, z])


def cyl_z(z0, z1, x, y, r, n=40):
    return M.cylinder(z1 - z0, r, r, n).translate([x, y, z0])


def capsule(a, b, r, n=16):
    return M.batch_hull([M.sphere(r, n).translate(list(a)), M.sphere(r, n).translate(list(b))])


def U(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = out + m
    return out


# ------------------------------------------------------------------ parts: dict name -> list of (manifold, material)
TW, TD = 46.0, 26.0          # torso width (x), depth (y)  = buggy width / tub height
T_Z0, T_Z1 = 84.0, 140.0     # torso z range (robot)       = buggy tub length
HIP_Z, KNEE_Z, ANK_Z = 80.0, 50.0, 16.0
LEG_X = 12.5
SH_Z, EL_Z = 128.0, 104.0
ARM_X = TW / 2 + 6.5
WR = 12.5                     # wheel radius
WW = 9.0


def wheel(xc, y, z, r=WR, w=WW, side=1):
    """Tyre with lugs + recessed rim, axis X, centred at xc."""
    tyre = cyl_x(xc - w / 2, xc + w / 2, y, z, r - 1.0, 48)
    lugs = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        cy, cz = y + math.cos(a) * (r - 1.2), z + math.sin(a) * (r - 1.2)
        lug = box(-w / 2, w / 2, -1.6, 1.6, -1.3, 1.3)
        if i % 2:
            lug = box(-w / 2, 0.8, -1.6, 1.6, -1.3, 1.3)
        lugs.append(lug.rotate([math.degrees(a), 0, 0]).translate([xc, cy, cz]))
    tyre = U(tyre, *lugs)
    face = xc + side * w / 2
    tyre = tyre - cyl_x(min(face, face - side * 2.2), max(face, face - side * 2.2), y, z, r - 4.0)
    rim = cyl_x(min(face - side * 2.2, face - side * 1.0), max(face - side * 2.2, face - side * 1.0), y, z, r - 4.0)
    spokes = []
    for i in range(5):
        a = 2 * math.pi * i / 5
        sp = box(-0.6, 0.6, -0.9, 0.9, 0, r - 4.6).rotate([math.degrees(a), 0, 0])
        spokes.append(sp.translate([face - side * 0.9, y, z]))
    rim = rim - U(*[s for s in spokes]) if False else rim
    hub = cyl_x(min(face - side * 1.2, face - side * 0.2), max(face - side * 1.2, face - side * 0.2), y, z, 2.6)
    cut = U(*[box(-0.5, 0.5, -1.6, 1.6, 4.0, r - 5.2).rotate([math.degrees(2 * math.pi * i / 6), 0, 0]) for i in range(6)])
    rim = rim - cut.translate([face - side * 1.6, y, z])
    return [(tyre, "RUBBER"), (rim, "RIM"), (hub, "FRAME")]


def torso():
    hx = TW / 2
    tub = M.batch_hull([cbox(-hx, hx, -TD / 2, TD / 2, 112, T_Z1, 2.0), cbox(-hx + 5, hx - 5, -TD / 2, TD / 2, T_Z0, 96, 2.0)])
    # cockpit opening on the chest (= buggy top): seat well
    well = cbox(-11, 11, -TD / 2 - 1, -1.0, 92, 121, 1.5)
    tub = tub - HEAD_POCKET
    tub = tub - well
    # side pods (radiator intakes) taper toward the pelvis
    for s in (-1, 1):
        pod = hullp((s * hx, -9, 92), (s * (hx + 3.5), -6, 96), (s * (hx + 3.5), 8, 96), (s * hx, 11, 92),
                    (s * hx, -9, 122), (s * (hx + 3.5), -6, 118), (s * (hx + 3.5), 8, 118), (s * hx, 11, 122))
        tub = tub + pod
        for k in range(4):
            tub = tub - box(min(s * (hx + 3.6), s * (hx + 2.4)), max(s * (hx + 3.6), s * (hx + 2.4)), -4, 6, 99 + 4.5 * k, 100.6 + 4.5 * k)
    # chest panel lines
    for s in (-1, 1):
        tub = tub - box(s * 13.5 - 0.4, s * 13.5 + 0.4, -TD / 2 - 0.1, -TD / 2 + 0.6, 90, 134)
    tub = tub - box(-hx, hx, -TD / 2 - 0.1, -TD / 2 + 0.6, 133.2, 134.0)
    seat = U(cbox(-8, 8, -6, -1.5, 95, 119, 1.5), cbox(-8, 8, -11, -1.5, 94, 99, 1.2), cbox(-5, 5, -7.5, -5.5, 114, 119, 0.8))
    canopy = hullp((-11.5, -TD / 2 + 1, 91.5), (11.5, -TD / 2 + 1, 91.5), (-11.5, -TD / 2 + 1, 121.5), (11.5, -TD / 2 + 1, 121.5),
                   (-8, -TD / 2 - 5.5, 96), (8, -TD / 2 - 5.5, 96), (-8, -TD / 2 - 5.5, 117), (8, -TD / 2 - 5.5, 117))
    # roll cage on the chest: two hoops + spine
    cage = []
    r = 1.6
    y0, yf = -TD / 2 + 0.6, -TD / 2 - 7.5
    for z in (93.0, 121.0):
        cage += [capsule((-12.5, y0, z), (-12.5, yf, z + (3 if z > 100 else -1)), r),
                 capsule((12.5, y0, z), (12.5, yf, z + (3 if z > 100 else -1)), r),
                 capsule((-12.5, yf, z + (3 if z > 100 else -1)), (12.5, yf, z + (3 if z > 100 else -1)), r)]
    cage += [capsule((-12.5, yf, 92), (-12.5, yf, 124), r), capsule((12.5, yf, 92), (12.5, yf, 124), r)]
    # nose (robot top) = bash bar + light pods
    nose = cbox(-hx + 3, hx - 3, -TD / 2 + 2, TD / 2 - 3, T_Z1 - 1, T_Z1 + 1.5, 1.0) - box(-12.6, 12.6, -10.8, 10.8, T_Z1 - 20, T_Z1 + 2)
    lights = []
    for s in (-1, 1):
        lights.append(cyl_z(T_Z1 + 1.5, T_Z1 + 5.5, s * 17.0, -7.0, 3.2))
    lens = [cyl_z(T_Z1 + 5.0, T_Z1 + 5.9, s * 17.0, -7.0, 2.4) for s in (-1, 1)]
    bash = [capsule((-19, -TD / 2 - 2.5, T_Z1 - 2), (19, -TD / 2 - 2.5, T_Z1 - 2), 1.5),
            capsule((-19, -TD / 2 - 2.5, T_Z1 - 2), (-21, -TD / 2 + 2, T_Z1 - 8), 1.5),
            capsule((19, -TD / 2 - 2.5, T_Z1 - 2), (21, -TD / 2 + 2, T_Z1 - 8), 1.5)]
    # back (= buggy underside): skid plate ribs
    skid = U(*[cbox(-hx + 4, hx - 4, TD / 2 - 0.5, TD / 2 + 1.8, z, z + 6, 0.8) for z in (90, 104, 118)])
    return [(tub, "PAINT"), (nose, "FRAME"), (U(*lights), "FRAME"), (U(*lens), "LIGHT"), (U(*bash), "FRAME"),
            (U(*cage), "STEEL"), (seat, "CLOTH"), (skid, "FRAME"), (canopy, "GLASS2")]


HEAD_PIV = (0.0, T_Z1)           # head flips 180 deg about X into a nose pocket (vehicle grille = head base plate)
HEAD_POCKET = cbox(-12.6, 12.6, -10.8, 10.8, T_Z1 - 19.5, T_Z1 + 0.01, 1.5)


def turret():
    """Sensor turret: faceless, one big lens + side sensor vanes + antenna. Base plate underside = car grille."""
    z0 = T_Z1
    base = cbox(-12, 12, -10.2, 10.2, z0, z0 + 3.0, 1.0)
    base = base - U(*[box(-9, 9, -8.6 + 2.6 * k, -7.4 + 2.6 * k, z0 - 0.01, z0 + 0.7) for k in range(7)])
    neck = cyl_z(z0 + 3, z0 + 6, 0, 0, 5.0, 24)
    dome = hullp(*[(math.cos(a) * 10.5, math.sin(a) * 9.0, z0 + 6) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)],
                 *[(math.cos(a) * 8.0, 1.0 + math.sin(a) * 7.0, z0 + 16.5) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
    dome = dome - box(-8, 8, -10, -5.5, z0 + 8.5, z0 + 13.0)        # sensor slot
    lens = cyl_y(-8.0, -5.0, 0, z0 + 10.7, 3.2) + cyl_y(-7.0, -5.0, -5.2, z0 + 10.7, 1.3) + cyl_y(-7.0, -5.0, 5.2, z0 + 10.7, 1.3)
    vanes = U(*[hullp((s * 10.0, -3, z0 + 9), (s * 12.5, -1, z0 + 14), (s * 12.5, 5, z0 + 14), (s * 10.0, 6, z0 + 9),
                      (s * 10.4, -3, z0 + 7), (s * 10.4, 6, z0 + 7)) for s in (-1, 1)])
    ant = capsule((6, 5, z0 + 15), (8, 7, z0 + 18.5), 0.8)
    return [(base, "FRAME"), (neck, "FRAME"), (dome, "TRIM"), (lens, "GLASS"), (vanes, "PAINT"), (ant, "STEEL")]


def pelvis():
    pel = cbox(-17, 17, -10, 12, HIP_Z - 3, T_Z0 + 1, 1.5)
    eng = U(*[cyl_y(10, 16, s * 6, HIP_Z + 1, 3.2) for s in (-1, 1)])       # exhausts out the back (= buggy tail)
    fins = U(*[box(-12, 12, 12, 13.2, HIP_Z - 1 + 1.6 * k, HIP_Z - 0.4 + 1.6 * k) for k in range(4)])
    return [(pel, "FRAME"), (eng, "STEEL"), (fins, "FRAME")]


def leg(s):
    x = s * LEG_X
    th = U(cbox(x - 7.5, x + 7.5, -8.5, 8.5, KNEE_Z + 2, HIP_Z + 1, 1.8),
           cyl_x(x - 7.5, x + 7.5, 0, HIP_Z, 6.0))
    th_arm = cbox(x + s * 5.5 - 1.5, x + s * 5.5 + 1.5, -8, 6, KNEE_Z + 8, HIP_Z - 4, 0.8)
    knee = cyl_x(x - 7, x + 7, 0, KNEE_Z, 6.5)
    shin = U(hullp((x - 7.5, -9, KNEE_Z - 2), (x + 7.5, -9, KNEE_Z - 2), (x - 7.5, 9, KNEE_Z - 2), (x + 7.5, 9, KNEE_Z - 2),
                   (x - 8.5, -10, ANK_Z + 6), (x + 8.5, -10, ANK_Z + 6), (x - 8.5, 11, ANK_Z + 4), (x + 8.5, 11, ANK_Z + 4)))
    shin = shin - box(x - 3, x + 3, -10.5, -9.2, ANK_Z + 10, KNEE_Z - 6)
    shin = shin - box(x - 9, x + 9, -11, 12, ANK_Z + 13.0, ANK_Z + 13.7) - box(x - 9, x + 9, -11, 12, KNEE_Z - 12.7, KNEE_Z - 12.0)
    th = th - box(x - 8, x + 8, -9, 9, HIP_Z - 12.4, HIP_Z - 11.8)
    bolts = U(*[cyl_x(min(x + d * 7.0, x + d * 7.9), max(x + d * 7.0, x + d * 7.9), 0, KNEE_Z, 2.2, 6) for d in (-1, 1)])
    knee_pad = hullp((x - 6, -9.5, KNEE_Z + 6), (x + 6, -9.5, KNEE_Z + 6), (x - 7, -12, KNEE_Z - 2), (x + 7, -12, KNEE_Z - 2),
                     (x - 6, -9.5, KNEE_Z - 10), (x + 6, -9.5, KNEE_Z - 10))
    piston = U(cyl_z(ANK_Z + 8, KNEE_Z - 6, x, 12.5, 1.8), cyl_z(KNEE_Z - 14, KNEE_Z - 2, x, 12.5, 1.1))
    foot = U(cbox(x - 8, x + 8, -16, 4, 0, 7, 1.2), hullp((x - 7, -16, 7), (x + 7, -16, 7), (x - 7, -6, ANK_Z + 4), (x + 7, -6, ANK_Z + 4),
                                                         (x - 7, 4, 7), (x + 7, 4, 7), (x - 7, 4, ANK_Z + 4), (x + 7, 4, ANK_Z + 4)))
    toe = cbox(x - 7, x + 7, -19, -14, 0, 4, 0.8)
    # roller-dash: heel wheel on the outer side of the ankle, axle along X
    whl = wheel(x + s * (8 + WW / 2 + 0.4), 9.0, WR, side=s)
    axle = cyl_x(min(x, x + s * 13), max(x, x + s * 13), 9.0, WR, 2.0)
    return {"thigh": [(th, "PAINT"), (th_arm, "FRAME")], "knee": [(knee, "FRAME"), (bolts, "STEEL")],
            "shin": [(shin, "PAINT"), (knee_pad, "TRIM"), (piston, "STEEL"), (foot, "FRAME"), (toe, "TRIM"), (axle, "STEEL")] + whl}


def arm(s):
    x = s * ARM_X
    sh = U(cbox(x - 6.5, x + 6.5, -8, 8, SH_Z - 6, SH_Z + 8, 1.8), cyl_x(min(x, x - s * 8), max(x, x - s * 8), 0, SH_Z, 4.5))
    pad = hullp((x - s * 4, -9.5, SH_Z + 9.5), (x + s * 9, -9.5, SH_Z + 7), (x - s * 4, 9.5, SH_Z + 9.5), (x + s * 9, 9.5, SH_Z + 7),
                (x + s * 10, -9.5, SH_Z - 3), (x + s * 10, 9.5, SH_Z - 3), (x + s * 7.5, -9.5, SH_Z - 7), (x + s * 7.5, 9.5, SH_Z - 7))
    upper = cbox(x - 4.5, x + 4.5, -5.5, 5.5, EL_Z + 2, SH_Z - 5, 1.2)
    elbow = cyl_x(x - 5, x + 5, 0, EL_Z, 5.0)
    fore = U(cbox(x - 5.5, x + 5.5, -6.5, 6.5, 78, EL_Z - 1, 1.5),
             hullp((x - 5.5, -6.5, 78), (x + 5.5, -6.5, 78), (x - 5.5, 6.5, 78), (x + 5.5, 6.5, 78),
                   (x - 4.5, -5, 72), (x + 4.5, -5, 72), (x - 4.5, 5, 72), (x + 4.5, 5, 72)))
    fore = fore - box(x - 4.0, x + 4.0, -5.0, 5.0, 71.9, 81.5)                       # claw stows in the forearm
    claw = U(cbox(x - 3.5, x + 3.5, -4.5, 4.5, 69, 73, 0.8),
             *[capsule((x + dx, dy, 70), (x + dx * 1.2, dy * 1.25, 63), 1.3) for dx, dy in ((-2.0, -2.6), (2.0, -2.6), (0, 3.0))])
    # front wheel on the outer side of the forearm (a wheel-gauntlet), axle along X
    whl = wheel(x + s * (5.5 + WW / 2 + 0.4), 0.0, 86.0, side=s)
    axle = cyl_x(min(x, x + s * 10), max(x, x + s * 10), 0.0, 86.0, 2.0)
    return {"shoulder": [(sh, "PAINT"), (pad, "TRIM")], "upper": [(upper, "FRAME"), (elbow, "FRAME")],
            "fore": [(fore, "PAINT"), (axle, "STEEL")] + whl, "hand": [(claw, "FRAME")]}


# ------------------------------------------------------------------ kinematics
def rot_x(deg, pivot):
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    py, pz = pivot
    R = np.array([[1, 0, 0, 0], [0, c, -s_, py - c * py + s_ * pz], [0, s_, c, pz - s_ * py - c * pz], [0, 0, 0, 1.0]])
    return R


def apply(T, items):
    A = T[:3, :].tolist()
    return [(m.transform(A), mat) for m, mat in items]


def assemble(pose):
    """pose: hip, knee, sh, el (deg, about X; positive = toes/hands swing toward -Y... see sign below) + body (4x4)."""
    parts = []
    body = pose.get("body", np.eye(4))
    parts += apply(body, torso() + pelvis())
    parts += apply(body @ rot_x(pose.get("head", 0), HEAD_PIV), turret())
    for s in (-1, 1):
        L = leg(s)
        Th = body @ rot_x(pose.get("hip", 0), (0, HIP_Z))
        Kn = Th @ rot_x(pose.get("knee", 0), (0, KNEE_Z))
        parts += apply(Th, L["thigh"]) + apply(Kn, L["knee"] + L["shin"])
        A = arm(s)
        Sh = body @ rot_x(pose.get("sh", 0) * (1 if s > 0 else 1) + pose.get("sh_" + ("R" if s > 0 else "L"), 0), (0, SH_Z))
        El = Sh @ rot_x(pose.get("el", 0) + pose.get("el_" + ("R" if s > 0 else "L"), 0), (0, EL_Z))
        Hd = El @ rot_x(pose.get("hand", 0), (0, 72.0))
        parts += apply(Sh, A["shoulder"] + A["upper"]) + apply(El, A["fore"]) + apply(Hd, A["hand"])
    return parts


# robot -> buggy: chest (-Y) faces up, robot top (+Z) points to the buggy front (-Y)
#   (x, y, z) -> (-x, -z, -y)   (proper rotation, det +1)
CAR = np.array([[-1, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
ROBOT_POSE = dict(sh_L=8, sh_R=-14, el_R=-22, el_L=-10, hip=0, knee=0)
CAR_POSE = dict(body=CAR, hip=165, knee=-165, sh=150, el=-135, head=180, hand=180)


def ground(parts):
    lo = min(m.bounding_box()[2] for m, _ in parts)
    return [(m.translate([0, 0, -lo]), mat) for m, mat in parts]


def report(parts, label):
    bb = np.array([m.bounding_box() for m, _ in parts])
    lo, hi = bb[:, :3].min(0), bb[:, 3:].max(0)
    print(label, "size", np.round(hi - lo, 1))
    for m, mat in parts:
        if mat == "RUBBER":
            b = m.bounding_box()
            print("  wheel  y %.1f  zmin %.2f  x %.1f" % ((b[1] + b[4]) / 2, b[2], (b[0] + b[3]) / 2))


# ------------------------------------------------------------------ render
def render(parts, out, mode, res, spp, yaw):
    import bpy
    from mathutils import Matrix
    import render_pro as RP
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}

    def mat(name, col, rough=0.4, metal=0.0, coat=0.0, emit=None, spec=0.5):
        m = bpy.data.materials.new(name)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
        if emit:
            b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 6.0
        mats[name] = m
    mat("PAINT", (0.62, 0.11, 0.015), 0.32, 0.0, 0.6)
    mat("FRAME", (0.055, 0.058, 0.064), 0.45, 0.55)
    mat("STEEL", (0.55, 0.56, 0.58), 0.25, 1.0)
    mat("RIM", (0.30, 0.31, 0.33), 0.3, 0.9)
    mat("RUBBER", (0.018, 0.018, 0.02), 0.78)
    mat("CLOTH", (0.03, 0.03, 0.035), 0.9)
    mat("TRIM", (0.72, 0.70, 0.64), 0.35, 0.0, 0.5)
    m2 = bpy.data.materials.new("GLASS2"); b2 = m2.node_tree.nodes["Principled BSDF"]
    b2.inputs["Base Color"].default_value = (0.05, 0.08, 0.09, 1); b2.inputs["Roughness"].default_value = 0.05
    b2.inputs["Transmission Weight"].default_value = 0.85; b2.inputs["IOR"].default_value = 1.45; mats["GLASS2"] = m2
    mat("GLASS", (0.02, 0.15, 0.2), 0.1, 0.0, 0.0, emit=(0.15, 0.85, 1.0))
    mat("LIGHT", (0.9, 0.85, 0.7), 0.1, 0.0, 0.0, emit=(1.0, 0.85, 0.55))
    objs = []
    rot = Matrix.Rotation(math.radians(yaw), 4, "Z")
    for i, (m, name) in enumerate(parts):
        mesh = m.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3] * RP.U
        t = np.asarray(mesh.tri_verts)
        me = bpy.data.meshes.new(f"p{i}"); me.from_pydata(v.tolist(), [], t.tolist()); me.validate()
        me.materials.append(mats[name])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(30))
        o = bpy.data.objects.new(f"p{i}", me); bpy.context.collection.objects.link(o); o.matrix_world = rot
        wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True
        objs.append(o)
    h, span, _ = RP.place(objs)
    if mode == "robot":
        RP.studio((0, 0, h * 0.5), (h * 0.55, -h * 2.7, h * 0.22), lens=85, res=(res, res), samples=spp)
    else:
        RP.studio((0, 0, h * 0.42), (span * 1.25, -span * 2.15, span * 0.85), lens=70, res=(res, int(res * 0.7)), samples=spp)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="t07a"); ap.add_argument("--res", type=int, default=600); ap.add_argument("--spp", type=int, default=16)
    ap.add_argument("--only", default="robot,vehicle,rear"); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    R = ground(assemble(ROBOT_POSE)); C = ground(assemble(CAR_POSE))
    report(R, "robot"); report(C, "car")
    if a.dry:
        sys.exit(0)
    out = os.path.join(HERE, "out", "pro", a.name); os.makedirs(out, exist_ok=True)
    for k in a.only.split(","):
        if k == "robot":
            render(R, os.path.join(out, f"{a.name}_robot.png"), "robot", a.res, a.spp, -18)
        if k == "vehicle":
            render(C, os.path.join(out, f"{a.name}_vehicle.png"), "car", a.res, a.spp, -35)
        if k == "rear":
            render(C, os.path.join(out, f"{a.name}_rear.png"), "car", a.res, a.spp, 145)
