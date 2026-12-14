"""Premium (photo-real) renderer for ShiftBots families. Renders the REAL print geometry (same manifolds as the STL).
    python3 system/render_pro.py ridgeback --name t03 [--set] [--res 1400] [--spp 128] [--scheme orange]
Realism pieces:
  * per-triangle paint classes (wheels, joint knuckles = gunmetal, family ZONES) carried through every pose
  * print-pose ("rest") coordinates stored as mesh attributes -> decals and stripes stay glued to the parts in any pose
    (door graphics, bed text, tailgate lettering, tyre sidewall lettering via projected UV maps; racing stripes in-shader)
  * metallic-flake paint under a clear coat, AO-darkened panel lines, satin textured plastics, gunmetal with edge wear,
    smoked glass, emissive LEDs, rubber tyres
  * product studio: seamless backdrop, large key softbox, coloured rim strips, top strip for paint highlights, DOF
"""
import argparse, importlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory as F, skeleton as S

HERE = os.path.dirname(os.path.abspath(__file__))
U = 0.01
MATS = ["BASE", "RUBBER", "RIM", "GLASS", "LED", "FRAME", "TAIL", "EYE", "ACCENT", "STEEL", "AMBER", "JOINT", "CHROME", "CLOTH"]
PART_MAT = {"torso": "PAINT", "head": "PAINT", "hand": "PAINT", "cage": "PAINT", "upper": "PAINT", "fore": "PAINT", "thigh": "PAINT", "shin": "PAINT",
            "wheel": "RUBBER"}
SCHEMES = {   # paint, stripe/secondary, accent metal, eye
    "orange": dict(paint=(0.62, 0.105, 0.012), stripe=(0.012, 0.012, 0.014), helm=(0.30, 0.31, 0.33), eye=(0.15, 0.85, 1.0), name="Lava Orange"),
    "white": dict(paint=(0.78, 0.79, 0.80), stripe=(0.02, 0.022, 0.025), helm=(0.05, 0.05, 0.055), eye=(1.0, 0.25, 0.05), name="Arctic White"),
    "green": dict(paint=(0.035, 0.09, 0.045), stripe=(0.55, 0.42, 0.22), helm=(0.30, 0.28, 0.24), eye=(1.0, 0.75, 0.15), name="Forest Green"),
    "blue": dict(paint=(0.008, 0.04, 0.20), stripe=(0.75, 0.76, 0.78), helm=(0.30, 0.31, 0.33), eye=(1.0, 0.8, 0.3), name="Midnight Blue"),
    "sand": dict(paint=(0.46, 0.33, 0.17), stripe=(0.016, 0.016, 0.018), pin=(0.75, 0.16, 0.01), helm=(0.07, 0.07, 0.075), eye=(1.0, 0.55, 0.08), name="Desert Sand"),
}


# ------------------------------------------------------------------ geometry -> classes / decal UVs
def tri_data(m):
    mm = m.to_mesh()
    v = np.asarray(mm.vert_properties)[:, :3].astype(float)
    t = np.asarray(mm.tri_verts).astype(int)
    return v, t


def classify(part, v, t, wheels, zones, joints):
    c = v[t].mean(1)
    cls = np.zeros(len(t), int)
    for pn, x0, x1, y, z, r in wheels:
        if pn != part:
            continue
        d = np.hypot(c[:, 1] - y, c[:, 2] - z)
        inx = (c[:, 0] > x0 - 0.05) & (c[:, 0] < x1 + 0.05)
        cls[inx & (d <= r + 0.05) & (d > r * 0.64)] = MATS.index("RUBBER")
        cls[inx & (d <= r * 0.64)] = MATS.index("RIM")
    for jn, pa, ch, y, z, x0, x1, rng in joints:      # hinge knuckles -> machined gunmetal
        if jn.startswith("wheel") or part not in (pa, ch):
            continue
        R = S.joint_radius(jn)
        d = np.hypot(c[:, 1] - y, c[:, 2] - z)
        inx = (c[:, 0] > x0 - 0.4) & (c[:, 0] < x1 + 0.4)
        fn = face_normals(v, t)
        cls[inx & (d <= R * 0.5) & (np.abs(fn[:, 0]) > 0.9)] = MATS.index("JOINT")     # pin caps only (machined bolts)
    for pn, mat, x0, x1, y0, y1, z0, z1 in zones:
        if pn != part:
            continue
        inside = (c[:, 0] >= x0) & (c[:, 0] <= x1) & (c[:, 1] >= y0) & (c[:, 1] <= y1) & (c[:, 2] >= z0) & (c[:, 2] <= z1)
        cls[inside] = MATS.index(mat)
    return cls


def face_normals(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def decal_rules(family):
    """Planar decal rectangles in print-pose coordinates: (uv name, part prefix, axis normal, sign, rect, flip)."""
    if family not in ("ridgeback", "sirocco", "sirocco2"):
        return []
    T0, ELB = S.T_Y0, S.ELB[0]
    ya, yb = T0 - 7.0, ELB - 11.5
    L = yb - ya
    rules = []
    for n, s in (("R", 1), ("L", -1)):
        dv = 6.6 if family.startswith("sirocco") else 5.2
        rules.append(("uv_door", f"fore_{n}", 0, s, dict(u=("y", ya, yb, s < 0), v=("z", dv, dv + L / 4.0))))
        ka, kb = S.KNEE[0] + 9.0 + 3.0, S.HIP[0] - 9.0 - 3.0
        rules.append(("uv_bed", f"thigh_{n}", 0, s, dict(u=("y", ka, kb, s < 0), v=("z", 7.5, 7.5 + (kb - ka) / 4.0))))
        if family != "sirocco2":
            rules.append(("uv_tail", f"shin_{n}", 1, -1, dict(u=("x", -24.0, 24.0, False), v=("z", 11.0, 11.0 + 48.0 / 8.0))))
    return rules


def build_uvs(part, v, t, fn, rules, wheels):
    """Return {uv_name: (ncorner, 2)} for this part (corners in triangle order)."""
    out = {}
    ax = {"x": 0, "y": 1, "z": 2}
    for name, prefix, nax, sgn, rect in rules:
        if part != prefix:
            continue
        uv = np.full((len(t) * 3, 2), -5.0)
        sel = fn[:, nax] * sgn > 0.9
        ua, u0, u1, flip = rect["u"]; va, v0, v1 = rect["v"]
        for i in np.where(sel)[0]:
            for k in range(3):
                p = v[t[i, k]]
                u = (p[ax[ua]] - u0) / (u1 - u0)
                uv[i * 3 + k] = (1.0 - u if flip else u, (p[ax[va]] - v0) / (v1 - v0))
        if name in out:
            m = out[name][:, 0] > -4
            uv[m] = out[name][m]
        out[name] = uv
    # tyre sidewall lettering (outer sidewall), polar unwrap
    for pn, x0, x1, y, z, r in wheels:
        if not part.startswith("wheel") or pn != part:
            continue
        side = 1 if x0 > 0 else -1
        uv = np.tile([0.5, 0.003], (len(t) * 3, 1))
        sel = fn[:, 0] * side > 0.9
        r0, r1 = 0.68 * r, 0.93 * r
        for i in np.where(sel)[0]:
            P = v[t[i]]
            rr = np.hypot(P[:, 1] - y, P[:, 2] - z)
            if rr.min() < r0 - 0.5 or rr.max() > r1 + 0.6:
                continue
            a = np.arctan2(P[:, 2] - z, P[:, 1] - y) / (2 * math.pi) % 1.0
            if a.max() - a.min() > 0.5:
                a[a < 0.5] += 1.0
            if a.max() - a.min() > 0.03:          # long fan triangles smear the lettering: keep them plain rubber
                continue
            if side < 0:
                a = 1.0 - a
            for k in range(3):
                uv[i * 3 + k] = (a[k], 0.08 + 0.84 * (rr[k] - r0) / (r1 - r0))
        out["uv_tyre"] = uv
    return out


# ------------------------------------------------------------------ materials
def _sock(node, ident):
    for s in node.inputs:
        if s.identifier == ident or s.name == ident:
            return s
    raise KeyError(ident)


def _mix_rgb(nt, fac, a, b):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"
    if isinstance(fac, float):
        m.inputs[0].default_value = fac
    else:
        nt.links.new(fac, m.inputs[0])
    for idx, val in ((6, a), (7, b)):
        if isinstance(val, tuple):
            m.inputs[idx].default_value = (*val, 1)
        else:
            nt.links.new(val, m.inputs[idx])
    return m.outputs[2]


def _math(nt, op, a, b=None, c=None, clamp=False):
    m = nt.nodes.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    for i, val in enumerate((a, b, c)):
        if val is None:
            continue
        if isinstance(val, (int, float)):
            m.inputs[i].default_value = val
        else:
            nt.links.new(val, m.inputs[i])
    return m.outputs[0]


def _decal(nt, color, uvname, img):
    uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = uvname
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "CLIP" if uvname != "uv_tyre" else "REPEAT"
    tex.interpolation = "Cubic"
    nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
    return _mix_rgb(nt, tex.outputs["Alpha"], color, tex.outputs["Color"]), tex.outputs["Alpha"]


def _ao_darken(nt, color, amount=0.55, dist=0.03):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = dist; ao.samples = 8
    f = _math(nt, "MULTIPLY_ADD", ao.outputs["AO"], amount, 1.0 - amount)   # 1 - amount*(1-AO)
    f = _math(nt, "MAXIMUM", f, 0.0)
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[0].default_value = 1.0
    nt.links.new(color, m.inputs[6])
    c = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(f, c.inputs[k])
    nt.links.new(c.outputs[0], m.inputs[7])
    return m.outputs[2]


def _noise_bump(nt, bsdf, scale, strength, socket="Normal"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = 0.002
    nt.links.new(n.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], _sock(bsdf, socket))


EYE_ON = [True]
STYLE = {}          # per-family paint layout (set by Model): rally = off-centre orange band, lower = two-tone height
FAMILY_STYLES = {"sirocco2": dict(rally=(-22.5, -14.0), lower=8.6)}


def materials(scheme, decal_imgs):
    import bpy
    sc = SCHEMES[scheme]

    def new(name):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        return m, nt, nt.nodes["Principled BSDF"]

    out = {}
    # --- body paint: metallic flake + clear coat, stripes, decals, AO in panel lines
    m, nt, b = new("paint")
    rest = nt.nodes.new("ShaderNodeAttribute"); rest.attribute_name = "rest"
    rn = nt.nodes.new("ShaderNodeAttribute"); rn.attribute_name = "rnorm"
    ok = nt.nodes.new("ShaderNodeAttribute"); ok.attribute_name = "stripe_ok"
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rest.outputs["Vector"], sx.inputs[0])
    sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rn.outputs["Vector"], sn.inputs[0])
    ax_ = _math(nt, "ABSOLUTE", sx.outputs["X"])
    if STYLE.get("rally"):                       # off-centre rally block (signed x), no centre stripes
        r0, r1 = STYLE["rally"]
        band = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", sx.outputs["X"], r0), _math(nt, "LESS_THAN", sx.outputs["X"], r1))
        band2 = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", sx.outputs["X"], r1 + 0.8), _math(nt, "LESS_THAN", sx.outputs["X"], r1 + 1.6))
    else:
        band = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", ax_, 3.0), _math(nt, "LESS_THAN", ax_, 6.4))
        band2 = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", ax_, 7.4), _math(nt, "LESS_THAN", ax_, 8.2))
    up = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", sn.outputs["Z"], 0.55), ok.outputs["Fac"])
    stripe = _math(nt, "MULTIPLY", band, up)
    if STYLE.get("rally"):
        col = _mix_rgb(nt, stripe, sc["paint"], sc.get("pin", sc["stripe"]))
        col = _mix_rgb(nt, _math(nt, "MULTIPLY", band2, up), col, sc["stripe"])
    else:
        col = _mix_rgb(nt, stripe, sc["paint"], sc["stripe"])
        col = _mix_rgb(nt, _math(nt, "MULTIPLY", band2, up), col, sc.get("pin", sc["stripe"]))
    # dark rocker / skid band along the lower 4.6 mm of every body side (vehicle: reads as ground clearance)
    bd = nt.nodes.new("ShaderNodeAttribute"); bd.attribute_name = "body"
    if STYLE.get("lower"):                       # two-tone: dark lower body (reads as ride height + skid armour)
        rock = _math(nt, "LESS_THAN", sx.outputs["Z"], STYLE["lower"])
    else:
        rock = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", sx.outputs["Z"], 4.6), _math(nt, "LESS_THAN", sn.outputs["Z"], 0.3))
    col = _mix_rgb(nt, _math(nt, "MULTIPLY", rock, bd.outputs["Fac"]), col, (0.02, 0.02, 0.022))
    for uvn in ("uv_door", "uv_bed", "uv_tail"):
        col, _ = _decal(nt, col, uvn, decal_imgs[uvn])
    col = _ao_darken(nt, col, 0.6)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.25
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.55
    b.inputs["Coat Roughness"].default_value = 0.12
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 2600.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    out["PAINT"] = m
    # --- helmet: painted crest (|x| < 1.5) on a gunmetal-silver helmet
    m, nt, b = new("helm")
    rest = nt.nodes.new("ShaderNodeAttribute"); rest.attribute_name = "rest"
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rest.outputs["Vector"], sx.inputs[0])
    crest = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", sx.outputs["X"]), 1.35)
    col = _ao_darken(nt, _mix_rgb(nt, crest, sc["helm"], sc["paint"]), 0.6)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.26
    b.inputs["Coat Weight"].default_value = 0.7; b.inputs["Coat Roughness"].default_value = 0.05
    out["HELM"] = m

    def simple(name, colr, metal, rough, coat=0.0, emit=None, estr=0.0, bump=None, ao=0.5, aniso=0.0):
        m, nt, b = new(name)
        c = nt.nodes.new("ShaderNodeRGB"); c.outputs[0].default_value = (*colr, 1)
        col = _ao_darken(nt, c.outputs[0], ao) if ao else c.outputs[0]
        nt.links.new(col, b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        if coat:
            b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.04
        if emit:
            b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
        if aniso:
            b.inputs["Anisotropic"].default_value = aniso
        if bump:
            _noise_bump(nt, b, *bump)
        return m

    def worn(name, colr, edge, rough):
        """Gunmetal with brighter worn edges (pointiness) - machined joint look."""
        m, nt, b = new(name)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.53; mr.inputs["From Max"].default_value = 0.6
        nt.links.new(geo.outputs["Pointiness"], mr.inputs["Value"])
        col = _ao_darken(nt, _mix_rgb(nt, mr.outputs["Result"], colr, edge), 0.6)
        nt.links.new(col, b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = rough
        _noise_bump(nt, b, 900.0, 0.03)
        return m

    # --- tyre: rubber + sidewall lettering
    m, nt, b = new("rubber")
    c = nt.nodes.new("ShaderNodeRGB"); c.outputs[0].default_value = (0.028, 0.028, 0.028, 1)
    col, alpha = _decal(nt, c.outputs[0], "uv_tyre", decal_imgs["uv_tyre"])
    nt.links.new(_ao_darken(nt, col, 0.5), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.06     # rubber: almost no sheen (was reading as plastic)
    _noise_bump(nt, b, 700.0, 0.12)
    out["RUBBER"] = m
    out["RIM"] = worn("rim", (0.16, 0.165, 0.175), (0.62, 0.62, 0.64), 0.3)
    out["GLASS"] = simple("glass", (0.012, 0.022, 0.03), 0.6, 0.04, coat=1.0, ao=0)
    out["LED"] = simple("led", (0.9, 0.92, 0.95), 0.6, 0.08, emit=(1.0, 0.95, 0.85), estr=3.5, ao=0)
    out["AMBER"] = simple("amber", (1, 0.4, 0.02), 0, 0.2, emit=(1, 0.38, 0.03), estr=5.0, ao=0)
    out["TAIL"] = simple("tail", (0.8, 0.02, 0.02), 0, 0.15, emit=(1, 0.04, 0.02), estr=5.0, ao=0)
    out["EYE"] = simple("eye", sc["eye"], 0, 0.2, emit=sc["eye"], estr=14.0 if EYE_ON[0] else 0.0, ao=0)
    out["FRAME"] = simple("frame", (0.045, 0.047, 0.052), 0.75, 0.36, bump=(450.0, 0.04), ao=0.55)     # satin gunmetal
    out["ACCENT"] = simple("accent", (0.86, 0.87, 0.89), 1.0, 0.16, ao=0.4, aniso=0.4)
    out["STEEL"] = worn("steel", (0.32, 0.33, 0.35), (0.72, 0.72, 0.74), 0.28)
    out["JOINT"] = worn("joint", (0.07, 0.075, 0.085), (0.42, 0.42, 0.44), 0.3)
    out["CHROME"] = simple("chrome", (0.95, 0.95, 0.96), 1.0, 0.05, ao=0.3)
    out["CLOTH"] = simple("cloth", sc.get("cloth", (0.30, 0.085, 0.02)), 0.0, 0.88, bump=(260.0, 0.35), ao=0.7)
    return out


# ------------------------------------------------------------------ scene
def studio(target, cam_loc, lens=85, res=(1400, 1400), samples=128, fstop=5.6, look="AgX - Punchy", backdrop=(0.11, 0.115, 0.125), rim=True):
    import bpy, bmesh
    from mathutils import Vector
    sc = bpy.context.scene
    prof = [(-12, 0), (4.0, 0)] + [(4.0 + math.sin(math.radians(90 * i / 16)) * 2.2, 2.2 - math.cos(math.radians(90 * i / 16)) * 2.2)
                                    for i in range(1, 17)] + [(6.2, 10)]
    me = bpy.data.meshes.new("cyc"); bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (-14, 14)]
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.to_mesh(me); bm.free()
    cyc = bpy.data.objects.new("cyc", me); bpy.context.collection.objects.link(cyc)
    fm = bpy.data.materials.new("floor"); fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (*backdrop, 1); fb.inputs["Roughness"].default_value = 0.42
    fb.inputs["Coat Weight"].default_value = 0.25; fb.inputs["Coat Roughness"].default_value = 0.2
    cyc.data.materials.append(fm)
    for p in cyc.data.polygons:
        p.use_smooth = True
    tgt = Vector(target)

    def area(loc, energy, sx, sy, col=(1, 1, 1), aim=None):
        L = bpy.data.lights.new("L", "AREA"); L.energy = energy; L.color = col; L.shape = "RECTANGLE"; L.size = sx; L.size_y = sy
        o = bpy.data.objects.new("L", L); bpy.context.collection.objects.link(o); o.location = loc
        o.rotation_euler = ((Vector(aim) if aim else tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
        return o
    area((2.0, -2.2, 3.2), 950, 2.4, 1.6, (1.0, 0.97, 0.93))       # key softbox, front-right high
    area((-3.0, -1.8, 1.2), 160, 3.0, 2.4, (0.85, 0.9, 1.0))        # soft fill
    if rim:
        area((-1.2, 3.2, 2.0), 1300, 0.35, 3.0, (0.55, 0.8, 1.0))   # cool rim strip (left back, grazing)
        area((1.3, 3.1, 1.8), 1000, 0.35, 3.0, (1.0, 0.72, 0.45))   # warm rim strip (right back, grazing; not onto tyre walls)
    area((0, -0.2, 3.6), 260, 4.0, 0.6)                              # top strip: long highlight lines on the paint
    area((0, 3.5, 1.2), 140, 5.0, 2.0, (0.6, 0.7, 0.9), aim=(0, 6, 1.0))   # backdrop glow behind the subject
    w = bpy.data.worlds.new("w"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.013, 0.016, 1)
    cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); bpy.context.collection.objects.link(cam)
    cam.location = cam_loc; cam_d.lens = lens
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (tgt - cam.location).length; cam_d.dof.aperture_fstop = fstop
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = look
    sc.render.film_transparent = False
    return cam


class Model:
    """Family geometry + paint classes + decal UVs, posable for rendering."""

    def __init__(self, family, clear=0.30, scale=1.0):
        self.family = family
        STYLE.clear(); STYLE.update(FAMILY_STYLES.get(family, {}))
        self.parts, self.joints, ex = F.make(family, scale, clear)
        self.parts = F.with_armor(self.parts, ex.get("armor", {}))
        shell = importlib.import_module(F.FAMILIES[family]["shell"])
        self.wheels = [(p, x0 * scale, x1 * scale, y * scale, z * scale, r * scale) for p, x0, x1, y, z, r in shell.WHEELS]
        self.zones = [(p, m) + tuple(v * scale for v in b) for p, m, *b in shell.ZONES]
        self.data = {}
        rules = decal_rules(family)
        for n, m in self.parts.items():
            v, t = tri_data(m)
            fn = face_normals(v, t)
            self.data[n] = dict(v=v, t=t, fn=fn, cls=classify(n, v, t, self.wheels, self.zones, self.joints),
                                uvs=build_uvs(n, v, t, fn, rules, self.wheels),
                                stripe_ok=1.0 if n.split("_")[0] in ("torso", "thigh", "shin") else 0.0)

    def objects(self, angles, rot, mats):
        """Create Blender objects for a pose (angles dict) with world matrix rot; returns objects."""
        import bpy
        P = S.pose(self.parts, self.joints, F.clamp_pose(self.joints, angles) if angles else {})
        objs = []
        for n, m in P.items():
            d = self.data[n]
            v, t = tri_data(m)
            assert len(t) == len(d["t"]), "pose changed the triangle count"
            me = bpy.data.meshes.new(n)
            me.from_pydata((v * U).tolist(), [], t.tolist())
            me.validate(clean_customdata=False)
            if len(me.polygons) != len(t):
                raise RuntimeError(f"{n}: mesh validate changed polygons")
            key = PART_MAT[n.split("_")[0]]
            me.materials.append(mats[key])
            for k in MATS[1:]:
                me.materials.append(mats[k] if k in mats else mats["FRAME"])
            me.polygons.foreach_set("material_index", d["cls"].tolist())
            me.polygons.foreach_set("use_smooth", [True] * len(t))
            me.set_sharp_from_angle(angle=math.radians(30))
            a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", d["v"].ravel().tolist())
            a = me.attributes.new("rnorm", "FLOAT_VECTOR", "FACE"); a.data.foreach_set("vector", d["fn"].ravel().tolist())
            a = me.attributes.new("stripe_ok", "FLOAT", "FACE"); a.data.foreach_set("value", [d["stripe_ok"]] * len(t))
            isbody = 0.0 if n.split("_")[0] in ("head", "wheel") else 1.0
            a = me.attributes.new("body", "FLOAT", "FACE"); a.data.foreach_set("value", [isbody] * len(t))
            for uvname in ("uv_door", "uv_bed", "uv_tail", "uv_tyre"):
                uv = d["uvs"].get(uvname)
                lay = me.uv_layers.new(name=uvname)
                if uv is None:
                    uv = np.full((len(t) * 3, 2), -5.0) if uvname != "uv_tyre" else np.tile([0.5, 0.003], (len(t) * 3, 1))
                # loops follow polygon order: polygon i has loops 3i..3i+2 in from_pydata order
                lay.data.foreach_set("uv", uv.ravel().tolist())
            o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
            o.matrix_world = rot
            if not n.startswith("wheel"):            # weighted normals bent the flat tyre sidewalls toward the key light
                wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True; wn.weight = 100
            objs.append(o)
        return objs


def place(objs, center_xy=True):
    """Drop the posed model on the floor (z=0) and centre it at the origin; returns (height, span, bbox)."""
    import bpy
    bpy.context.view_layer.update()
    W = np.array([tuple(o.matrix_world @ vv.co) for o in objs for vv in list(o.data.vertices)[::5]])
    lo, hi = W.min(0), W.max(0)
    for o in objs:
        o.location.z -= lo[2]
        if center_xy:
            o.location.x -= (lo[0] + hi[0]) / 2; o.location.y -= (lo[1] + hi[1]) / 2
    return hi[2] - lo[2], max(hi[0] - lo[0], hi[1] - lo[1]), hi - lo


def shot(model, angles, out, standing=True, tilt=None, yaw=-25.0, cam=(0.6, -2.4, 0.42, 0.48), lens=85, res=(1400, 1400),
         spp=128, scheme="orange", fstop=5.6, decal_dir=None, rim=True, look="AgX - Punchy"):
    """cam = (dx, dy, dz, target_z) as multiples of the model height (standing) or its span (vehicle)."""
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import decals as D
    dd = decal_dir or os.path.join(HERE, "out", "decals")
    files = D.make_all(dd, model.family)
    imgs = {("uv_" + k): bpy.data.images.load(p) for k, p in files.items()}
    for im in imgs.values():
        im.colorspace_settings.name = "sRGB"
    EYE_ON[0] = bool(standing or angles.get("head", 0) > 90)
    mats = materials(scheme, imgs)
    t = 90.0 if standing else 0.0
    if tilt is not None:
        t = tilt
    rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(t), 4, "X")
    objs = model.objects(angles, rot, mats)
    h, span, ext = place(objs)
    ref = h if standing else span
    camv = (ref * cam[0], ref * cam[1], ref * cam[2])
    studio((0, 0, ref * cam[3]), camv, lens=lens, res=res, samples=spp, fstop=fstop, rim=rim, look=look)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    return out


HERO = {"head": 180, "sh_L": 0, "el_L": -60, "sh_R": 25, "el_R": -15, "hip_L": 0, "hip_R": 16, "kn_R": 22}

# ------------------------------------------------------------------ extra shots: terrain, steps, animation
def terrain(cam_loc, target, lens=60, res=(1400, 980), samples=128, fstop=4.0, sun_dir=(-0.55, 0.65, 0.42)):
    """Outdoor off-road set: displaced dirt ground, scattered rocks, low warm sun + sky, DOF (sells 'real truck')."""
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.object
    mod = g.modifiers.new("sub", "SUBSURF"); mod.subdivision_type = "SIMPLE"; mod.levels = 7; mod.render_levels = 7
    tex = bpy.data.textures.new("dirt", "CLOUDS"); tex.noise_scale = 0.12; tex.noise_depth = 5
    dm = g.modifiers.new("disp", "DISPLACE"); dm.texture = tex; dm.strength = 0.018; dm.mid_level = 0.5
    m = bpy.data.materials.new("dirt"); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.07, 0.045, 0.028, 1); ramp.color_ramp.elements[1].color = (0.24, 0.16, 0.10, 1)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 40; n2.inputs["Detail"].default_value = 10
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    g.data.materials.append(m)
    rng = np.random.default_rng(7)
    rm = bpy.data.materials.new("rock"); rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = (0.09, 0.075, 0.06, 1); rb.inputs["Roughness"].default_value = 0.9
    _noise_bump(rm.node_tree, rb, 30.0, 0.8)
    for k in range(60):
        ang = rng.uniform(0, 2 * math.pi); r = rng.uniform(1.25, 6.0)
        x, y = r * math.cos(ang), r * math.sin(ang) + 0.8
        s = rng.uniform(0.012, 0.05) if k > 10 else rng.uniform(0.08, 0.22)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=s, location=(x, y, s * 0.25))
        o = bpy.context.object; o.scale = (1, rng.uniform(0.6, 1.2), rng.uniform(0.4, 0.8))
        t2 = bpy.data.textures.new("r", "VORONOI"); t2.noise_scale = 0.15
        d2 = o.modifiers.new("d", "DISPLACE"); d2.texture = t2; d2.strength = s * 0.6
        o.data.materials.append(rm)
        for p in o.data.polygons:
            p.use_smooth = True
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.collection.objects.link(sun)
    sun.data.energy = 2.6; sun.data.color = (1.0, 0.80, 0.58); sun.data.angle = math.radians(3.0)
    sun.rotation_euler = Vector(sun_dir).to_track_quat("Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w
    sky = w.node_tree.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
        sky.sun_elevation = math.radians(14); sky.sun_rotation = math.radians(130); sky.altitude = 200
    except Exception:
        pass
    bg = w.node_tree.nodes["Background"]; w.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.22
    cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); bpy.context.collection.objects.link(cam)
    cam.location = cam_loc; cam_d.lens = lens
    tgt = Vector(target)
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (tgt - cam.location).length; cam_d.dof.aperture_fstop = fstop
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -1.3


def _setup(model, scheme, eye=None):
    import bpy
    if eye is not None:
        EYE_ON[0] = eye
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import decals as D
    files = D.make_all(os.path.join(HERE, "out", "decals"), model.family)
    imgs = {("uv_" + k): bpy.data.images.load(p) for k, p in files.items()}
    LAST_IMGS.clear(); LAST_IMGS.update(imgs)
    return materials(scheme, imgs)


LAST_IMGS = {}


def terrain_shot(model, out, angles=None, standing=False, yaw=230, cam=(1.0, -1.6, 0.30, 0.10), res=(1400, 980), spp=128, scheme="orange"):
    import bpy
    from mathutils import Matrix
    EYE_ON[0] = bool(standing)
    mats = _setup(model, scheme)
    rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90 if standing else 0), 4, "X")
    objs = model.objects(angles or {}, rot, mats)
    h, span, _ = place(objs)
    ref = h if standing else span
    for o in objs:
        o.location.z += 0.012                      # sit on the displaced dirt
    terrain((ref * cam[0], ref * cam[1], ref * cam[2]), (0, 0, ref * cam[3]), res=res, samples=spp)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    return out


STEPS = [("1_truck", {}, 0.0, "Truck mode", []),
         ("2_tilt", {"head": 70}, 60.0, "Tip it up, swing the head out", ["head"]),
         ("3_head", {"head": 180}, 90.0, "Head clicks up", ["head"]),
         ("4_arms", {"head": 180, "el_L": -60, "el_R": -60, "sh_L": 20, "sh_R": 20}, 90.0, "Swing + bend the arms", ["fore_L", "fore_R", "upper_L", "upper_R"]),
         ("5_pose", HERO, 90.0, "Step the legs: robot mode", ["thigh_R", "shin_R"])]


def steps_sheet(model, out_dir, name, res=700, spp=48, scheme="orange"):
    import bpy
    from PIL import Image, ImageDraw, ImageFont
    from mathutils import Matrix
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    files, marks = [], []
    for key, ang, tilt, cap, moving in STEPS:
        mats = _setup(model, scheme, eye=ang.get("head", 0) > 90)
        hl = materials("orange", LAST_IMGS)["PAINT"] if moving else None
        rot = Matrix.Rotation(math.radians(-30), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        objs = model.objects(ang, rot, mats)
        for o in objs:
            if o.name.split(".")[0] in moving and hl is not None:
                o.data.materials[0] = hl
        h, span, _ = place(objs)
        ref = 1.65                                       # fixed framing (robot height ~1.65 units) for every step
        if tilt < 1:                                     # truck: frame the vehicle itself (bigger in its panel)
            studio((0, 0, span * 0.10), (span * 1.15, -span * 1.75, span * 0.75), lens=70, res=(res, res), samples=spp, fstop=8.0)
        else:
            studio((0, 0, ref * 0.42), (ref * 0.85, -ref * 2.55, ref * 0.55), lens=70, res=(res, res), samples=spp, fstop=8.0)
        sc_ = bpy.context.scene; bpy.context.view_layer.update()
        pts = []
        for o in objs:
            if o.name.split(".")[0] in moving:
                vs = [o.matrix_world @ v.co for v in list(o.data.vertices)[::25]]
                c_ = sum(vs, Vector()) / len(vs)
                p2 = world_to_camera_view(sc_, sc_.camera, c_)
                pts.append((p2.x * res, (1 - p2.y) * res))
        marks.append(pts)
        f = os.path.join(out_dir, f"{name}_step_{key}.png")
        bpy.context.scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append((f, cap))
    ims = [Image.open(f).convert("RGB") for f, _ in files]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * len(ims), h + h // 7), (18, 19, 22))
    font = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", w // 13)
    f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", w // 21) if os.path.exists("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf") else font
    d = ImageDraw.Draw(sheet)
    for i, (im, (_, cap)) in enumerate(zip(ims, files)):
        di = ImageDraw.Draw(im)
        for (px, py) in marks[i][:2]:                       # curved motion arrow around each moving part
            R_ = w * 0.11
            box_ = [px - R_, py - R_, px + R_, py + R_]
            di.arc(box_, 200, 330, fill=(255, 120, 20), width=max(4, w // 110))
            a_ = math.radians(330)
            tx, ty = px + R_ * math.cos(a_), py + R_ * math.sin(a_)
            tang = (-math.sin(a_), math.cos(a_))
            L_ = w * 0.035
            di.polygon([(tx + tang[0] * L_, ty + tang[1] * L_), (tx - tang[1] * L_ * 0.6 - tang[0] * L_ * 0.3, ty + tang[0] * L_ * 0.6 - tang[1] * L_ * 0.3),
                        (tx + tang[1] * L_ * 0.6 - tang[0] * L_ * 0.3, ty - tang[0] * L_ * 0.6 - tang[1] * L_ * 0.3)], fill=(255, 120, 20))
        sheet.paste(im, (i * w, 0))
        r = w // 15
        d.ellipse([i * w + r // 2, r // 2, i * w + r // 2 + 2 * r, r // 2 + 2 * r], fill=(214, 74, 10))
        d.text((i * w + r // 2 + r, r // 2 + r), str(i + 1), fill=(255, 255, 255), font=font, anchor="mm")
        d.text((i * w + w // 2, h + h // 14), cap, fill=(236, 236, 236), font=f2, anchor="mm")
        if i < len(ims) - 1:
            d.polygon([((i + 1) * w - 14, h // 2 - 22), ((i + 1) * w + 14, h // 2), ((i + 1) * w - 14, h // 2 + 22)], fill=(214, 74, 10))
    p = os.path.join(out_dir, f"{name}_steps.jpg")
    sheet.save(p, quality=93)
    return p


def colors_sheet(model, out_dir, name, schemes=("sand", "orange", "green", "white", "blue"), res=600, spp=40):
    import bpy
    from PIL import Image, ImageDraw, ImageFont
    fs = []
    for sc in schemes:
        f = os.path.join(out_dir, f"{name}_color_{sc}.png")
        shot(model, HERO, f, True, yaw=-18, cam=(0.55, -2.7, 0.22, 0.5), res=(res, res), spp=spp, scheme=sc)
        fs.append((f, SCHEMES[sc]["name"]))
    ims = [Image.open(f).convert("RGB") for f, _ in fs]
    sheet = Image.new("RGB", (res * len(ims), res + res // 9), (18, 19, 22))
    font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", res // 16) if os.path.exists("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf") else ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for i, (im, (_, nm)) in enumerate(zip(ims, fs)):
        sheet.paste(im, (i * res, 0))
        d.text((i * res + res // 2, res + res // 18), nm, fill=(236, 236, 236), font=font, anchor="mm")
    p = os.path.join(out_dir, f"{name}_colors.jpg"); sheet.save(p, quality=92)
    return p


def _lerp(a, b, t):
    keys = set(a) | set(b)
    return {k: a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * t for k in keys}


def animation(model, out_dir, name, frames=72, res=540, spp=20, scheme="orange", fps=24):
    """Transformation film: tip up -> head flips out -> arms and legs pose; slow orbit. Writes MP4 + GIF."""
    import bpy, subprocess
    from mathutils import Matrix
    fdir = os.path.join(out_dir, "anim"); os.makedirs(fdir, exist_ok=True)
    ease = lambda t: t * t * (3 - 2 * t)
    for i in range(frames):
        t = i / (frames - 1)
        if t < 0.3:
            tilt, ang = 90 * ease(t / 0.3), {}
        elif t < 0.6:
            tilt, ang = 90, {"head": 180 * ease((t - 0.3) / 0.3)}
        elif t < 0.9:
            tilt, ang = 90, _lerp({"head": 180}, HERO, ease((t - 0.6) / 0.3))
        else:
            tilt, ang = 90, HERO
        ang = {k: int(round(v)) for k, v in ang.items()}
        mats = _setup(model, scheme, eye=ang.get("head", 0) > 90)
        yaw = -60 + 40 * t
        rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        objs = model.objects(ang, rot, mats)
        place(objs)
        ref = 1.62
        studio((0, 0, ref * 0.42), (ref * 0.85, -ref * 2.55, ref * 0.5), lens=70, res=(res, res), samples=spp, fstop=8.0)
        bpy.context.scene.render.filepath = os.path.join(fdir, f"f{i:03d}.png")
        bpy.ops.render.render(write_still=True)
    mp4 = os.path.join(out_dir, f"{name}_transform.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(fdir, "f%03d.png"),
                    "-vf", "tpad=stop_mode=clone:stop_duration=1.5", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", mp4], check=True)
    gif = os.path.join(out_dir, f"{name}_transform.gif")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf",
                    "fps=15,scale=420:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", gif], check=True)
    return mp4, gif


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("family"); ap.add_argument("--name", required=True)
    ap.add_argument("--res", type=int, default=1100); ap.add_argument("--spp", type=int, default=96)
    ap.add_argument("--scheme", default="sand"); ap.add_argument("--only", default="robot,vehicle")
    a = ap.parse_args()
    if "rear" in a.only:
        pass
    out = os.path.join(HERE, "out", "pro", a.name); os.makedirs(out, exist_ok=True)
    M_ = Model(a.family)
    _sh = importlib.import_module(F.FAMILIES[a.family]["shell"])
    HERO = dict(getattr(_sh, "HERO", HERO))                     # family hero pose
    RYAW = getattr(_sh, "ROBOT_YAW", -18)
    VCAM = getattr(_sh, "VEHICLE_CAM", (1.0, -1.75, 0.42, 0.07))                       # robot front = -Z families face the camera at +180
    for k in a.only.split(","):
        if k == "robot":
            print(shot(M_, HERO, os.path.join(out, f"{a.name}_robot.png"), True, yaw=RYAW, cam=(0.55, -2.7, 0.22, 0.5), lens=85,
                       res=(a.res, a.res), spp=a.spp, scheme=a.scheme))
        if k == "vehicle":
            print(shot(M_, {}, os.path.join(out, f"{a.name}_vehicle.png"), False, yaw=232, cam=VCAM, lens=70,
                       res=(a.res, int(a.res * 0.7)), spp=a.spp, scheme=a.scheme))
        if k == "terrain":
            print(terrain_shot(M_, os.path.join(out, f"{a.name}_terrain.png"), res=(a.res, int(a.res * 0.7)), spp=a.spp, scheme=a.scheme))
        if k == "steps":
            print(steps_sheet(M_, out, a.name, res=max(500, a.res // 2), spp=max(24, a.spp // 2), scheme=a.scheme))
        if k == "anim":
            print(animation(M_, out, a.name, scheme=a.scheme))
        if k == "colors":
            print(colors_sheet(M_, out, a.name))
        if k == "rear":
            print(shot(M_, {}, os.path.join(out, f"{a.name}_rear.png"), False, yaw=58, cam=VCAM, lens=70,
                       res=(a.res, int(a.res * 0.7)), spp=a.spp, scheme=a.scheme))
