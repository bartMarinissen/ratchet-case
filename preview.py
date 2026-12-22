"""Render negative.stl to negative_preview.png (plan + iso). Run after layout.py."""
from pathlib import Path
from typing import cast
HERE = Path(__file__).parent
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import trimesh
m = trimesh.load_mesh(HERE / "negative.stl")
tri = m.triangles
n = m.face_normals
light = np.array([0.3,-0.5,0.8]); light/=np.linalg.norm(light)
shade = 0.35+0.65*np.clip(n@light,0,1)
col = np.c_[0.25*shade,0.5*shade,0.85*shade,np.ones_like(shade)]
fig = plt.figure(figsize=(12,9),dpi=130)
for i,(elev,azim,title) in enumerate([(90,-90,"Top (plan)"),(35,-60,"Iso")]):
    ax = cast(Axes3D, fig.add_axes((0,0.5-0.5*i,1,0.5),projection="3d"))
    ax.add_collection3d(Poly3DCollection(tri,facecolors=col,edgecolor="none"))
    lo,hi=m.bounds
    ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1]);ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi-lo, zoom=1.0); ax.set_proj_type("ortho")
    ax.view_init(elev=elev,azim=azim);ax.set_axis_off();ax.set_title(title)
plt.savefig(HERE / "negative_preview.png")
