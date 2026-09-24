"""Locate the largest atlas transition relative to actual source solid surfaces."""
from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');first=runpy.run_path(str(R/'scripts/game/prepare_new_island_cliff_contacts.py'))['first_hit'];where=json.loads((H/'depth-optics/scope-review.json').read_text())['largest_depth_transition']['native_xy_m'];rows=[]
for label,home in [('before',H.with_name('shore-foot-v003')),('after',H)]:
    d=np.load(home/'native-expectations.npz');v=d['vertices_cm'].astype(float);f=d['triangles'];p=v[f];lo=p.min(1);hi=p.max(1);del p
    for direction,z in [('up',12000),('down',-6000)]:
        start=np.array([where[0]*100,where[1]*100,.02]);end=np.array([*start[:2],z]);keep=np.flatnonzero(np.all(hi>=np.minimum(start,end)-1e-5,axis=1)&np.all(lo<=np.maximum(start,end)+1e-5,axis=1));rec=dict(source=label,direction=direction,hit=False)
        try:hit,idx,t=first(v,f[keep],start,end)
        except RuntimeError:pass
        else:
            index=int(keep[idx]);tri=v[f[index]];n=-np.cross(tri[1]-tri[0],tri[2]-tri[0]);n/=np.linalg.norm(n);rec.update(hit=True,point_native_cm=hit.tolist(),outward_normal_native=n.tolist(),face=index)
        rows.append(rec)
r=dict(result='SHORE4_MAX_ATLAS_TRANSITION_SOURCE_SURFACES',xy_native_m=where,probes=rows,scope='Local upward/downward source rays at the largest filtered atlas change; outward normals account for the reflected source Y axis. Not a full water shader validation.')
(H/'depth-optics/transition-probes.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
