"""Read-only match of actual native wall hits to delivered source triangles."""
from pathlib import Path
import json,hashlib
import numpy as np
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=read(H.with_name('coast-substrate-v001')/'arch-sections.json')['source_files']
for x in prior:assert sha(Path(x['path']))==x['sha256']
v=np.load(S/'proposal.npz')['vertices']*[1,-1,1];a=np.load(S/'terrain-before.npz');f=a['faces'];m=a['materials'];t=v[f]
sel=(t[:,:,0].min(1)<40)&(t[:,:,0].max(1)>-40)&(t[:,:,1].min(1)<113)&(t[:,:,1].max(1)>83)&(t[:,:,2].min(1)<-.8)&(t[:,:,2].max(1)>-12)
ids=np.flatnonzero(sel);tri=t[sel];lo=tri.min(1);hi=tri.max(1);rows=[]
for row in read(H/'survey.json')['rows']:
 if row['kind']!='wall' or not row['hit']['blocking_hit']:continue
 wx,wy,wz=row['hit']['impact_point_cm'];point=np.array([(.8*(wx-234000)-.6*(wy-312000))/100,(.6*(wx-234000)+.8*(wy-312000))/100,wz/100])
 possible=np.flatnonzero(np.all((point>=lo-.01)&(point<=hi+.01),axis=1));hits=[]
 for j in possible:
  q=tri[j];e0=q[1]-q[0];e1=q[2]-q[0];normal=np.cross(e0,e1);length=np.linalg.norm(normal)
  if length<1e-12:continue
  normal/=length;distance=abs(np.dot(point-q[0],normal));uv=np.linalg.lstsq(np.stack((e0,e1),axis=1),point-q[0],rcond=None)[0]
  if distance<.001 and min(uv)>=-.001 and sum(uv)<=1.001:
   edges=np.linalg.norm(q-np.roll(q,1,axis=0),axis=1);hits.append(dict(face=int(ids[j]),material=int(m[ids[j]]),vertices=q.tolist(),plane_distance_m=float(distance),max_edge_m=float(edges.max()),area_m2=float(length/2),height_extent_m=float(np.ptp(q[:,2])),normal_local=normal.tolist(),reaches_protected_dry_band=bool(q[:,2].max()>=-.8)))
 assert hits,dict(point=point.tolist(),row=row)
 rows.append(dict(side=row['side'],y=row['y'],z=row['z'],point_local_m=point.tolist(),native_face=row['hit']['face_index'],matches=hits))
faces={h['face']:h for r in rows for h in r['matches']}
result=dict(result='NATIVE_HITS_MATCHED_TO_DELIVERED_SOURCE',source_files=prior,native_wall_hits=len(rows),unique_source_faces=len(faces),max_plane_error_m=max(h['plane_distance_m'] for h in faces.values()),max_face_edge_m=max(h['max_edge_m'] for h in faces.values()),max_face_height_m=max(h['height_extent_m'] for h in faces.values()),faces_reaching_dry_band=sum(h['reaches_protected_dry_band'] for h in faces.values()),rows=rows,source_changed=False,whole_goal_accepted=False)
(H/'source-face-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('rows','source_files')}))
