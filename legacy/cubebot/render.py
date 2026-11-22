import sys, trimesh, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def render(meshes, out, elev=35, azim=-60, title=None):
    fig=plt.figure(figsize=(10,6),dpi=110); ax=fig.add_subplot(111,projection='3d')
    light=np.array([0.3,-0.5,0.8]); light/=np.linalg.norm(light)
    allv=[]
    for m,col in meshes:
        m=m.simplify_quadric_decimation(face_count=min(len(m.faces),40000)) if len(m.faces)>40000 else m
        sh=np.clip(m.face_normals@light,0,1)*0.6+0.4
        fc=np.array(col)[None,:]*sh[:,None]
        pc=Poly3DCollection(m.triangles,facecolors=np.clip(fc,0,1),linewidths=0)
        ax.add_collection3d(pc); allv.append(m.vertices)
    v=np.vstack(allv); c=(v.max(0)+v.min(0))/2; r=(v.max(0)-v.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev,azim); ax.set_axis_off()
    if title: ax.set_title(title)
    plt.tight_layout(); plt.savefig(out); plt.close()
