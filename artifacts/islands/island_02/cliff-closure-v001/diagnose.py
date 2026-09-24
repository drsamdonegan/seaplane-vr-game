"""Read retained arrays to locate the shared curved cap before source editing."""
from pathlib import Path
import numpy as np,runpy,json,hashlib
H=Path(__file__).parent
compose=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
q=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())
rows=[];caps={}
for sector in (4,5):
    name=f'SM_Island02_Sector_{sector:02d}'
    old=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m']
    now=np.load(H.with_name('massing-v035')/(name+'.npz'))
    history=np.load(H.with_name('lagoon-shape-v002')/(name+'.npz'))
    v=now['blender_vertices_m'];f=now['triangles'];before=history['before_vertices'];bf=history['before_triangles']
    xy=before[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0])
    for col in (0,144):
        mask=np.all((abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6)[bf],axis=1)
        cf=f[mask];ids=np.unique(cf);assert len(ids)==234 and len(cf)==232
        mapped=compose(old[ids].astype(float)*[1,-1,1],q)*[1,-1,1]
        mapping_error=float(abs(mapped[:,:2]-v[ids,:2]).max())
        # The actual cap is curved in XY after composition. A current-radius
        # projection followed by a constant theta reconstruction loses this bend.
        local=v[ids,:2]*[1,-1]-[0,161.16]
        curved_angles=np.unwrap(np.arctan2(local[:,1],local[:,0]))
        samples=[]
        for t in (.25,.5,.75):
            raw=old[cf[:,0]].astype(float)*(1-t)+old[cf[:,1]]*t
            expected=compose(raw*[1,-1,1],q)[:,:2]*[1,-1]
            actual=v[cf[:,0],:2].astype(float)*(1-t)+v[cf[:,1],:2]*t
            samples.extend(np.linalg.norm(expected-actual,axis=1).tolist())
        caps[(sector,col)]={v[i].tobytes():int(i) for i in ids}
        rows.append(dict(sector=sector,column=col,vertices=len(ids),triangles=len(cf),map_xy_error_m=mapping_error,angle_span_deg=float(np.degrees(np.ptp(curved_angles))),sampled_ab_edge_chord_error_m=max(samples),roles=sorted(set(now['roles'][mask].tolist())) if 'roles' in now else None))
shared=[]
for a in ((4,0),(4,144)):
    for b in ((5,0),(5,144)):
        overlap=set(caps[a])&set(caps[b])
        if overlap:shared.append(dict(a=list(a),b=list(b),same_vertices=len(overlap),complete=len(overlap)==234))
assert len(shared)==1 and shared[0]['complete']
r=dict(result='SHARED_CURVED_CAP_LOCATED',caps=rows,shared=shared,scope='Exact stored-array readback and finite chord samples; not a global geometric bound or visual acceptance.')
(H/'diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
