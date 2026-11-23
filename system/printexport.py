"""Union a Blender object hierarchy into one watertight printable STL (mm) and report checks."""
import bpy, numpy as np, manifold3d as m3, trimesh

def descendants(o):
    out = []
    for c in o.children:
        out.append(c); out += descendants(c)
    return out

def to_manifold(obj, dg, scale=100.0):
    ev = obj.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    v = np.array([obj.matrix_world @ vv.co for vv in me.vertices], dtype=np.float32) * scale
    f = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.uint32)
    ev.to_mesh_clear()
    mesh = m3.Mesh(v, f); mesh.merge()
    return m3.Manifold(mesh)

def export_root(root, path, scale=100.0):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    solid = None; split_parts = []
    for o in descendants(root):
        if o.type != "MESH" or o.hide_render: continue
        mf = to_manifold(o, dg, scale)
        pieces = [c for c in mf.decompose() if c.volume() > 1.0]
        if len(pieces) > 1: split_parts.append((o.name, len(pieces)))
        if mf.status() != m3.Error.NoError or mf.volume() <= 0: continue
        solid = mf if solid is None else solid + mf
    comps = sorted(solid.decompose(), key=lambda m: -m.volume())
    solid = comps[0]; bb = solid.bounding_box()
    solid = solid.translate((0, 0, -bb[2]))
    me = solid.to_mesh()
    tm = trimesh.Trimesh(me.vert_properties[:, :3], me.tri_verts, process=False)
    tm.export(path)
    n = tm.face_normals; c = tm.triangles_center
    down = (n[:, 2] < -0.71) & (c[:, 2] > 0.3)
    return dict(split_parts=split_parts, size_mm=[round(float(x), 1) for x in tm.extents], manifold_ok=solid.status() == m3.Error.NoError,
                components_dropped=[round(c.volume(), 1) for c in comps[1:]], volume_cm3=round(solid.volume() / 1000, 2),
                overhang_area_mm2=round(float(tm.area_faces[down].sum()), 1))
