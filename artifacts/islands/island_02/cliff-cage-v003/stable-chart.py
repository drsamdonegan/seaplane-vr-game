"""Exact column angles eliminate float-noise inversions in the legacy radial mesh."""
from pathlib import Path
import numpy as np
H=Path(__file__).parent
def make(name,q):
    raw=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'].astype(float)
    sector=int(name.rsplit('_',1)[1]);indices=np.arange(145)+(sector-4)*144
    lo,hi=q['cage']['stable_angle_range_deg'];angle=np.radians(lo+(hi-lo)*indices/288);flat=np.repeat(angle,232)
    xy=raw[:33640,:2]*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=1)
    raw[:33640,:2]=(q['centre_xy_m']+np.c_[np.cos(flat),np.sin(flat)]*r[:,None])*[1,-1]
    return raw
