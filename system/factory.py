"""ShiftBots factory: one command -> a validated print-in-place transforming robot.

    python3 system/factory.py pickup --name t01 [--scale 1.0] [--clear 0.25 0.30 0.35] [--render]

Steps: family proportions -> skeleton (system/skeleton.py) -> family shell (dress) -> edge rounding -> click detents
-> scale -> checks -> STL + 3MF per clearance -> slicer estimate (PrusaSlicer CLI, if installed) -> LISTING.md
(+ --render: image set) + report.json in system/out/factory/<name>/. Exit code 1 if any check fails (nothing is shown or sold then).

Scaling keeps the joint clearance exact: geometry is built with clearance c/s and then scaled by s, so the printed gap is c.
Checks (all simulated geometry, evidence class C - no physical print):
  0. print risks (system/printcheck.py): first layers of different parts stay apart with elephant's foot; no wide
     ceiling over another part at < 1.2 mm (sag-fuse); click detents only interfere between their notches;
     spinning wheels are captured on their axles
  1. every joint swept alone through its range against every other part: overlap 0
  2. combined poses (robot stand, action poses): overlap 0 between all parts
  3. printed-pose gap at each joint = clearance (+-0.02), every part one body, nothing below the bed
  4. robot-mode standing stability: centre of mass inside the foot contact hull, with margin
Families: add an entry to FAMILIES with proportions (skeleton.configure keys) and a dress(parts, joints, c) function.
"""
import argparse, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton as S

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_SCALE, MAX_SCALE = 0.8, 1.6        # below 0.8 the pins/walls get thinner than FDM likes


def _pickup_dress(parts, joints, c):
    import shell_t01
    P = shell_t01.dress(parts, joints, c)
    return P, joints + list(shell_t01.WHEEL_JOINTS)


def _ridgeback_dress(parts, joints, c):
    import shell_t03
    P = shell_t03.dress(parts, joints, c)
    return P, joints + list(shell_t03.WHEEL_JOINTS)


def _sirocco_dress(parts, joints, c):
    import shell_t04
    P = shell_t04.dress(parts, joints, c)
    return P, joints + list(shell_t04.WHEEL_JOINTS)


def _sirocco_props():
    import shell_t04
    return shell_t04.PROPORTIONS


def _sirocco2_dress(parts, joints, c):
    import shell_t05
    P = shell_t05.dress(parts, joints, c)
    return P, joints + list(shell_t05.WHEEL_JOINTS)


def _sirocco2_props():
    import shell_t05
    return shell_t05.PROPORTIONS


def _dune_dress(parts, joints, c):
    import shell_t06
    P, J = shell_t06.dress(parts, joints, c)
    return P, J + list(shell_t06.WHEEL_JOINTS)


def _ridgeback_props():
    import shell_t03
    return shell_t03.PROPORTIONS


FAMILIES = {
    "pickup": {"proportions": {"T_Z": 30.0}, "dress": _pickup_dress, "shell": "shell_t01", "status": "ready (T-01)"},
    "ridgeback": {"proportions": _ridgeback_props, "dress": _ridgeback_dress, "shell": "shell_t03",
                  "status": "T-03 premium off-road pickup (v2 skeleton proportions)"},
    "sirocco": {"proportions": _sirocco_props, "dress": _sirocco_dress, "shell": "shell_t04",
                "status": "T-04 autonomous desert-racing buggy (open wheels, roll cage, boxer-engine legs)"},
    "sirocco2": {"proportions": _sirocco2_props, "dress": _sirocco2_dress, "shell": "shell_t05",
                 "status": "T-05 vehicle-first hybrid: sculpted SDF body shells on the T-04 core"},
    "dune": {"proportions": {}, "dress": _dune_dress, "shell": "shell_t06",
             "status": "T-06 Dune Runner: legs fold under the chassis, hands into the forearms, robot back = car top"},
    "sports": {"proportions": None, "dress": None, "status": "todo: low wide body, long hood"},
    "tank": {"proportions": None, "dress": None, "status": "todo: tracks on legs, turret = head/backpack"},
    "jet": {"proportions": None, "dress": None, "status": "todo: needs a wing hinge on the arms"},
    "digger": {"proportions": None, "dress": None, "status": "todo: dumper/loader, bucket arm"},
}

CUR_POSES = [None]     # family pose set (shell module POSES), else the default POSES below
POSES = {
    "robot_stand": {"head": 180},
    "action_arms": {"head": 180, "sh_L": -90, "sh_R": 90, "el_L": -90, "el_R": -90},
    "action_legs": {"head": 180, "hip_L": -30, "kn_L": 90, "hip_R": 30, "kn_R": 45},
    "all_min": None,      # filled per joint ranges
    "all_max": None,
}


def round_edges(parts, joints, r, c):
    """Morphological opening (erode then dilate by a sphere of radius r) outside the joint keep-out zones.
    The result is a subset of the input (opening is anti-extensive), so it can never add a collision;
    the checks are re-run anyway. Zero-volume boolean slivers are dropped."""
    from manifold3d import Manifold as M
    import shell_t01
    ko = shell_t01.keepout(joints, {j[0]: S.joint_radius(j[0]) for j in joints}, c)
    s = M.sphere(r, 10)
    out = {}
    for n, x in parts.items():
        o = x.minkowski_difference(s).minkowski_sum(s)
        comp = [q for q in ((o - ko) + (x ^ ko)).decompose() if q.volume() > 0.5]
        m = comp[0]
        for q in comp[1:]:
            m = m + q
        out[n] = m
    return out


def make(family, scale=1.0, clear=0.30, round_r=None):
    fam = FAMILIES[family]
    import importlib
    CUR_POSES[0] = getattr(importlib.import_module(fam["shell"]), "POSES", None) if fam.get("shell") else None
    if fam["dress"] is None:
        raise SystemExit(f"family '{family}' not built yet ({fam['status']})")
    if not MIN_SCALE <= scale <= MAX_SCALE:
        raise SystemExit(f"scale {scale} outside {MIN_SCALE}..{MAX_SCALE}")
    props = fam["proportions"]() if callable(fam["proportions"]) else fam["proportions"]
    S.configure(**props)
    cs = clear / scale
    parts, joints = S.build(cs)
    parts, joints = fam["dress"](parts, joints, cs)
    if round_r is None:
        round_r = float(os.environ.get("ROUND", 0.6))
    if round_r > 0:
        parts = round_edges(parts, joints, round_r / scale, cs)
        bed = S.box(-500, 500, -500, 500, 0, 500)
        parts = {k: v ^ bed for k, v in parts.items()}        # rounding can leave 1e-6 mm below the bed
    full, nob, det = S.detents(parts, joints, cs)
    # hybrid families: snap-on armour (printed separately, glued/pegged on after printing). It moves with its part,
    # so every sweep, pose and the stability check include it; the print-in-place checks use the core only.
    import importlib
    armor = dict(getattr(importlib.import_module(fam["shell"]), "ARMOR", {}) or {})
    if armor and round_r > 0:
        armor = round_edges(armor, joints, round_r / scale, cs)
    if scale != 1.0:
        full = {k: v.scale([scale] * 3) for k, v in full.items()}
        nob = {k: v.scale([scale] * 3) for k, v in nob.items()}
        armor = {k: v.scale([scale] * 3) for k, v in armor.items()}
        joints = [(n, pa, ch, y * scale, z * scale, x0 * scale, x1 * scale, rng) for n, pa, ch, y, z, x0, x1, rng in joints]
    return full, joints, {"nobump": nob, "detents": det, "armor": armor}


def with_armor(parts, armor):
    return {k: (v + armor[k]) if k in armor else v for k, v in parts.items()}


def clamp_pose(joints, angles):
    """Clamp a named pose to each joint's range (families may restrict ranges)."""
    rng = {j[0]: j[7] for j in joints}
    out = {}
    for k, a in angles.items():
        if k in rng:
            lo, hi = rng[k] if k != "head" else (0, 180)
            out[k] = min(max(a, lo), hi)
    return out


def pose_overlap(parts, joints, angles):
    P = S.pose(parts, joints, clamp_pose(joints, angles))
    names = list(P)
    worst, where = 0.0, None
    for i in range(len(names)):
        for k in range(i + 1, len(names)):
            v = (P[names[i]] ^ P[names[k]]).volume()
            if v > worst:
                worst, where = v, (names[i], names[k])
    return round(worst, 3), where


def stability(parts, joints):
    """Robot mode upright: robot 'down' is -Y (feet end). Contact = all vertices within 0.3 mm of the lowest Y.
    Returns margin (mm) of the centre of mass inside the contact hull (XZ plane); negative = falls over."""
    from scipy.spatial import ConvexHull
    P = S.pose(parts, joints, clamp_pose(joints, (CUR_POSES[0] or POSES)["robot_stand"]))
    vol, mom, pts = 0.0, np.zeros(3), []
    for m in P.values():
        mesh = m.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3]
        t = np.asarray(mesh.tri_verts)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        dv = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6.0           # signed tetra volumes from the origin
        vol += dv.sum(); mom += ((a + b + c) / 4.0 * dv[:, None]).sum(0)
        pts.append(v)
    com = mom / vol
    V = np.vstack(pts)
    ymin = V[:, 1].min()
    foot = V[V[:, 1] < ymin + 0.3][:, [0, 2]]
    hull = ConvexHull(foot)
    q = com[[0, 2]]
    margin = -max(float(np.dot(e[:2], q) + e[2]) for e in hull.equations)   # equations: n.x + d <= 0 inside
    return {"robot_height_mm": round(float(V[:, 1].max() - ymin), 1), "com_xz": [round(float(q[0]), 2), round(float(q[1]), 2)], "foot_area_mm2": round(float(hull.volume), 1),
            "margin_mm": round(margin, 2), "stands": margin > 1.0}


def check(full, joints, clear, step, extra):
    """full = print geometry (with detent bumps); sweeps and poses use the bump-free copy, the detents are checked
    separately (their small interference between notches is the click)."""
    core = extra["nobump"]
    armor = extra.get("armor", {})
    parts = with_armor(core, armor)
    rep = {"joint_sweeps": {}, "poses": {}}
    fails = []
    base = S.validate(parts, joints, step=step)
    if armor:                                   # printed gaps / one-body rule are about the print-in-place core
        P0 = S.pose(core, joints, {})
        base["printed_pose_gaps"] = {j[0]: round(P0[j[1]].min_gap(P0[j[2]], 2.0), 3) for j in joints}
        base["bodies"] = {n: len(p.decompose()) for n, p in core.items()}
        rep["armor_pieces"] = {n: len(a.decompose()) for n, a in armor.items()}
    ok = True
    for j in joints:
        r = base[j[0]]
        rep["joint_sweeps"][j[0]] = r
        _r = bool(r["max_overlap_mm3"] == 0.0)
        ok &= _r
        if not _r: fails.append('r["max_overlap_mm3"] == 0.0')
    gaps = base["printed_pose_gaps"]
    rep["printed_gaps"] = gaps
    _r = bool(all(abs(g - clear) <= 0.02 for g in gaps.values()))
    ok &= _r
    if not _r: fails.append('all(abs(g - clear) <= 0.02 for g in gaps.values())')
    rep["bodies"] = base["bodies"]
    _r = bool(all(n == 1 for n in base["bodies"].values()))
    ok &= _r
    if not _r: fails.append('all(n == 1 for n in base["bodies"].values())')
    zmin = min(p.bounding_box()[2] for p in parts.values())
    rep["z_min"] = round(zmin, 3)
    _r = bool(zmin >= -1e-4)
    ok &= _r
    if not _r: fails.append('zmin >= -1e-4')
    rng = {j[0]: j[7] for j in joints}
    poses = dict(CUR_POSES[0] or POSES)
    poses["all_min"] = {k: (180 if k == "head" else lo) for k, (lo, hi) in rng.items()}
    poses["all_max"] = {k: (180 if k == "head" else hi) for k, (lo, hi) in rng.items()}
    for pn, ang in poses.items():
        w, where = pose_overlap(parts, joints, ang)
        rep["poses"][pn] = {"overlap_mm3": w, "at": where}
        _r = bool(w == 0.0)
        ok &= _r
        if not _r: fails.append('w == 0.0')
    drep, dok = S.check_detents(full, joints, extra["detents"], clear, step=max(step, 5))
    rep["detents"] = drep
    for v in extra["detents"].values():
        v.pop("_bump", None)
    _r = bool(dok)
    ok &= _r
    if not _r: fails.append('dok')
    import printcheck
    fl_ok, rep["first_layer"] = printcheck.first_layer(full)
    ce_ok, rep["ceilings"] = printcheck.ceilings(full)
    _r = bool(fl_ok and ce_ok)
    ok &= _r
    if not _r: fails.append('fl_ok and ce_ok')
    cap = {}
    for jn, pa, ch, y, z, x0, x1, rng in joints:          # spinning wheels must be captured on their axle
        if jn.startswith("wheel"):
            out = 1.0 if x0 > 0 else -1.0
            v = (full[ch].translate([out * (clear + 0.6), 0, 0]) ^ full[pa]).volume()
            cap[jn] = round(v, 2)
            _r = bool(v > 1.0)
            ok &= _r
            if not _r: fails.append('v > 1.0')
    rep["wheel_capture_overlap_mm3"] = cap
    st = stability(with_armor(full, armor), joints)
    rep["stability"] = st
    _r = bool(st["stands"])
    ok &= _r
    if not _r: fails.append('st["stands"]')
    rep["fail_reasons"] = fails
    rep["pass"] = bool(ok)
    return rep


def export(parts, path):
    import trimesh
    ms = []
    for m in parts.values():
        mm = m.to_mesh()
        ms.append(trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)))
    trimesh.util.concatenate(ms).export(path)


def export_3mf(parts, path, name):
    """Minimal 3MF core file (no extra dependencies): ONE object holding every part, in print position, mm units.
    One object keeps slicers from re-arranging the interlocked parts."""
    import zipfile
    vs, ts, off = [], [], 0
    for m in parts.values():
        mm = m.to_mesh()
        v = np.asarray(mm.vert_properties)[:, :3]; t = np.asarray(mm.tri_verts) + off
        vs.append(v); ts.append(t); off += len(v)
    V, T = np.vstack(vs), np.vstack(ts)
    verts = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
    tris = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<metadata name="Title">{name}</metadata><metadata name="Designer">ShiftBots / Savranne Studio</metadata>'
             f'<resources><object id="1" type="model" name="{name}"><mesh><vertices>{verts}</vertices>'
             f'<triangles>{tris}</triangles></mesh></object></resources><build><item objectid="1"/></build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", model)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("family", choices=sorted(FAMILIES))
    ap.add_argument("--name", required=True)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--clear", type=float, nargs="+", default=[0.25, 0.30, 0.35])
    ap.add_argument("--step", type=int, default=5)
    ap.add_argument("--no-export", action="store_true", help="checks only (CI)")
    ap.add_argument("--render", action="store_true", help="also render the owner/listing image set (Blender, slow)")
    a = ap.parse_args()
    out = os.path.join(HERE, "out", "factory", a.name)
    os.makedirs(out, exist_ok=True)
    report = {"family": a.family, "scale": a.scale, "evidence": "C (simulated geometry, not printed)", "builds": {}}
    allok = True
    for c in a.clear:
        t0 = time.time()
        parts, joints, extra = make(a.family, a.scale, c)
        rep = check(parts, joints, c, a.step, extra)
        rep["seconds"] = round(time.time() - t0, 1)
        bb = [p.bounding_box() for p in parts.values()]
        rep["print_size_mm"] = [round(max(b[3 + i] for b in bb) - min(b[i] for b in bb), 1) for i in range(3)]
        tag = f"c{int(round(c * 100)):03d}"
        if rep["pass"] and not a.no_export:
            export(parts, os.path.join(out, f"{a.name}_{tag}.stl"))
            export_3mf(parts, os.path.join(out, f"{a.name}_{tag}.3mf"), f"ShiftBot {a.name.upper()} ({c:.2f} mm)")
            vol = sum(p.volume() for p in parts.values())
            rep["solid_volume_cm3"] = round(vol / 1000, 1)
            import shutil
            if shutil.which("prusa-slicer") and abs(c - 0.30) < 1e-6:
                import slice as SL
                rep["slice"] = SL.slice_stl(os.path.join(out, f"{a.name}_{tag}.stl"))
        report["builds"][tag] = rep
        allok &= rep["pass"]
        print(f"{a.name} {tag}: {'PASS' if rep['pass'] else 'FAIL'}  {rep['seconds']} s  size {rep['print_size_mm']} mm  "
              f"stability margin {rep['stability']['margin_mm']} mm")
    report["pass"] = bool(allok)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    if allok and not a.no_export:
        import listing
        print("listing:", listing.write(a.name, a.family))
        if a.render:
            import factory_render
            print("renders:", factory_render.render_set(a.family, a.name, a.scale))
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
