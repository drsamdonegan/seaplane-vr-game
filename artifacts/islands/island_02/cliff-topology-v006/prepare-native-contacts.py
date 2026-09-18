"""First-hit contacts for the changed panel and retained low shore/arch controls."""
from pathlib import Path
import numpy as np,json,hashlib,runpy,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
first=runpy.run_path(str(R/'scripts/game/prepare_new_island_cliff_contacts.py'))['first_hit'];ex=json.loads((H/'export-manifest.json').read_text());assert sha(H/'native-expectations.npz')==ex['expectations_sha256'];out=H/'source-native-contacts.json';assert not out.exists();started=time.monotonic()
d=np.load(H/'native-expectations.npz');v=d['vertices_cm'].astype(float);f=d['triangles'];p=v[f];lo=p.min(1);hi=p.max(1);cent=p.mean(1);norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];del p;changed=np.load(H/'candidate.npz')['affected_faces'];xy=cent[:,:2]-[0,16116];rad=np.linalg.norm(xy,axis=1);ang=np.degrees(np.arctan2(xy[:,1],xy[:,0]));rays=[]
def contact(label,start,end,selected=None):
    start=np.asarray(start,dtype=float);end=np.asarray(end,dtype=float);keep=np.flatnonzero(np.all(hi>=np.minimum(start,end)-1e-5,axis=1)&np.all(lo<=np.maximum(start,end)+1e-5,axis=1));rec=dict(label=label,start_local_cm=start.tolist(),end_local_cm=end.tolist(),selected_triangle=selected,candidate_triangles=len(keep),blocking_hit=False)
    if len(keep):
        try:hit,idx,t=first(v,f[keep],start,end)
        except RuntimeError:pass
        else:rec.update(blocking_hit=True,hit_local_cm=hit.tolist(),source_triangle=int(keep[idx]),fraction=t)
    return rec
for angle,heights in [(82,[600,1400,2200]),(98,[600,1400,2200]),(113,[600,1800,3000,4100]),(128,[600,1800,3200,4600,5800]),(144,[600,1800,3200,4600,5800]),(159,[600,1800,3000,4200,4900]),(168,[600,1800,3000,4000])]:
    for z in heights:
        ids=np.flatnonzero(changed&(abs(ang-angle)<4)&(abs(cent[:,2]-z)<180)&(rad<12500)&(d['material_indices']==0));assert len(ids)
        idx=int(ids[np.argmin(abs(cent[ids,2]-z)+4*abs(ang[ids]-angle))]);c=cent[idx];n=norm[idx];rec=contact(f'panel-angle{angle}-z{z}',c+25*n,c-25*n,idx);assert rec['blocking_hit'];rays.append(rec)
for old in json.loads((H.with_name('shore-foot-v004')/'source-native-contacts.json').read_text())['rays']:
    if max(old['start_local_cm'][2],old['end_local_cm'][2])<300 or old['label'].startswith('protected-arch'):rays.append(contact('retained-'+old['label'],old['start_local_cm'],old['end_local_cm']))
r=dict(result='PANEL_FIRST_CONTACTS_READY',source_sha256=ex['source_sha256'],expectations_sha256=ex['expectations_sha256'],rays=rays,positive=sum(x['blocking_hit'] for x in rays),negative=sum(not x['blocking_hit'] for x in rays),elapsed=time.monotonic()-started,scope='Twenty-nine affected wall contacts across lower and upper regions plus retained low-shore and clear arch rays; first hits against all candidate triangles. Sampled collision only.')
out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rays'}))
