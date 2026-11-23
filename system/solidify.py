"""Make a SOLID watertight print mesh from an AI-generated (often open, multi-shell) surface mesh.
Inside test = generalized winding number (robust to holes), then marching cubes.
usage: python3 system/solidify.py in.(glb|obj|stl) out.stl HEIGHT_MM [PITCH_MM]"""
import sys, numpy as np, trimesh, igl
from skimage import measure
from scipy import ndimage

src, dst, H = sys.argv[1], sys.argv[2], float(sys.argv[3]); P = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
m = trimesh.load(src, force="mesh")
if src.endswith(".glb"):                       # glTF is Y-up -> Z-up
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
m.apply_scale(H / m.extents[2])
lo = m.bounds[0]; m.apply_translation([-(m.bounds[0][0] + m.bounds[1][0]) / 2, -(m.bounds[0][1] + m.bounds[1][1]) / 2, -lo[2]])
b0 = m.bounds[0] - 3 * P
vg = m.voxelized(P)                                   # surface voxels
surf = vg.matrix.copy()
off = np.round((vg.transform[:3, 3] - b0) / P).astype(int)
shape = tuple(np.array(surf.shape) + off + 4)
G = np.zeros(shape, bool); G[off[0]:off[0] + surf.shape[0], off[1]:off[1] + surf.shape[1], off[2]:off[2] + surf.shape[2]] = surf
DIL = int(__import__("os").environ.get("DIL", 2))
Gd = ndimage.binary_dilation(G, iterations=DIL)       # close small holes in the AI surface
inside = ndimage.binary_fill_holes(Gd)
inside = ndimage.binary_erosion(inside, iterations=DIL) | G
lab, n = ndimage.label(inside)
if n > 1:
    sizes = ndimage.sum(inside, lab, range(1, n + 1)); inside = lab == (1 + int(np.argmax(sizes)))
ER = int(__import__("os").environ.get("ERODE", 0))
if ER: inside = ndimage.binary_erosion(inside, iterations=ER)
print("filled frac", float(inside.mean()), flush=True)
inside[:, :, 0] = False
vol = ndimage.gaussian_filter(inside.astype(np.float32), 0.6)
verts, faces, _, _ = measure.marching_cubes(vol, 0.5, spacing=(P, P, P))
verts += b0
out = trimesh.Trimesh(verts, faces, process=True)
trimesh.repair.fix_normals(out)
# flat bottom: clip below the lowest 0.5 mm and cap
zmin = out.bounds[0][2]; out = out.slice_plane([0, 0, zmin + 0.5], [0, 0, 1], cap=True)
out.apply_translation([0, 0, -out.bounds[0][2]])
out.export(dst)
print("REPORT", {"watertight": bool(out.is_watertight), "tris": len(out.faces), "size_mm": [round(float(x), 1) for x in out.extents],
                 "volume_cm3": round(float(out.volume) / 1000, 1), "bodies": len(out.split(only_watertight=False))})
