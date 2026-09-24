"""Reconstruct inherited pre43 wall backing; cap interiors intentionally unavailable."""
from pathlib import Path
import numpy as np
H=Path(__file__).parent
def for_source47(name,d):
 old=np.load(H.with_name('cliff-cage-v043')/(name+'.npz'));original=old['refinement42_backing_vertices'];out=np.full(d['blender_vertices_m'].shape,np.nan,float);out[:len(original)]=original;ids=d['remesh45_new_vertices'];parents=d['remesh45_vertex_source_faces'];weights=d['remesh45_vertex_source_barycentric'];out[ids]=np.einsum('ij,ijk->ik',weights,original[old['triangles'][parents]]);out[ids,1:]=d['blender_vertices_m'][ids,1:];return out
