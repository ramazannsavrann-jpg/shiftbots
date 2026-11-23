import sys, os, math, glob
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from kit import reset, mat, studio
reset(); S = 0.01; D = "/home/claude/shiftbots/models/gridfinity/stl_pack"
cols = [mat("pla_black", (0.03, 0.03, 0.035), 0.0, 0.45), mat("pla_orange", (0.9, 0.3, 0.02), 0.0, 0.4),
        mat("pla_grey", (0.35, 0.36, 0.38), 0.0, 0.45), mat("pla_teal", (0.02, 0.35, 0.38), 0.0, 0.4)]
# 6x5 grid baseplate look: place items on a 42 mm grid
layout = [("bin_3x2x3u", 0, 0), ("bin_2x2x6u", 3, 0), ("bin_1x1x6u", 5, 0), ("bin_2x1x3u", 5, 1) if False else ("bin_1x1x3u", 5, 1),
          ("holder_AA_2x1", 0, 2), ("holder_hexbits_2x1", 2, 2), ("holder_screwdrivers_2x1", 4, 2),
          ("bin_3x1x3u", 0, 3), ("holder_sdcards_1x1", 3, 3), ("holder_microsd_1x1", 4, 3), ("holder_18650_2x1", 0, 4) if False else ("holder_AAA_2x1", 3, 4), ("bin_2x1x6u", 0, 4), ("holder_18650_2x1", 5, 3) if False else ("bin_1x1x3u", 5, 3)]
import trimesh
for k, (n, gx, gy) in enumerate(layout):
    f = f"{D}/{n}.stl"; t = trimesh.load(f); w, d = t.extents[0], t.extents[1]
    bpy.ops.wm.stl_import(filepath=f); o = bpy.context.object; o.scale = (S, S, S)
    nx, ny = round((w + 0.5) / 42), round((d + 0.5) / 42)
    o.location = ((gx + nx / 2 - 3) * 0.42, (gy + ny / 2 - 2.5) * 0.42, 0)
    o.data.materials.append(cols[k % 4]); bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
# baseplate
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.025)); b = bpy.context.object; b.scale = (2.52, 2.1, 0.05)
b.data.materials.append(mat("plate", (0.12, 0.12, 0.13), 0.0, 0.5))
studio((0, 0, 0.1), (1.2, -3.0, 2.9), lens=55, res=(int(os.environ.get("RES", 1000)),) * 2, samples=int(os.environ.get("SPP", 48)), floor=(0.6, 0.6, 0.62), key=0.5)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/gridfinity_pack.png"; bpy.ops.render.render(write_still=True); print("saved")
