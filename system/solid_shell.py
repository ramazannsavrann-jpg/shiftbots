"""Robust solidify for AI meshes that are thin closed sheets with openings (TRELLIS). usage: R=10 python3 system/solid_shell.py in.glb out.stl HEIGHT PITCH
Voxel shell + core = erode(fill(dilate(shell,R)),R+2) -> one watertight body."""
import trimesh, numpy as np, sys
from scipy import ndimage
from skimage import measure
src, out, H, P = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
m = trimesh.load(src, force="mesh", process=False)
m = trimesh.Trimesh(m.vertices, m.faces, process=True)
m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1,0,0]))
m.apply_scale(H / m.extents[2]); m.apply_translation(-m.bounds[0])
pts, _ = trimesh.sample.sample_surface_even(m, int(m.area / (P*P*0.15)))
pad = 5
idx = np.floor(np.vstack([pts, m.vertices]) / P).astype(int) + pad
g = np.zeros(idx.max(0) + pad + 1, bool); g[tuple(idx.T)] = True
g = ndimage.binary_closing(g, iterations=1)
for k in range(pad, pad+6):
    print(k, g[:,:,k].sum(), ndimage.binary_fill_holes(g[:,:,k]).sum())
# seal the bottom: fill each of the lowest slices in 2D
z0 = pad
for k in range(z0, z0 + int(1.5/P)):
    g[:,:,k] = ndimage.binary_fill_holes(g[:,:,k])
import os
R=int(os.environ.get("R",6))
st=ndimage.generate_binary_structure(3,1)
big=ndimage.binary_fill_holes(ndimage.binary_dilation(g,st,iterations=R))
core=ndimage.binary_erosion(big,st,iterations=R+2)
print("core", core.sum(), flush=True)
f3 = ndimage.binary_fill_holes(g | core)
print("before", g.sum(), "after", f3.sum())
lab, n = ndimage.label(f3); sz = ndimage.sum(f3, lab, range(1, n+1)); keep = lab == np.argmax(sz) + 1
v, f, _, _ = measure.marching_cubes(np.pad(keep, 1).astype(np.float32), 0.5)
t = trimesh.Trimesh((v - 1 - pad) * P, f[:, ::-1]); t.fix_normals()
trimesh.smoothing.filter_taubin(t, iterations=8)
t.apply_translation([0, 0, -t.bounds[0][2]])
print("wt", t.is_watertight, "vol", round(t.volume/1000,1), "bodies", len(t.split(only_watertight=False)), "tris", len(t.faces), t.extents.round(1))
t.export(out)
