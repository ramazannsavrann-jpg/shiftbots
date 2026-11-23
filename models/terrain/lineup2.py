import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
import bpy
import pieces2 as P2
from pieces import mm
from kit import studio
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
P2.wall("straight", -60, 40, 0); P2.wall("door", 20, 40, 0); P2.corner_pillar(70, 40, 0)
P2.wall("window", 80, 0, 90)
P2.cargo_container(-55, -5, 8); P2.comms_tower(-5, 0, 0); P2.fuel_tank(35, -5, 0)
P2.bunker(-30, -55, -10)
studio(mm(5, 0, 18), mm(170, -300, 230), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2,
       samples=int(os.environ.get("SPP", 48)), floor=(0.06, 0.062, 0.068), key=0.6)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/terrain_vol2.png"
bpy.ops.render.render(write_still=True); print("saved")
