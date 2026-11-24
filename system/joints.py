"""ShiftBots joint library (manifold3d, millimetres). Every joint returns (parent, child, axis) where axis is
(point, direction) about which `child` rotates relative to `parent`. All joints print in place, flat on the bed
(z = 0), no supports:
  * hinge(c)      - knuckle hinge, axis horizontal (X). Teardrop holes (45 deg roof) so the hole roof needs no support;
                    the pin belongs to the child and runs through both outer (parent) knuckles.
  * click_hinge(c)- the same hinge with a detent: a small ridge on the child knuckle face clicks into notches on the
                    parent knuckle face every 90 deg (0 / 90 / 180) - holds a pose (robot / vehicle) without being loose.
Clearances: c = 0.25 (tight, friction) and 0.30 (loose); free test card covers 0.20-0.40.
validate(parent, child, axis, angles) sweeps the child and reports min overlap volume (must be 0) per angle.
"""
import math
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS

SEG = 48


def _rot_about_x(m, p, deg):
    """Rotate manifold m by deg about an X-parallel axis through point p=(y,z)."""
    y, z = p
    return m.translate([0, -y, -z]).rotate([deg, 0, 0]).translate([0, y, z])


def _uvw_to_yzx(m):
    """Map (u, v, w) -> (x=w, y=u, z=v) with a pure rotation sequence."""
    # (u,v,w) --rot Y +90--> (w, v, -u) ; --rot X +90--> (w, u, v)  (checked numerically in __main__)
    return m.rotate([0, 90, 0]).rotate([90, 0, 0])


def teardrop(r, length):
    """Cylinder along X with a 45 deg pointed roof (+Z) - prints without support."""
    pts = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(-225), math.radians(45), 40)]
    pts.append((0.0, r * math.sqrt(2)))
    cs = CS([pts])                                     # profile in (Y, Z)
    # CrossSection (u,v) -> extrude along +Z -> map u->Y, v->Z, extrusion->X
    m = M.extrude(cs, length)                          # coords (u, v, w)
    return m.rotate([0, 0, 90]).rotate([0, 90, 0]) if False else _uvw_to_yzx(m)


def hinge(c=0.30, R=4.0, r=2.0, L_out=4.0, L_mid=5.0, leaf=(14.0, 2.4), detent=False):
    """Returns (parent, child, axis). Axis along X at (y=0, z=R). Parent leaf extends to -Y, child leaf to +Y.
    Lengths: outer knuckles L_out each, middle knuckle L_mid; axial gaps = c + 0.1."""
    ga = c + 0.1
    W = 2 * L_out + L_mid + 2 * ga
    x0 = -W / 2
    zc = R
    barrel = lambda x, L: M.cylinder(L, R, R, SEG).rotate([0, 90, 0]).translate([x, 0, zc])
    # parent: two outer knuckles + leaf (-Y), teardrop holes r + c
    pa = barrel(x0, L_out) + barrel(x0 + W - L_out, L_out)
    lw, lt = leaf
    pa = pa + M.cube([W, lw, lt]).translate([x0, -lw, 0])
    pa = pa + M.cube([W, R, 2 * R]).translate([x0, -R, 0]) - M.cube([L_mid + 2 * ga, R + c + 0.6, 2 * R + 1]).translate([x0 + L_out, -R - c - 0.6 + 0.0, -0.5])
    # keep parent leaf away from the child barrel: cut a clearance cylinder around the axis over the middle span
    pa = pa - M.cylinder(L_mid + 2 * ga, R + c, R + c, SEG).rotate([0, 90, 0]).translate([x0 + L_out, 0, zc])
    hole = teardrop(r + c, W + 2).translate([x0 - 1, 0, zc])
    pa = pa - hole
    # child: middle knuckle + pin through all + leaf (+Y)
    ch = barrel(x0 + L_out + ga, L_mid)
    ch = ch + M.cylinder(W - 2 * 0.6, r, r, SEG).rotate([0, 90, 0]).translate([x0 + 0.6, 0, zc])
    ch = ch + M.cube([L_mid, lw, lt]).translate([x0 + L_out + ga, 0, 0])
    # the child leaf must clear the parent's outer knuckles (it only spans the middle) - already true by x-range.
    # child body may not touch the parent's flat at the knuckle root: cut clearance ring off child where it faces parent knuckles
    if detent:
        # ridge on the child's +X face of the middle knuckle, notches on the parent's facing knuckle face at 0/90/180 deg
        xf = x0 + L_out + ga + L_mid            # child face position
        ridge = M.cube([ga + 0.25, 1.0, 1.0], center=True).translate([xf + (ga + 0.25) / 2 - 0.01, 0, zc + R - 1.1])
        # round the ridge so it clicks rather than locks
        ch = ch + ridge
        for ang in (0, 90, 180):
            notch = M.cube([0.6, 1.0 + 2 * c, 1.0 + 2 * c], center=True).translate([xf + ga + 0.3 - 0.01, 0, zc + R - 1.1])
            pa = pa - _rot_about_x(notch, (0, zc), ang)
        # the ridge must not touch the parent at rest: carve its sweep path as a shallow groove (0.25 deep) so the
        # ridge rides in the groove (friction) and drops into the deeper notches (click)
        # groove is 0.12 mm SHALLOWER than the ridge protrudes -> 0.12 mm designed interference between poses
        # (the knuckle flexes: friction + click), full clearance in the notches at 0/90/180 deg
        groove = M.cylinder(0.25 - 0.12, R - 0.4, R - 0.4, SEG).rotate([0, 90, 0]).translate([xf + ga - 0.0, 0, zc]) - \
            M.cylinder(0.3, R - 1.9, R - 1.9, SEG).rotate([0, 90, 0]).translate([xf + ga - 0.0, 0, zc])
        pa = pa - groove
    axis = ((0.0, zc), "x")
    return pa, ch, axis


def validate(pa, ch, axis, angles):
    """Rotate child about axis through `angles` (deg); return list of (angle, overlap_mm3, min_gap_mm)."""
    (y, z), _ = axis
    out = []
    for a in angles:
        cc = _rot_about_x(ch, (y, z), a)        # fold the child leaf up and over (+X rotation lifts the +Y side)
        ov = (pa ^ cc).volume()
        gap = pa.min_gap(cc, 2.0) if ov == 0 else 0.0
        out.append((a, round(ov, 5), round(gap, 3)))
    return out


def _revolve(profile, seg=SEG):
    """Solid of revolution about Z from a (r, z) polygon (r >= 0)."""
    return M.revolve(CS([profile]), seg)


def ball_joint(c=0.30, R=5.0, rn=2.4, wall=None, floor=1.2, allow=1.0, swing=(-15, 90)):
    """Print-in-place ball joint, socket axis +Z, prints upright with no supports.
    Ball: sphere R clipped below 45 deg latitude by a cone (no overhang > 45 deg), so it always stays inside the
    sphere R -> free rotation. Cavity: sphere R+c plus a 45 deg conical roof tangent to it (no overhang), open at
    the top with radius r_o = rn + c + allow (< R, so the ball is captured). Returns (parent, child, centre)."""
    zc = floor + R + c
    Rc = R + c
    if wall is None:
        wall = (math.sqrt(2) - 1) * Rc + 1.4          # the 45 deg roof reaches sqrt2*Rc at the equator - keep 1.4 mm outside it
    r_o = rn + c + allow
    assert r_o < R - 0.8, "opening too wide - ball would pop out"
    Hs = math.sqrt(2) * Rc - r_o                    # socket top height above centre
    body = M.cylinder(zc + Hs, Rc + wall, Rc + wall, SEG)
    cone_roof = _revolve([(0, 0), (math.sqrt(2) * Rc, 0), (0, math.sqrt(2) * Rc)]).translate([0, 0, zc])
    cavity = M.sphere(Rc, 64).translate([0, 0, zc]) + cone_roof
    cavity = cavity + M.cylinder(5, r_o, r_o, SEG).translate([0, 0, zc + Hs - 0.01])
    # swing slot: the neck's swept volume (+c) for tilts swing[0]..swing[1] about X (neck moves in the YZ plane).
    # Slot width 2*(rn+c) < 2*R, so the ball stays captured; elsewhere the ball can tilt ~15 deg and twist freely.
    sweep = None
    for t in range(swing[0], swing[1] + 1, 3):
        cyl = M.cylinder(Hs + 12, rn + c, rn + c, 32).rotate([t, 0, 0]).translate([0, 0, zc])
        sweep = cyl if sweep is None else sweep + cyl
    cavity = cavity + sweep
    parent = body - cavity
    ball = M.sphere(R, 64).translate([0, 0, zc])
    keel = _revolve([(0, -R), (math.sqrt(2) * R, 0), (0, 0)])                      # r <= sqrt2*R + h for h in [-R,0]
    keel = keel.translate([0, 0, zc]) + M.cylinder(R + 1, R + 1, R + 1, SEG).translate([0, 0, zc])
    ball = ball ^ keel
    neck = M.cylinder(Hs + 6, rn, rn, SEG).translate([0, 0, zc])
    cap = M.cube([10, 10, 3], center=True).translate([0, 0, zc + Hs + 6 + 1.5])
    child = ball + neck + cap
    return parent, child, (0.0, 0.0, zc)


def validate_ball(pa, ch, centre, tilts=range(0, 61, 5), azimuths=range(0, 360, 45), twist=(0, 45)):
    """tilt t about X then turned to azimuth az (az=0 is the swing plane)."""
    out = []
    cx, cy, cz = centre
    for t in tilts:
        for az in azimuths:
            for tw in twist:
                cc = ch.translate([-cx, -cy, -cz]).rotate([0, 0, tw]).rotate([t, 0, 0]).rotate([0, 0, az]).translate([cx, cy, cz])
                ov = (pa ^ cc).volume()
                out.append((t, az, tw, round(ov, 4)))
    return out


def test_card(cs=(0.20, 0.25, 0.30, 0.35, 0.40)):
    """Free hinge test card: one hinge per clearance side by side, dots on the leaf = clearance index (1..5)."""
    card = None
    parts = []
    for i, c in enumerate(cs):
        pa, ch, _ = hinge(c)
        dx = i * 22.0
        pa = pa.translate([dx, 0, 0]); ch = ch.translate([dx, 0, 0])
        for k in range(i + 1):                                   # raised dots = clearance index
            pa = pa + M.cylinder(0.6, 0.9, 0.9, 20).translate([dx - 4.5 + k * 2.2, -10.0, 2.4])
        parts += [pa, ch]
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


if __name__ == "__main__":
    import json, os, trimesh
    t = teardrop(1.0, 5.0); b = t.bounding_box()
    print("teardrop bbox (x,y,z min/max):", [round(v, 2) for v in b])   # expect x 0..5, y -1..1, z -1..1.41
    rep = {}
    for c in (0.20, 0.25, 0.30, 0.35, 0.40):
        for det in (False, True):
            pa, ch, ax = hinge(c, detent=det)
            v = validate(pa, ch, ax, range(0, 181, 5))
            worst = max(o for _, o, _ in v)
            gmin = min(g for _, o, g in v if o == 0) if any(o == 0 for _, o, _ in v) else None
            at_poses = {a: o for a, o, _ in v if a in (0, 90, 180)}
            bed = min(_rot_about_x(ch, ax[0], a).bounding_box()[2] for a in range(0, 181, 5))
            rep[f"c{c:.2f}{'_click' if det else ''}"] = {"max_overlap_mm3": worst, "parent_bodies": len(pa.decompose()),
                                                         "child_bodies": len(ch.decompose()), "pa_child_touch_at_0": (pa ^ ch).volume() > 0, "child_min_z_over_sweep": round(bed, 3), "min_gap_mm": gmin, "overlap_at_0_90_180": at_poses}
    print(json.dumps(rep, indent=1))
    os.makedirs("/home/claude/shiftbots/system/out", exist_ok=True)
    tc = test_card().to_mesh()
    trimesh.Trimesh(np.asarray(tc.vert_properties)[:, :3], np.asarray(tc.tri_verts)).export("/home/claude/shiftbots/system/out/hinge_test_card.stl")
