"""Read native sand/seabed edges, merge by position, and inspect normal continuity."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;edges={};records=[]
def point(p):return tuple(np.round(p.astype(float),5))
for slot in (1,3):
 data=np.load(H/('section'+str(slot)+'.npz'));v=data['vertices_m'];f=data['triangles'];n=data['normals'];tri=v[f]
 select=(tri[:,:,0].max(1)>10)&(tri[:,:,0].min(1)<55)&(tri[:,:,1].max(1)>202)&(tri[:,:,1].min(1)<236)&(tri[:,:,2].min(1)<0)
 for fi in np.flatnonzero(select):
  for ia,ib in ((0,1),(1,2),(2,0)):
   a,b=int(f[fi,ia]),int(f[fi,ib]);key=tuple(sorted((point(v[a]),point(v[b]))));edges.setdefault(key,[]).append(dict(slot=slot,face=int(fi),normals={point(v[a]):n[a],point(v[b]):n[b]}))
for key,rows in edges.items():
 if len({x['slot'] for x in rows})<2:continue
 a=next(x for x in rows if x['slot']==1);b=next(x for x in rows if x['slot']==3);angles=[]
 for p in key:
  x=a['normals'][p].astype(float);y=b['normals'][p].astype(float);angles.append(float(np.degrees(np.arccos(np.clip(np.dot(x,y)/np.linalg.norm(x)/np.linalg.norm(y),-1,1)))))
 records.append(dict(points=key,maximum_normal_angle=max(angles),faces=[a['face'],b['face']]))
records.sort(key=lambda x:x['maximum_normal_angle'],reverse=True)
r=dict(shared_section_edges=len(records),maximum_normal_angle=max(x['maximum_normal_angle'] for x in records),records=records)
(H/'boundary-report.json').write_text(json.dumps(r,indent=2));(H/'debug-edges.json').write_text(json.dumps([dict(points=x['points'],color=[1,0,1,1] if x['maximum_normal_angle']>2 else [0,1,1,1]) for x in records],indent=2))
print(json.dumps(dict(shared_section_edges=len(records),maximum_normal_angle=r['maximum_normal_angle'],largest=records[:12]),indent=2))
