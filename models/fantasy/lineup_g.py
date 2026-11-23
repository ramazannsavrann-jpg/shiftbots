import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy")
import bpy
import graveyard as G
from pieces import mm
from kit import studio
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
G.crypt(0, 45, 0); G.iron_fence(-52, 30, 0); G.iron_fence(52, 30, 0); G.dead_tree(-48, -2, 0)
G.stone_round(-18, 5, 8); G.stone_cross(5, 4, -6); G.stone_round(26, 6, -12); G.obelisk(52, 0, 0)
G.stone_slanted(-20, -30, 10); G.coffin(8, -30, 70); G.bone_pile(36, -30, 0)
studio(mm(0, 8, 15), mm(170, -300, 230), lens=68, res=(int(os.environ.get("RES", 1000)),) * 2,
       samples=int(os.environ.get("SPP", 48)), floor=(0.07, 0.075, 0.07), key=0.42)
w = bpy.context.scene.world.node_tree.nodes.get("Background")
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/graveyard.png"
bpy.ops.render.render(write_still=True); print("saved")
