"""ShiftBot skeleton (block-out) - pickup truck <-> robot. Print pose = vehicle mode = robot lying FACE UP on its back.
Frame: X = width (robot left/right), Y = robot height axis (head end = +Y = car front), Z = up from the bed (robot front).
Every joint is a knuckle hinge with its axis along X (parallel to the bed), so everything prints in place without
supports. Parts carry their geometry in the print pose; joints rotate the child subtree about the axis.

Joints (range in deg, positive = robot front side / +Z goes toward -Y):
  head   torso -> head        click 0..180   (folded into a pocket in the torso = vehicle; flipped up = robot)
  sh_L/R torso -> upper arm   click -90..90  (arms lie along the torso sides = car sides)
  el_L/R upper -> forearm     click 0..90
  hip_L/R torso -> thigh      click -60..90
  kn_L/R thigh -> shin(+foot) click 0..90
usage: python3 skeleton.py  -> out/skeleton_<pose>.stl + validation json
"""
import json, math, os, sys
import numpy as np
from manifold3d import Manifold as M
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

C = float(os.environ.get("CLEAR", 0.30))
R_K = 3.6          # knuckle radius
R_P = 1.8          # pin radius
SEG = 40
HERE = os.path.dirname(os.path.abspath(__file__))


def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rotx(m, y, z, deg):
    return m.translate([0, -y, -z]).rotate([deg, 0, 0]).translate([0, y, z])


def teardrop_x(r, x0, x1, y, z):
    from manifold3d import CrossSection as CS
    pts = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(-225), math.radians(45), 36)]
    pts.append((0.0, r * math.sqrt(2)))
    m = M.extrude(CS([pts]), x1 - x0).rotate([0, 90, 0]).rotate([90, 0, 0])   # (u,v,w)->(x=w,y=u,z=v)
    return m.translate([x0, y, z])


def knuckles(x0, x1, y, z, R, c=C, r=R_P, mid_frac=0.42, parent_dir=1, fold=(0, 90)):
    """Fork (parent) / tongue (child) joint on an X axis at (y,z) spanning x0..x1, link ends concentric with the axis.
    R = link half-depth (the bodies are exactly 2R deep at the joint). parent_dir = +1 if the parent body lies at
    larger Y than the axis. Returns (pa_add, pa_cut, ch_add, ch_cut)."""
    if parent_dir < 0:                       # fold sense flips when the child lies at +Y of the axis
        fold = (-fold[1], -fold[0])
    W = x1 - x0
    ga = c + 0.1
    Lm = W * mid_frac
    Lo = (W - Lm - 2 * ga) / 2
    cyl = lambda xa, L, rad: M.cylinder(L, rad, rad, SEG).rotate([0, 90, 0]).translate([xa, y, z])
    half = lambda xa, L, sgn: box(xa, xa + L, min(y, y + sgn * 40), max(y, y + sgn * 40), z - R, z + R)   # toward a side
    # parent: two outer prongs (half-box toward the parent + rounded end), middle range cleared to R+c
    lim = box(x0 - 1, x1 + 1, y - R - 1, y + R + 1, z - R, z + R)
    pa_add = cyl(x0, Lo, R) + cyl(x1 - Lo, Lo, R) + (half(x0, Lo, parent_dir) ^ lim) + (half(x1 - Lo, Lo, parent_dir) ^ lim)
    pa_cut = cyl(x0 + Lo - 0.01, Lm + 2 * ga + 0.02, R + c) + half(x0 + Lo - 0.01, Lm + 2 * ga + 0.02, -parent_dir) \
        + teardrop_x(r + c, x0 - 0.5, x1 + 0.5, y, z)
    # child: middle tongue (half-box toward the child + rounded end) + pin; outer ranges cleared to R+c
    ch_add = cyl(x0 + Lo + ga, Lm, R) + (half(x0 + Lo + ga, Lm, -parent_dir) ^ box(x0, x1, y - R - 1, y + R + 1, z - R, z + R)) \
        + cyl(x0 + 0.5, W - 1.0, r)
    ch_cut = cyl(x0 - 1, Lo + ga + 1, R + c) + cyl(x1 - Lo - ga, Lo + ga + 1, R + c) \
        + half(x0 - 1, Lo + ga + 1, parent_dir) + half(x1 - Lo - ga, Lo + ga + 1, parent_dir)
    # fold quadrants: where the child swings, clear the parent's middle range; where the parent's prongs swing
    # (relative), clear the child's outer ranges. Positive angles fold the child toward -Z.
    lo, hi = fold
    band = R + c + 0.6
    # parent's middle range is fully cleared in the band next to the axis (the child's tongue folds through it);
    # the child's outer ranges likewise (the parent's prongs fold through them, relatively).
    lo_, hi_ = fold
    zr0 = z - 80 if hi_ > 0 else z - R - c - 0.3       # child only folds toward -Z for positive angles
    zr1 = z + 80 if lo_ < 0 else z + R + c + 0.3
    pa_cut = pa_cut + box(x0 + Lo - 0.01, x0 + Lo + Lm + 2 * ga + 0.01, min(y, y + parent_dir * band), max(y, y + parent_dir * band), zr0, zr1)
    for xa, xb in ((x0 - 1, x0 + Lo + ga), (x1 - Lo - ga, x1 + 1)):
        ch_cut = ch_cut + box(xa, xb, min(y, y - parent_dir * band), max(y, y - parent_dir * band), zr0, zr1)
    # bodies thicker than the 2R joint slab: clear what lies outside the slab next to the axis, in the fold directions
    for sgn, active in ((-1, hi > 45), (1, lo < -45)):
        if not active:
            continue
        zp = (z - 80, z - R) if sgn < 0 else (z + R, z + 80)
        zq = (z + R, z + 80) if sgn < 0 else (z - 80, z - R)
        pa_cut = pa_cut + box(x0 - 0.5, x1 + 0.5, min(y, y + parent_dir * band), max(y, y + parent_dir * band), *zp)
        ch_cut = ch_cut + box(x0 - 0.5, x1 + 0.5, min(y, y - parent_dir * band), max(y, y - parent_dir * band), *zq)
    ch_cut = ch_cut - cyl(x0 - 2, W + 4, r)
    return pa_add, pa_cut, ch_add, ch_cut


# ---------------------------------------------------------------- layout (mm)
TW = 46.0                 # torso width
T_Y0, T_Y1 = 78.0, 132.0  # torso along robot height
T_Z = 26.0                # torso depth (vehicle body height)
HEAD_W = 20.0             # pass 7: was 16 (critic: head too small)
HEAD_Z = 7.2              # head half-depth (was 6.2)
AXIS_HEAD = (T_Y1 - 4.0, 7.6)      # head folds into a back-half pocket; it swings out through the robot's back
LEG_X = (3.5, 22.8)       # each leg spans |x| in this range
HIP = (T_Y0, 9.0)
KNEE = (44.0, 9.0)
ARM_X = (TW / 2 + 2.4, TW / 2 + 11.4)
SH = (T_Y1 - 10.0, 9.0)
ELB = (T_Y1 - 34.0, 9.0)


BASE = dict(TW=TW, T_Y0=T_Y0, T_Y1=T_Y1, T_Z=T_Z, HEAD_W=HEAD_W, LEG_X=LEG_X, KNEE_Y=KNEE[0], ARM_IN=2.4, ARM_W=9.0,
            SH_DROP=10.0, ELB_DROP=34.0)


def configure(**kw):
    """Set the family proportions (mm, before scaling). Unknown keys raise. Derived axes are recomputed.
    configure() with no arguments restores T-01."""
    g = globals()
    spec = dict(BASE)
    for k, v in kw.items():
        if k not in spec:
            raise KeyError(f"unknown proportion {k}; allowed: {sorted(spec)}")
        spec[k] = v
    for k in ("TW", "T_Y0", "T_Y1", "T_Z", "HEAD_W", "LEG_X"):
        g[k] = spec[k]
    g["AXIS_HEAD"] = (spec["T_Y1"] - 4.0, 7.6)
    g["HIP"] = (spec["T_Y0"], 9.0)
    g["KNEE"] = (spec["KNEE_Y"], 9.0)
    g["ARM_X"] = (spec["TW"] / 2 + spec["ARM_IN"], spec["TW"] / 2 + spec["ARM_IN"] + spec["ARM_W"])
    g["SH"] = (spec["T_Y1"] - spec["SH_DROP"], 9.0)
    g["ELB"] = (spec["T_Y1"] - spec["ELB_DROP"], 9.0)
    return spec


def build(c=C):
    """Bodies are 18 mm deep (2*9) at every limb joint; joint axes at z = 9."""
    parts = {}
    joints = []      # (name, parent, child, y, z, x0, x1, range, R, parent_dir)
    D = 18.0
    torso = box(-TW / 2, TW / 2, T_Y0, T_Y1, 0, T_Z)
    ay, az = AXIS_HEAD
    kx, ky, kz = HEAD_W / 16.0, 1.2, HEAD_Z / 6.2          # head scale vs the pass-5 helmet
    torso = torso - box(-HEAD_W / 2 - c - 0.6, HEAD_W / 2 + c + 0.6, T_Y1 - 38, T_Y1 + 1, -1, az + HEAD_Z + 2 * c + 0.4)   # back-half pocket, longer than the head-corner sweep radius
    # head is built in ROBOT pose (standing up beyond the axis), jointed, then folded 180 deg into the pocket
    neck = box(-5.0 * kx, 5.0 * kx, ay, ay + 7.0, az - 5.0, az + 5.0)
    hy0 = ay + 6.0
    E = lambda sx_, sy_, sz_, y, x=0.0, z=0.0, seg=32: M.sphere(1.0, seg).scale([sx_ * kx, sy_ * ky, sz_ * kz]).translate([x * kx, hy0 + y * ky, az + z * kz])
    helmet = M.batch_hull([E(7.8, 3.0, 6.0, 3.0), E(7.4, 5.0, 6.0, 9.0), E(5.6, 3.0, 5.2, 14.0, z=-0.4)])
    # visor slot (robot front = +Z), centre crest, cheek guards
    global VISOR
    VISOR = (-5.8 * kx, 5.8 * kx, hy0 + 7.6 * ky, hy0 + 9.0 * ky, az + 3.6 * kz, az + 7.0 * kz)
    helmet = helmet - box(*VISOR)
    helmet = helmet + M.batch_hull([E(0.9, 2.0, 1.0, 15.5, z=1.5, seg=16), E(0.9, 1.0, 1.0, 10.0, z=5.6, seg=16)])
    for sx in (1, -1):
        helmet = helmet + M.batch_hull([E(1.0, 2.0, 2.0, 4.0, x=sx * 6.8, z=2.4, seg=16), E(0.8, 1.0, 1.4, 1.0, x=sx * 5.6, z=4.6, seg=16)])
    head = (neck + helmet) ^ box(-HEAD_W / 2, HEAD_W / 2, ay - 10, ay + 40, az - HEAD_Z, az + HEAD_Z)
    parts["torso"], parts["head"] = torso, head
    hw = HEAD_W / 2 + c + 0.6
    joints.append(("head", "torso", "head", AXIS_HEAD[0], AXIS_HEAD[1], -21.0, 21.0, (-180, 0), HEAD_Z, -1))
    for s_, n in ((1, "R"), (-1, "L")):
        xa, xb = sorted((s_ * ARM_X[0], s_ * ARM_X[1]))
        parts[f"upper_{n}"] = box(xa, xb, ELB[0], SH[0], 0, D)
        fist = box(xa + 0.6, xb - 0.6, T_Y0 - 19.0, T_Y0 - 10.0 + 0.5, 3.0, 14.0)
        for k in range(3):                                     # knuckle grooves
            fist = fist - box(xa, xb, T_Y0 - 18.0 + k * 2.8, T_Y0 - 17.5 + k * 2.8, 13.4, 15)
        parts[f"fore_{n}"] = box(xa, xb, T_Y0 - 10, ELB[0], 0, D) + fist
        # shoulder: torso tab reaches out to the arm's x range
        bx0, bx1 = (TW / 2 - 1, xb) if s_ > 0 else (xa, -TW / 2 + 1)
        parts["torso"] = parts["torso"] + box(bx0, bx1, SH[0], T_Y1, 0, D)   # shoulder block (front fender / wheel housing)
        joints.append((f"sh_{n}", "torso", f"upper_{n}", SH[0], SH[1], xa, xb, (-90, 90), 9.0, 1))
        joints.append((f"el_{n}", f"upper_{n}", f"fore_{n}", ELB[0], ELB[1], xa, xb, (-90, 0), 9.0, 1))
        la, lb = sorted((s_ * LEG_X[0], s_ * LEG_X[1]))
        parts[f"thigh_{n}"] = box(la, lb, KNEE[0], HIP[0], 0, D)
        shin = box(la, lb, 12.0, KNEE[0], 0, D)
        foot = box(la, lb, 2.0, 12.5, 0, 20.5)          # tailgate height = bed wall height
        parts[f"shin_{n}"] = shin + foot
        joints.append((f"hip_{n}", "torso", f"thigh_{n}", HIP[0], HIP[1], la, lb, (-40, 30), 9.0, 1))
        joints.append((f"kn_{n}", f"thigh_{n}", f"shin_{n}", KNEE[0], KNEE[1], la, lb, (0, 90), 9.0, 1))
    for name, pa, ch, y, z, x0, x1, rng, R, pdir in joints:
        a_add, a_cut, c_add, c_cut = knuckles(x0, x1, y, z, R, c, parent_dir=pdir, fold=rng, mid_frac=(HEAD_W / 42.0 if name == "head" else 0.42))
        parts[pa] = (parts[pa] + a_add) - a_cut
        parts[ch] = (parts[ch] + c_add) - c_cut
    # fold the head into its pocket (print pose); in print-pose terms the head joint runs 0..180
    parts["head"] = rotx(parts["head"], AXIS_HEAD[0], AXIS_HEAD[1], -180)
    joints = [j[:8] if j[0] != "head" else j[:7] + ((0, 180),) for j in joints]
    return parts, joints


TREE = None


def subtree(joints, root):
    kids = [j for j in joints if j[1] == root]
    out = []
    for j in kids:
        out.append(j[2]); out += subtree(joints, j[2])
    return out


def pose(parts, joints, angles):
    """angles: {joint: deg}. Rotate each child subtree about its joint axis (applied root-first)."""
    P = dict(parts)
    axes = {j[0]: (j[3], j[4]) for j in joints}
    order = ["head", "sh_L", "sh_R", "el_L", "el_R", "hip_L", "hip_R", "kn_L", "kn_R"]
    jd = {j[0]: j for j in joints}
    cur_axes = dict(axes)
    for jn in order:
        a = angles.get(jn, 0)
        if not a:
            continue
        j = jd[jn]; y, z = cur_axes[jn]
        sub = [j[2]] + subtree(joints, j[2])
        for p in sub:
            P[p] = rotx(P[p], y, z, a)
        for k in jd:                                   # move descendant joint axes too
            if jd[k][2] in sub and k != jn:
                yy, zz = cur_axes[k]
                v = np.array([0, yy - y, zz - z]); th = math.radians(a)
                cur_axes[k] = (y + v[1] * math.cos(th) - v[2] * math.sin(th), z + v[1] * math.sin(th) + v[2] * math.cos(th))
    return P


def validate(parts, joints, step=10):
    """Sweep each joint through its range (others at 0) and test every part pair that is not parent/child of that
    joint for overlap; parent/child pairs too (their knuckles carry clearance). Report worst overlap + min gap."""
    rep = {}
    names = list(parts)
    for jn, pa, ch, y, z, x0, x1, (lo, hi) in joints:
        worst = 0.0; where = None
        for a in range(lo, hi + 1, step):
            P = pose(parts, joints, {jn: a})
            for i in range(len(names)):
                for k in range(i + 1, len(names)):
                    v = (P[names[i]] ^ P[names[k]]).volume()
                    if v > worst:
                        worst, where = v, (a, names[i], names[k])
        rep[jn] = {"range": [lo, hi], "max_overlap_mm3": round(worst, 3), "at": where}
    P0 = pose(parts, joints, {})
    gaps = {}
    for jn, pa, ch, *_ in joints:
        gaps[jn] = round(P0[pa].min_gap(P0[ch], 2.0), 3)
    rep["printed_pose_gaps"] = gaps
    rep["bodies"] = {n: len(p.decompose()) for n, p in parts.items()}
    return rep


def save(m, path):
    import trimesh
    mm = m.to_mesh()
    trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(path)


if __name__ == "__main__":
    parts, joints = build()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    for pn, ang in (("vehicle", {}), ("robot", {"head": 180})):
        P = pose(parts, joints, ang)
        for n, p in P.items():
            save(p, os.path.join(HERE, "out", f"sk_{pn}_{n}.stl"))
    rep = validate(parts, joints, step=int(os.environ.get("STEP", 15)))
    json.dump(rep, open(os.path.join(HERE, "out", "skeleton_report.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))
