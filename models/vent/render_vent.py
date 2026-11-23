"""Render a Vent Buddy: on a car vent (hero), and the print plate (figure + both clips).
usage: CHAR=gecko COL=0.35,0.75,0.2 python3 render_vent.py  -> renders/ventbuddy_<char>_{hero,plate}.png"""
import bpy, os, sys, math
import numpy as np
sys.path.insert(0, "/home/claude/shiftbots/system")
from kit import reset, mat, studio
from mathutils import Matrix, Vector
CHAR = os.environ.get("CHAR", "gecko"); RES = int(os.environ.get("RES", 1000)); SPP = int(os.environ.get("SPP", 48))
COL = tuple(float(v) for v in os.environ.get("COL", "0.36,0.72,0.22").split(","))
D = "/home/claude/shiftbots/models/vent/stl"; S = 0.01
MODE = os.environ.get("MODE", "hero")


def imp(fn, m, mw):
    bpy.ops.wm.stl_import(filepath=fn)
    o = bpy.context.object; o.matrix_world = mw @ Matrix.Scale(S, 4)
    o.data.materials.append(m); bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); return o


def box(size, loc, m, bevel=0.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    o.data.materials.append(m); return o


reset()
body = mat("body", COL, 0.0, 0.35, coat=0.3, vary=0.04)
clipm = mat("clip", (0.05, 0.05, 0.055), 0.0, 0.45)
if MODE == "hero":
    dash = mat("dash", (0.035, 0.036, 0.04), 0.0, 0.62, vary=0.03)
    chrome = mat("trim", (0.6, 0.6, 0.62), 1.0, 0.25)
    # vent: frame + 4 horizontal slats (2 mm thick, 15 mm deep) in a dark dashboard
    Z0 = 0.30
    box((1.1, 0.06, 0.62), (0, 0.33, Z0), dash)                              # back of the duct
    box((1.1, 0.30, 0.12), (0, 0.15, Z0 + 0.25), dash); box((1.1, 0.30, 0.12), (0, 0.15, Z0 - 0.25), dash)
    box((0.22, 0.30, 0.62), (-0.44, 0.15, Z0), dash); box((0.22, 0.30, 0.62), (0.44, 0.15, Z0), dash)
    box((1.6, 0.9, 0.04), (0, 0.45, Z0 - 0.32), dash)                       # dash shelf below
    for k, z in enumerate((-0.135, -0.045, 0.045, 0.135)):
        box((0.66, 0.15, 0.02), (0, 0.105, Z0 + z), dash, 0.004)
    box((0.66, 0.012, 0.012), (0, 0.0, Z0 + 0.19), chrome); box((0.66, 0.012, 0.012), (0, 0.0, Z0 - 0.19), chrome)
    # installed frame: figure print-frame (x,y,z) -> (x, Y=z, Z=y)  ; clip print (x,y,z) -> (X=z, Y=x, Z=y)
    Rf = Matrix.Rotation(math.radians(90), 4, "X")
    slat_z, slat_top = 0.045, 0.045 + 0.01
    # clip fork centre (Z_inst=0) sits on the slat centre; figure Z_inst=0 aligned to clip Z_inst=0
    T = Matrix.Translation((0.0, 0.0, Z0 + slat_z))
    imp(f"{D}/ventbuddy_{CHAR}.stl", body, T @ Rf)
    Rc = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    imp(f"{D}/ventclip_S.stl", clipm, T @ Matrix.Translation((0.02, 0, 0)) @ Rc)
    studio((0.0, 0.0, 0.33), (0.38, -1.05, 0.52), lens=70, res=(RES, RES), samples=SPP, floor=(0.05, 0.05, 0.055), key=0.8)
else:
    imp(f"{D}/ventbuddy_{CHAR}.stl", body, Matrix.Translation((-0.2, 0.0, 0)))
    imp(f"{D}/ventclip_S.stl", clipm, Matrix.Translation((0.22, 0.13, 0)))
    imp(f"{D}/ventclip_L.stl", clipm, Matrix.Translation((0.22, -0.12, 0)))
    studio((0.0, 0.0, 0.0), (0.25, -0.95, 0.95), lens=55, res=(RES, RES), samples=SPP, floor=(0.32, 0.33, 0.36), key=0.6)
sc = bpy.context.scene
sc.render.filepath = f"/home/claude/shiftbots/renders/ventbuddy_{CHAR}_{MODE}.png"
bpy.ops.render.render(write_still=True); print("saved", MODE)
