"""Read-only diagnosis of relief lost in the retained horizontal composition warp."""
from pathlib import Path
import numpy as np,runpy,json,math
S=Path(__file__).parent;Q=json.loads((S/'config.json').read_text())
deform=runpy.run_path(str(S.with_name('lagoon-shape-v002')/'shape-field.py'))['deform'];shape=json.loads((S.with_name('lagoon-shape-v002')/'config.json').read_text())
rows=[]
for sector in (4,5):
    n=f'SM_Island02_Sector_{sector:02d}';raw=np.load(S.with_name('massing-v033')/(n+'.npz'))['blender_vertices_m'].astype(float)*[1,-1,1]
    v=np.load(S.with_name('massing-v035')/(n+'.npz'))['blender_vertices_m'].astype(float)*[1,-1,1]
    ids=np.arange(33640).reshape(145,232)[10:-10,3:132].ravel();ids=ids[(v[ids,2]>8)&(v[ids,2]<30)]
    p=raw[ids];direction=p[:,:2]-Q['centre_xy_m'];direction/=np.linalg.norm(direction,axis=1)[:,None]
    tangent=np.c_[-direction[:,1],direction[:,0],np.zeros(len(ids))];dr=np.c_[direction,np.zeros(len(ids))]
    e=.001;radial=(deform(p+dr*e,shape)-deform(p-dr*e,shape))/(2*e);tan=(deform(p+tangent*e,shape)-deform(p-tangent*e,shape))/(2*e)
    normal=np.c_[tan[:,1],-tan[:,0]];normal/=np.linalg.norm(normal,axis=1)[:,None]
    scale=np.abs(np.sum(radial[:,:2]*normal,axis=1))
    rows.append(dict(sector=sector,samples=len(ids),normal_metres_per_chart_radial_metre_percentiles=np.percentile(scale,[0,10,50,90,100]).tolist(),full_horizontal_metres_per_chart_radial_metre_percentiles=np.percentile(np.linalg.norm(radial[:,:2],axis=1),[0,10,50,90,100]).tolist()))
r=dict(result='FINITE_COMPOSITION_RADIAL_TRANSFER',scope='Finite Jacobian at undeformed raw chart inner-wall samples, excluding ten external columns and limiting Z to8..30m. Normal derived from composed constant-radius tangent. Not a global bound or actual revised-surface normal.',records=rows)
(S/'radial-transfer-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
