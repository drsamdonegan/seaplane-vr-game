"""Fixed contacts on changed submerged shelves; first hit against the entire source mesh."""
from pathlib import Path
import numpy as np,json,hashlib,runpy,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
first=runpy.run_path(str(R/'scripts/game/prepare_new_island_cliff_contacts.py'))['first_hit']
ex=json.loads((H/'export-manifest.json').read_text());assert sha(H/'native-expectations.npz')==ex['expectations_sha256']
out=H/'source-native-contacts.json';assert not out.exists();t0=time.monotonic()
d=np.load(H/'native-expectations.npz');v=d['vertices_cm'].astype(float);f=d['triangles'];p=v[f];lo=p.min(1);hi=p.max(1);cent=p.mean(1);norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];del p
changed=np.load(H/'candidate.npz')['affected_faces'];mask=np.zeros(len(f),bool);mask[changed]=True if changed.dtype!=bool else False
if changed.dtype==bool:mask=changed
def contact(label,start,end,selected=None):
    start=np.asarray(start,dtype=float);end=np.asarray(end,dtype=float)
    keep=np.flatnonzero(np.all(hi>=np.minimum(start,end)-1e-5,axis=1)&np.all(lo<=np.maximum(start,end)+1e-5,axis=1))
    rec=dict(label=label,start_local_cm=start.tolist(),end_local_cm=end.tolist(),selected_triangle=selected,candidate_triangles=len(keep),blocking_hit=False)
    if len(keep):
        try:hit,idx,t=first(v,f[keep],start,end)
        except RuntimeError:pass
        else:rec.update(blocking_hit=True,hit_local_cm=hit.tolist(),source_triangle=int(keep[idx]),fraction=t)
    return rec
xy=cent[:,:2]-[0,16116];theta=np.mod(np.arctan2(xy[:,1],xy[:,0]),2*np.pi);radius=np.linalg.norm(xy,axis=1);rays=[]
for side,radial in [('inner',radius<8800),('outer',radius>=8800)]:
    for sector in range(12):
        for band,(z0,z1) in enumerate([(-650,-300),(-300,50)]):
            ids=np.flatnonzero(mask&radial&(theta>=sector*np.pi/6)&(theta<(sector+1)*np.pi/6)&(cent[:,2]>=z0)&(cent[:,2]<z1))
            if not len(ids):continue
            # A deterministic median-height face in each occupied side/angle/depth cell.
            idx=int(ids[np.argsort(cent[ids,2],kind='stable')[len(ids)//2]]);c=cent[idx];n=norm[idx]
            rec=contact(f'{side}-sector{sector}-depth{band}',c+25*n,c-25*n,idx);assert rec['blocking_hit'];rays.append(rec)
for x in [-500,0,500]:rays.append(contact(f'protected-arch-x{x}',[x,-9000,200],[x,18000,200]))
result=dict(result='SHORE_FOOT_AFFECTED_FIRST_CONTACTS_READY',source_sha256=ex['source_sha256'],expectations_sha256=ex['expectations_sha256'],rays=rays,positive=sum(x['blocking_hit'] for x in rays),negative=sum(not x['blocking_hit'] for x in rays),elapsed=time.monotonic()-t0,scope='Changed underwater inner/outer rock samples and three clear arch controls; all-triangle first-hit source intersections. Not exhaustive collision qualification.')
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:val for k,val in result.items() if k!='rays'}))
