from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;edges={}
def point(p):return tuple(np.round(p.astype(float),5))
for slot in (1,3):
 d=np.load(H/('section'+str(slot)+'.npz'));v=d['vertices_m'];f=d['triangles'];n=d['normals'];tri=v[f];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-15)
 sel=(tri[:,:,0].max(1)>10)&(tri[:,:,0].min(1)<55)&(tri[:,:,1].max(1)>210)&(tri[:,:,1].min(1)<231)&(tri[:,:,2].max(1)<.05)
 for fi in np.flatnonzero(sel):
  for ia,ib in ((0,1),(1,2),(2,0)):
   a,b=int(f[fi,ia]),int(f[fi,ib]);key=tuple(sorted((point(v[a]),point(v[b]))));edges.setdefault(key,[]).append(dict(slot=slot,face=int(fi),face_normal=fn[fi],normals={point(v[a]):n[a],point(v[b]):n[b]}))
rows=[]
for key,faces in edges.items():
 if len(faces)!=2:continue
 a,b=faces;angle=float(np.degrees(np.arccos(np.clip(np.dot(a['face_normal'],b['face_normal']),-1,1))));normal_angle=max(float(np.degrees(np.arccos(np.clip(np.dot(a['normals'][p],b['normals'][p])/np.linalg.norm(a['normals'][p])/np.linalg.norm(b['normals'][p]),-1,1)))) for p in key)
 if angle>12 or normal_angle>5:rows.append(dict(points=key,geometry_angle=angle,normal_angle=normal_angle,faces=[dict(slot=x['slot'],face=x['face']) for x in faces]))
rows.sort(key=lambda x:max(x['geometry_angle'],x['normal_angle']),reverse=True)
(H/'crease-report.json').write_text(json.dumps(rows,indent=2));(H/'debug-creases.json').write_text(json.dumps([dict(points=x['points'],color=[1,.15,0,1] if x['normal_angle']>5 else [0,1,0,1]) for x in rows],indent=2))
print(json.dumps(dict(edges=len(rows),normal_discontinuities=sum(x['normal_angle']>5 for x in rows),largest=rows[:8]),indent=2))
