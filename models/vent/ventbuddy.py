"""Vent Buddy - a peeking character that clips onto a car air-vent slat (Savranne Studio original).
Two parts, both print flat with no supports:
  * figure  : face up, flat back on the bed; a slot in the back takes the clip tab (slides in from below)
  * clip    : flat 2D profile, 4 mm thick; tab + fork that grips a horizontal (or vertical) slat
Clip sizes: S grips slats 1.0-2.2 mm, L grips 2.2-4.2 mm (prongs flex; lead-in chamfers).
Units mm. Installed frame: figure face -> +Y (driver), vertical -> Z. Print frame: figure lies with Y_inst -> +z.
usage: CHAR=gecko python3 ventbuddy.py  -> stl/ventbuddy_<char>.stl, stl/ventclip_S.stl, stl/ventclip_L.stl, report json
"""
import json, math, os
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS

HERE = os.path.dirname(os.path.abspath(__file__))
SEG = 64
TAB_T = 4.0            # clip thickness (print z)
FIT = 0.18             # press-fit clearance per side in the slot
TAB_D = 6.0            # how deep the tab sits in the figure back
TAB_H = 13.0           # tab length (vertical, installed)
POCKET_Z0 = -9.0       # bottom of the pocket / tab (installed Z, figure frame Y)
HALF = M.cube([200, 200, 100]).translate([-100, -100, 0])   # keep z >= 0


def ell(c, r, seg=SEG):
    return M.sphere(1.0, seg).scale(list(r)).translate(list(c))


def gecko_figure():
    """Chibi gecko peeking over the slat. Front view: wide crown with eyes on the sides, wedge face narrowing to a
    small rounded chin; crest spikes, raised spot pattern, curled tail tip at the side, flat splayed toe pads on the
    slat edge. Print: flat back on the bed, face up (+z). Returns (figure, pocket z-range)."""
    crown = ell((0, 3.5, 0), (15.0, 9.0, 9.6))
    chin = ell((0, -9.0, 0.6), (6.2, 4.6, 7.6))
    f = M.batch_hull([crown, chin])
    # eyes on the sides of the head: raised domes with a lid ring and a clearly cut vertical slit pupil
    for sx in (1, -1):
        c = (sx * 11.6, 3.8, 5.4)
        f = f + ell(c, (4.6, 4.4, 4.0))                                              # lid
        f = f + ell((c[0] + sx * 0.5, c[1], c[2] + 0.6), (3.7, 3.7, 3.6))           # eyeball
        f = f - M.cube([1.1, 5.0, 2.0], center=True).translate([c[0] + sx * 0.6, c[1], c[2] + 4.2])
        # rounded nostrils on the snout tip
        f = f - ell((sx * 2.2, -3.4, 9.3), (0.8, 0.6, 0.9), 16)
    # smile: 0.9 mm band cut 0.8 mm into the lower face, following the wedge
    pts = [(7.6 * t, -7.2 + 2.6 * t * t) for t in np.linspace(-1, 1, 41)]
    up = [(x, y + 0.45) for x, y in pts]; dn = [(x, y - 0.45) for x, y in pts[::-1]]
    band = M.extrude(CS([(up + dn)[::-1]]), 30)
    inner = M.batch_hull([ell((0, 3.5, 0), (14.2, 8.2, 8.8)), ell((0, -9.0, 0.6), (5.4, 3.8, 6.8))])
    f = f - ((band - inner) ^ M.cube([60, 60, 30]).translate([-30, -30, 5.0]))
    # crest: row of low pointed spikes on the crown, leaning back (up)
    for x, h in ((-4.5, 1.2), (-1.5, 1.6), (1.5, 1.6), (4.5, 1.2)):
        y0 = 3.5 + 9.0 * math.sqrt(max(0.0, 1 - (x / 15.0) ** 2)) - 1.6
        f = f + M.batch_hull([ell((x, y0, 4.2), (1.4, 1.0, 1.6), 14), M.sphere(0.25, 8).translate([x, y0 + 1.4 + h, 3.0])])
    # leopard-gecko spots: low raised discs scattered over the crown and cheeks (paintable / colour-change layer)
    for (x, y, r) in ((-6.5, 8.0, 1.2), (6.2, 8.4, 1.0), (0.0, 8.6, 1.3), (-3.2, 5.6, 0.9), (3.4, 5.4, 1.1),
                      (-9.0, -1.5, 1.0), (8.8, -1.8, 1.2), (-5.6, -3.4, 0.8), (5.2, -3.8, 0.9), (0.0, 2.6, 0.8)):
        zc = 9.6 * math.sqrt(max(0.0, 1 - (x / 15.0) ** 2 - ((y - 3.5) / 9.0) ** 2))
        if zc < 2.0:
            zc = 7.0
        f = f + ell((x, y, zc - 0.25), (r, r, 0.55), 20)
    # curled tail tip hanging beside the head (flat relief, lies on the bed)
    tail = []
    for t in np.linspace(0, 1, 18):
        ang = math.radians(-90 + 300 * t)
        rad = 5.2 - 2.6 * t
        tail.append(ell((17.0 + rad * math.cos(ang), -7.5 + rad * math.sin(ang), 1.6), (1.9 - 0.9 * t, 1.9 - 0.9 * t, 1.6 - 0.5 * t), 16))
    tail = [M.batch_hull([a, b]) for a, b in zip(tail[:-1], tail[1:])]
    root = M.batch_hull([ell((3.0, -11.5, 1.6), (2.6, 2.2, 1.6), 16), ell((17.0, -12.7, 1.6), (1.9, 1.9, 1.6), 16)])
    for p in tail + [root]:
        f = f + p
    # hands on the slat edge: flat palms, splayed flat toes with wide flat gecko pads (low, lying on the bed)
    for sx in (1, -1):
        palm = ell((sx * 9.5, 11.2, 2.2), (3.4, 2.6, 2.2))
        f = f + palm
        for ang, L in ((-38, 3.6), (-12, 4.4), (14, 4.4), (40, 3.6)):
            a = math.radians(90 + sx * ang)
            base = (sx * 9.5 + 1.2 * math.cos(a), 11.6 + 1.2 * math.sin(a), 1.4)
            tip = (sx * 9.5 + (1.2 + L) * math.cos(a), 11.6 + (1.2 + L) * math.sin(a), 1.2)
            f = f + M.batch_hull([ell(base, (0.85, 0.85, 1.0), 12), ell(tip, (0.7, 0.7, 0.9), 12)])
            f = f + ell(tip, (1.35, 1.35, 0.75), 18).rotate([0, 0, 0])               # flat round pad
    f = f ^ HALF
    # blind pocket in the back for the clip tab (pushed straight in, invisible from the front)
    w = TAB_T + 2 * FIT
    z0 = POCKET_Z0
    pocket = M.cube([w, TAB_H + 2 * FIT, TAB_D + FIT]).translate([-w / 2, z0 - FIT, 0])
    f = f - pocket
    return f, (z0, z0 + TAB_H)


def smile_cut(f, pts, inner, zmin=5.0, w=0.9):
    """Cut a w-wide groove along a polyline (x,y) only into the front skin (outside `inner`, above zmin)."""
    pts = sorted(pts)
    up = [(x, y + w / 2) for x, y in pts]; dn = [(x, y - w / 2) for x, y in pts[::-1]]
    band = M.extrude(CS([(up + dn)[::-1]]), 30)
    return f - ((band - inner) ^ M.cube([80, 80, 30]).translate([-40, -40, zmin]))


def add_pocket(f):
    w = TAB_T + 2 * FIT
    pocket = M.cube([w, TAB_H + 2 * FIT, TAB_D + FIT]).translate([-w / 2, POCKET_Z0 - FIT, 0])
    f = f - pocket
    parts = f.decompose()                      # drop zero-volume slivers left by groove cuts
    keep = [p for p in parts if p.volume() > 0.5]
    out = keep[0]
    for p in keep[1:]:
        out = out + p
    return out


def curl_tail(cx, cy, root_from, r0=5.2, th=1.9, z=1.6, turns=300):
    pts = []
    for t in np.linspace(0, 1, 18):
        ang = math.radians(-90 + turns * t)
        rad = r0 - 0.5 * r0 * t
        pts.append(ell((cx + rad * math.cos(ang), cy + rad * math.sin(ang), z), (th - 0.45 * th * t, th - 0.45 * th * t, z - 0.3 * z * t), 16))
    out = M.batch_hull([ell(root_from, (th + 0.6, th + 0.3, z), 16), ell((cx, cy - r0, z), (th, th, z), 16)])
    for a, b in zip(pts[:-1], pts[1:]):
        out = out + M.batch_hull([a, b])
    return out


def cat_figure():
    """Chibi cat peeking over the slat: pointed ears, big eyes with slit pupils, tiny nose, 'w' mouth, whisker grooves,
    round paws with toe beans over the slat edge, curled tail at the side."""
    head = ell((0, 0, 0), (15.5, 11.5, 9.6))
    cheeks = ell((0, -4.0, 0.4), (13.0, 7.0, 8.6))
    f = M.batch_hull([head, cheeks])
    for sx in (1, -1):
        # ear: hull of a fat base and a point, inner ear recess
        base = ell((sx * 7.6, 8.0, 3.8), (4.4, 2.4, 3.4), 24)
        tip = M.sphere(0.6, 10).translate([sx * 9.4, 16.2, 2.6])
        f = f + M.batch_hull([base, tip])
        f = f - M.batch_hull([ell((sx * 7.8, 9.4, 6.6), (2.4, 1.2, 1.6), 16), M.sphere(0.3, 8).translate([sx * 9.0, 14.4, 4.8])])
        # eyes: raised almond domes, vertical slit pupils
        c = (sx * 6.4, 1.6, 6.3)
        f = f + ell(c, (3.9, 3.4, 2.8))
        f = f - M.cube([1.5, 4.6, 2.4], center=True).translate([c[0], c[1], c[2] + 2.9])
        # whisker grooves: three per side, fanning out over the cheek
        for k, (ang, y0) in enumerate(((10, -4.2), (0, -5.4), (-10, -6.6))):
            a = math.radians(ang)
            pts = [(sx * (6.5 + 7.5 * t), y0 + sx * 7.5 * t * math.tan(a) * sx) for t in np.linspace(0, 1, 12)]
            inner = M.batch_hull([ell((0, 0, 0), (14.8, 10.8, 8.9)), ell((0, -4.0, 0.4), (12.3, 6.3, 7.9))])
            f = smile_cut(f, pts, inner, zmin=3.0, w=0.6)
    # tiny triangular nose (raised) and 'w' mouth
    f = f + M.batch_hull([ell((-1.3, -3.0, 8.6), (0.7, 0.5, 0.6), 10), ell((1.3, -3.0, 8.6), (0.7, 0.5, 0.6), 10),
                          ell((0, -4.4, 8.6), (0.5, 0.5, 0.6), 10)])
    inner = M.batch_hull([ell((0, 0, 0), (14.8, 10.8, 8.9)), ell((0, -4.0, 0.4), (12.3, 6.3, 7.9))])
    w_pts = [(x, -5.6 - 1.2 * math.sin(math.pi * (x + 3.2) / 3.2) ** 2 * 0.9) for x in np.linspace(-3.2, 3.2, 31)]
    f = smile_cut(f, w_pts, inner, zmin=4.0, w=0.7)
    # paws over the slat edge: round paws with three toe beans and a palm pad (raised)
    for sx in (1, -1):
        cx, cy = sx * 7.6, -12.4
        f = f + ell((cx, cy - 1.2, 2.6), (4.0, 3.2, 2.6))
        f = f + ell((cx, cy + 1.6, 2.2), (3.8, 2.6, 2.2))
        for dx in (-2.2, 0.0, 2.2):
            f = f + ell((cx + dx, cy + 3.0 - 0.25 * abs(dx), 3.6), (0.95, 0.85, 0.5), 14)
        f = f + ell((cx, cy + 0.6, 4.0), (1.6, 1.1, 0.5), 16)
    f = f + curl_tail(18.0, -6.0, (5.0, -10.0, 2.0), r0=5.0, th=2.2, z=1.9)
    f = f ^ HALF
    return add_pocket(f), None


def dragon_figure():
    """Chibi dragon peeking over the slat: wedge snout with flared nostrils, back-swept horns, heavy brows, crest,
    small fangs, folded bat-wing tips at the sides, three-clawed hands over the slat edge."""
    crown = ell((0, 3.0, 0), (14.5, 9.4, 9.4))
    snout = ell((0, -11.4, 0.8), (7.6, 6.2, 8.0))
    f = M.batch_hull([crown, snout])
    inner = M.batch_hull([ell((0, 3.0, 0), (13.7, 8.6, 8.6)), ell((0, -11.4, 0.8), (6.8, 5.4, 7.2))])
    for sx in (1, -1):
        # horns: tapered, sweeping up and outward from the crown (flat relief on the bed side)
        h = [ell((sx * (8.0 + 1.6 * t * 4), 9.0 + 5.5 * t, 4.0 - 2.2 * t), (1.9 - 1.2 * t, 1.9 - 1.2 * t, 1.9 - 1.0 * t), 16) for t in np.linspace(0, 1, 6)]
        for a, b in zip(h[:-1], h[1:]):
            f = f + M.batch_hull([a, b])
        # eyes + heavy brow ridge
        c = (sx * 8.0, 2.4, 6.8)
        f = f + ell(c, (3.6, 3.2, 3.0))
        f = f - M.cube([1.0, 4.0, 2.0], center=True).translate([c[0], c[1], c[2] + 3.0])
        f = f + M.batch_hull([ell((sx * 9.6, 5.6, 7.4), (3.0, 1.2, 1.4), 16), ell((sx * 4.0, 4.6, 8.4), (1.6, 1.0, 1.0), 12)])
        # flared nostrils on the snout tip
        f = f + ell((sx * 2.8, -12.4, 7.4), (2.0, 1.6, 1.3), 16)
        f = f - ell((sx * 2.9, -12.6, 8.6), (0.9, 0.7, 1.0), 12)
        # fang at the mouth corner (points down, relief)
        f = f + M.batch_hull([ell((sx * 4.2, -14.0, 4.6), (0.8, 0.5, 0.8), 10), M.sphere(0.2, 6).translate([sx * 4.0, -15.7, 3.8])])
        # folded wing tips beside the head: 3 ribs + membrane (flat, on the bed)
        root = (sx * 13.0, 0.0, 1.6)
        for ang, L in ((40, 9.0), (10, 10.5), (-20, 8.0)):
            a = math.radians(ang)
            tip = (root[0] + sx * L * math.cos(a), root[1] + L * math.sin(a), 1.2)
            f = f + M.batch_hull([ell(root, (1.1, 1.1, 1.4), 12), ell(tip, (0.45, 0.45, 0.9), 10)])
        ribs = ((40, 9.5), (10, 11.0), (-22, 8.5))
        tips = [(root[0] + sx * L * math.cos(math.radians(an)), root[1] + L * math.sin(math.radians(an))) for an, L in ribs]
        mem = M.batch_hull([ell((root[0], root[1], 0.7), (1.0, 1.0, 0.7), 10)] + [ell((x, y, 0.7), (0.5, 0.5, 0.7), 8) for x, y in tips])
        for (x1, y1), (x2, y2) in zip(tips[:-1], tips[1:]):
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            vx, vy = mx - root[0], my - root[1]; n = math.hypot(vx, vy)
            mem = mem - M.cylinder(4, 2.6, 2.6, 32).translate([mx + vx / n * 1.6, my + vy / n * 1.6, -1])
        f = f + mem
    # crest spikes along the crown
    for x, hgt in ((-3.6, 1.6), (0.0, 2.2), (3.6, 1.6)):
        y0 = 3.0 + 9.4 * math.sqrt(max(0.0, 1 - (x / 14.5) ** 2)) - 1.8
        f = f + M.batch_hull([ell((x, y0, 4.6), (1.5, 1.0, 1.7), 14), M.sphere(0.25, 8).translate([x, y0 + 1.6 + hgt, 3.2])])
    # belly-plate style scale ridges on the snout bridge
    for k in range(3):
        y = -1.0 - 2.4 * k
        f = smile_cut(f, [(x, y) for x in np.linspace(-2.4 + 0.4 * k, 2.4 - 0.4 * k, 9)], inner, zmin=7.5, w=0.5)
    # toothy grin
    f = smile_cut(f, [(5.4 * t, -14.2 + 1.8 * t * t) for t in np.linspace(-1, 1, 31)], inner, zmin=3.5, w=0.9)
    f = f ^ HALF
    return add_pocket(f), None


def clip(gap):
    """2D profile in (Y_inst, Z_inst) extruded TAB_T. Returned in print frame: profile in XY, thickness z."""
    t = 2.2           # prong thickness
    L = 15.0          # prong length into the vent
    neck = 3.0        # gap between figure back and vent face
    def rect(y0, y1, z0, z1):
        return CS.square([y1 - y0, z1 - z0]).translate([y0, z0])
    cs = rect(0, TAB_D, POCKET_Z0, POCKET_Z0 + TAB_H)                       # tab (inside figure)
    cs = cs + rect(-neck, 0.01, -3.0, 3.0)                          # neck
    zt, zb = gap / 2, -gap / 2
    cs = cs + rect(-neck - 2.5, -neck + 0.01, zb - t, zt + t)       # fork bridge
    cs = cs + rect(-neck - L, -neck - 2.4, zt, zt + t)              # upper prong
    cs = cs + rect(-neck - L, -neck - 2.4, zb - t, zb)              # lower prong
    # grip bumps (inward 0.35 mm) near the prong tips + lead-in chamfers at the tips
    for z0, sgn in ((zt, -1), (zb, 1)):
        y = -neck - L + 3.0
        cs = cs + CS.circle(1.0, 24).scale([1.6, 0.35]).translate([y, z0])
    cs = cs - CS([[(-neck - L - 0.01, zt - 0.01), (-neck - L + 1.6, zt - 0.01), (-neck - L - 0.01, zt + 1.0)]])
    cs = cs - CS([[(-neck - L - 0.01, zb + 0.01), (-neck - L - 0.01, zb - 1.0), (-neck - L + 1.6, zb + 0.01)]])
    m = M.extrude(cs, TAB_T)
    return m


def save(m, path):
    import trimesh
    mesh = m.to_mesh()
    t = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=True)
    t.export(path)
    return t


if __name__ == "__main__":
    char = os.environ.get("CHAR", "gecko")
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    fig, pocket = {"gecko": gecko_figure, "cat": cat_figure, "dragon": dragon_figure}[char]()
    rep = {"char": char, "figure_genus": fig.genus(), "figure_bodies": len(fig.decompose()),
           "figure_size": [round(v, 1) for v in np.subtract(fig.bounding_box()[3:], fig.bounding_box()[:3])]}
    save(fig, os.path.join(HERE, "stl", f"ventbuddy_{char}.stl"))
    for name, gap in (("S", 1.4), ("L", 2.8)):
        c = clip(gap)
        rep[f"clip_{name}"] = {"gap_mm": gap, "gap_at_bumps_mm": round(gap - 0.7, 2),
                               "bodies": len(c.decompose()), "size": [round(v, 1) for v in np.subtract(c.bounding_box()[3:], c.bounding_box()[:3])]}
        save(c, os.path.join(HERE, "stl", f"ventclip_{name}.stl"))
        # fit check: tab (installed) must sit inside the slot with FIT clearance and not touch the figure
        # tab in installed coords: X in [-TAB_T/2, TAB_T/2], Y_inst in [0, TAB_D], Z in [-13, -13+TAB_H]
        # figure print frame: X=X, Y_print=Z_inst, z_print=Y_inst
        tab = M.cube([TAB_T, TAB_H, TAB_D]).translate([-TAB_T / 2, POCKET_Z0, 0])
        rep[f"clip_{name}"]["tab_vs_figure_overlap_mm3"] = round((tab ^ fig).volume(), 4)
        rep[f"clip_{name}"]["min_wall_behind_pocket_note"] = "pocket depth %.2f mm of figure" % (TAB_D + FIT)
    json.dump(rep, open(os.path.join(HERE, "stl", f"report_{char}.json"), "w"), indent=1)
    print(json.dumps(rep))
