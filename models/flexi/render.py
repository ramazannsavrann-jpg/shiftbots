import sys, os, math
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from kit import reset, mat, studio

reset()
S = 0.01
D = "/home/claude/shiftbots/models/flexi/stl"
mode = os.environ.get("MODE", "hero")
NAME = os.environ.get("NAME", "flexi_gecko")
C1 = tuple(float(v) for v in os.environ.get("C1", "0.45,0.85,0.0").split(","))
C2 = tuple(float(v) for v in os.environ.get("C2", "0.0,0.18,0.7").split(","))
SPAN = float(os.environ.get("SPAN", 55))

def silk(name, c1, c2, axis=0, lo=None, hi=None):
    lo = -SPAN if lo is None else lo; hi = SPAN if hi is None else hi
    m = mat(name, c1, 0.0, 0.28, coat=0.4, vary=0.06)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c2, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs[axis], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    try:
        b.inputs["Sheen Weight"].default_value = 0.3
    except Exception:
        pass
    return m

def place(fn, x, y, rz, m):
    bpy.ops.wm.stl_import(filepath=fn)
    o = bpy.context.object; o.scale = (S, S, S); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(rz))
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    o.location = (x, y, o.dimensions.z / 2)
    o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    return o

res = int(os.environ.get("RES", 1000)); spp = int(os.environ.get("SPP", 48))
if mode == "hero":
    place(f"{D}/{NAME}.stl", 0.0, 0.05, 10, silk("g1", C1, C2))
    studio((0.0, 0.0, 0.0), (0.2, -1.55 * float(os.environ.get('ZOOM', 1)), 1.5 * float(os.environ.get('ZOOM', 1))), lens=60, res=(res, res), samples=spp, floor=(0.32, 0.33, 0.36), key=0.6)
    out = f"/home/claude/shiftbots/renders/{NAME}.png"
elif mode == "close":
    place(f"{D}/{NAME}.stl", 0.0, 0.05, 10, silk("g1", C1, C2))
    CX = float(os.environ.get("CX", 0.35))
    studio((CX, float(os.environ.get("CY", 0.0)), 0.0), tuple(float(v) for v in os.environ.get("CAM", f"{CX + 0.4},-0.75,0.6").split(",")), lens=72, res=(res, res), samples=spp, floor=(0.32, 0.33, 0.36), key=0.6)
    out = f"/home/claude/shiftbots/renders/{NAME}_close.png"
else:
    cols = [((0.95, 0.35, 0.02), (0.6, 0.02, 0.05)), ((0.75, 0.2, 0.9), (0.05, 0.25, 0.85)), ((1.0, 0.8, 0.1), (0.9, 0.2, 0.3))]
    for i, (c1, c2) in enumerate(cols):
        place(f"{D}/{NAME}.stl", 0.1 - i * 0.05, 0.62 - i * 0.62, 10, silk(f"c{i}", c1, c2))
    studio((0.0, -0.1, 0.0), (0.3, -2.6, 2.9), lens=60, res=(res, res), samples=spp, floor=(0.32, 0.33, 0.36), key=0.6)
    out = f"/home/claude/shiftbots/renders/{NAME}_colours.png"
bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPO", 0))
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True); print("saved", out)
