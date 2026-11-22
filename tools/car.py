import sys, math
sys.path.insert(0, "/home/claude/shiftbots-repo/tools")
import bpy
from lib import *

reset()
P = palette()
PA, OR, GU, CH, DK, GL = P["PAINT"], P["ORANGE"], P["GUN"], P["CHROME"], P["DARK"], P["GLASS"]
W = 0.44
# lower body (side profile y,z), front at -y
body = prism([(-0.47, 0.075), (0.46, 0.075), (0.475, 0.2), (0.44, 0.275), (-0.08, 0.29),
              (-0.43, 0.265), (-0.475, 0.215), (-0.48, 0.12)], W, (0, 0, 0), PA, 0.012, name="body")
for y in (-0.29, 0.29):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.118, depth=0.6, location=(0, y, 0.1), rotation=(0, math.radians(90), 0))
    cc = bpy.context.object; cc.hide_render = True; cc.display_type = "WIRE"
    m = body.modifiers.new("arch", "BOOLEAN"); m.object = cc; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0)
    # flared arch trims
    for sx in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.128, depth=0.03, location=(sx * (W / 2 + 0.008), y, 0.1),
                                            rotation=(0, math.radians(90), 0))
        f = bpy.context.object; f.data.materials.append(DK)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.112, depth=0.05, location=(sx * (W / 2 + 0.008), y, 0.1),
                                            rotation=(0, math.radians(90), 0))
        h = bpy.context.object; h.hide_render = True
        mm = f.modifiers.new("b", "BOOLEAN"); mm.object = h; mm.operation = "DIFFERENCE"
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (W / 2 + 0.008), y, 0.1 - 0.1))
        h2 = bpy.context.object; h2.scale = (0.1, 0.4, 0.2); h2.hide_render = True
        m2 = f.modifiers.new("b2", "BOOLEAN"); m2.object = h2; m2.operation = "DIFFERENCE"
# door panel lines
for sx in (1, -1):
    cut(body, (0.02, 0.004, 0.25), (sx * W / 2, -0.12, 0.2))
    cut(body, (0.02, 0.004, 0.25), (sx * W / 2, 0.15, 0.2))
    cut(body, (0.02, 0.5, 0.004), (sx * W / 2, 0.0, 0.16))
    box((0.006, 0.05, 0.01), (sx * (W / 2 + 0.002), 0.0, 0.235), CH, 0.002)
# hood line + stripes
cut(body, (0.004, 0.25, 0.1), (0.07, -0.33, 0.28))
cut(body, (0.004, 0.25, 0.1), (-0.07, -0.33, 0.28))
for sx in (1, -1):
    box((0.03, 0.34, 0.004), (sx * 0.075, -0.255, 0.2795), OR, 0.001, rot=(4.1, 0, 0))
# cabin
cab = prism([(-0.13, 0.28), (0.3, 0.275), (0.285, 0.46), (0.0, 0.47), (-0.09, 0.44)], 0.39, (0, 0, 0), PA, 0.012, name="cab")
prism([(-0.142, 0.295), (-0.102, 0.445), (-0.088, 0.445), (-0.128, 0.295)], 0.35, (0, 0, 0), GL, 0.003)  # windshield
prism([(-0.105, 0.3), (0.27, 0.3), (0.26, 0.44), (0.0, 0.45), (-0.07, 0.42)], 0.396, (0, 0, 0), GL, 0.004)
prism([(-0.11, 0.33), (0.27, 0.33), (0.26, 0.44), (0.0, 0.45), (-0.07, 0.43)], 0.392, (0, 0, 0.0), PA, 0.01)
for y in (0.06, 0.18):
    box((0.4, 0.02, 0.13), (0, y, 0.385), PA, 0.004)
box((0.37, 0.27, 0.02), (0, 0.13, 0.475), PA, 0.008)
box((0.27, 0.05, 0.03), (0, -0.0, 0.49), DK, 0.006)
for x in (-0.09, -0.03, 0.03, 0.09):
    box((0.045, 0.02, 0.022), (x, -0.022, 0.49), P["LAMP"], 0.004)
# front: grille + lights (same parts as robot chest)
box((0.2, 0.03, 0.075), (0, -0.48, 0.18), DK, 0.004)
for i in range(5):
    box((0.18, 0.012, 0.006), (0, -0.493, 0.155 + i * 0.012), CH, 0.001)
for sx in (1, -1):
    box((0.085, 0.03, 0.04), (sx * 0.16, -0.478, 0.2), CH, 0.006)
    box((0.07, 0.03, 0.028), (sx * 0.16, -0.483, 0.2), P["LAMP"], 0.005)
    box((0.06, 0.03, 0.022), (sx * 0.16, 0.468, 0.21), P["TAIL"], 0.004)
    box((0.04, 0.05, 0.03), (sx * 0.215, -0.08, 0.4), DK, 0.005)          # mirrors
    for k in range(2):
        cyl(0.014, 0.2, (sx * (0.15 + k * 0.035), 0.33, 0.37), CH, (0, 0, 0), 24, 0.002)
        cyl(0.017, 0.012, (sx * (0.15 + k * 0.035), 0.33, 0.476), DK, (0, 0, 0), 24, 0.001)
box((0.46, 0.06, 0.05), (0, -0.475, 0.1), OR, 0.008)
box((0.3, 0.08, 0.02), (0, -0.44, 0.07), GU, 0.004)
box((0.46, 0.06, 0.05), (0, 0.47, 0.1), GU, 0.008)
box((0.42, 0.24, 0.015), (0, 0.33, 0.29), DK, 0.004)
# wheels
for y in (-0.29, 0.29):
    for sx in (1, -1):
        wheel((sx * 0.235, y, 0.1), 0.1, 0.075, P, "x", 5, sx)

studio((0, 0, 0.22), (1.55, -1.95, 0.9), lens=60, res=int(__import__("os").environ.get("RES","1100")), samples=int(__import__("os").environ.get("SPP","128")))
bpy.context.scene.render.filepath = f"/home/claude/shiftbots-repo/renders/car_{__import__('os').environ.get('SCHEME','blue')}.png"
bpy.ops.render.render(write_still=True)
print("saved")
