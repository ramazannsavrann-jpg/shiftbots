import sys, os, math
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from kit import reset, mat, studio

reset()
S = 0.01
STL = "/home/claude/shiftbots/models/bases/stl"
mode = os.environ.get("MODE", "textures")

def painted(name, c1, c2, rough, scale=120, metal=0.0):
    m = mat(name, c1, metal, rough, vary=0.15)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (*c2, 1)
    ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(geo.outputs["Pointiness"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m

MATS = [mat("gun", (0.05, 0.052, 0.058), 0.0, 0.45, vary=0.15),
        mat("olive", (0.07, 0.08, 0.04), 0.0, 0.55, vary=0.15),
        mat("rust", (0.16, 0.055, 0.02), 0.0, 0.7, vary=0.15),
        mat("steel", (0.5, 0.51, 0.53), 1.0, 0.38, vary=0.15)]
RIM = mat("rim", (0.015, 0.015, 0.017), 0.0, 0.5, vary=0.05)

def place(fn, x, y, m):
    bpy.ops.wm.stl_import(filepath=fn)
    o = bpy.context.object; o.scale = (S, S, S); o.location = (x, y, 0)
    o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    return o

tex = ["tread", "grating", "hexmesh", "riveted", "fan", "hazard", "plates", "pipes"]
if mode == "textures":
    for i, t in enumerate(tex):
        x = (i % 4 - 1.5) * 0.42; y = (i // 4 - 0.5) * 0.42
        place(f"{STL}/base_32mm_{t}.stl", x, y, MATS[i % 4])
    studio((0, 0, 0.0), (1.1, -2.6, 2.7), lens=85, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.05, 0.052, 0.058), key=0.35)
    out = "/home/claude/shiftbots/renders/bases_textures.png"
else:
    x = -0.88
    for d, t, m in ((25, "grating", MATS[0]), (32, "fan", MATS[3]), (40, "hazard", MATS[1]), (50, "plates", MATS[2])):
        x += d * S / 2 + 0.06
        place(f"{STL}/base_{d}mm_{t}.stl", x, 0, m); x += d * S / 2
    studio((0, 0, 0.0), (0.9, -3.3, 1.9), lens=85, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.05, 0.052, 0.058), key=0.35)
    out = "/home/claude/shiftbots/renders/bases_sizes.png"
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True); print("saved", out)
