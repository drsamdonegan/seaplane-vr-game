"""Read-only source70 first contacts, spatially distributed plus explicit arch rays."""
from pathlib import Path
import numpy as np,json,hashlib,runpy,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
first=runpy.run_path(str(R/'scripts/game/prepare_new_island_cliff_contacts.py'))['first_hit']
ex=json.loads((H/'export-manifest.json').read_text());assert sha(H/'native-expectations.npz')==ex['expectations_sha256']
out=H/'source70-native-contacts.json';assert not out.exists();t0=time.monotonic()
d=np.load(H/'native-expectations.npz');v=d['vertices_cm'].astype(float);f=d['triangles'];roles=d['material_indices'];p=v[f];lo=p.min(1);hi=p.max(1);cent=p.mean(1);norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];del p
def contact(label,start,end,selected=None):
    start=np.asarray(start,dtype=float);end=np.asarray(end,dtype=float)
    # Conservative whole-mesh AABB pruning; never just the selected face or neighbours.
    keep=np.flatnonzero(np.all(hi>=np.minimum(start,end)-1e-5,axis=1)&np.all(lo<=np.maximum(start,end)+1e-5,axis=1))
    rec=dict(label=label,start_local_cm=start.tolist(),end_local_cm=end.tolist(),selected_triangle=selected,candidate_triangles=len(keep),blocking_hit=False)
    if len(keep):
        try:hit,idx,t=first(v,f[keep],start,end)
        except RuntimeError:pass
        else:rec.update(blocking_hit=True,hit_local_cm=hit.tolist(),source_triangle=int(keep[idx]),fraction=t,material_role=ex['meshes'][0]['material_slots'][int(roles[keep[idx]])])
    return rec
rays=[];selected=set()
for role,name in enumerate(ex['meshes'][0]['material_slots']):
    ids=np.flatnonzero(roles==role);xmin,ymin=cent[ids,:2].min(0);xmax,ymax=cent[ids,:2].max(0)
    # Retain representative low/high elevations of each occupied rock cell.
    for ix in range(5):
        for iy in range(5):
            inside=ids[(cent[ids,0]>=xmin+(xmax-xmin)*ix/5)&(cent[ids,0]<=xmin+(xmax-xmin)*(ix+1)/5)&(cent[ids,1]>=ymin+(ymax-ymin)*iy/5)&(cent[ids,1]<=ymin+(ymax-ymin)*(iy+1)/5)]
            if not len(inside):continue
            order=inside[np.argsort(cent[inside,2])]
            for q in ([.25,.75] if role==0 else [.5]):
                idx=int(order[int((len(order)-1)*q)])
                if idx in selected:continue
                selected.add(idx);c=cent[idx];n=norm[idx];rec=contact(f'{name}-cell{ix}-{iy}-q{q}',c+20*n,c-20*n,idx)
                assert rec['blocking_hit'];rays.append(rec)
for y in [45,60,75]:
    for name,end in [('left',[-50,y,4]),('right',[50,y,4]),('roof',[0,y,60])]:
        rays.append(contact(f'arch-y{y}-{name}',np.array([0,y,4])*100,np.array(end)*100))
result=dict(result='SOURCE70_DISTRIBUTED_FIRST_CONTACTS_READY',source_sha256=ex['source_sha256'],expectations_sha256=ex['expectations_sha256'],triangles=len(f),rays=rays,positive=sum(x['blocking_hit'] for x in rays),negative=sum(not x['blocking_hit'] for x in rays),elapsed=time.monotonic()-t0,scope='Fixed first hits against all exported triangles; spatial/material samples and nine arch rays. Sampled collision correspondence only, not exhaustive physics or root support.')
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:val for k,val in result.items() if k!='rays'}))
