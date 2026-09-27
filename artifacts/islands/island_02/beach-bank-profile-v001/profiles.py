from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'current-bank.npz');v=d['vertices'].astype(float);f=d['faces'];tri=v[f];rows=[]
for x in [-45,-35,-25,-15,0,15,25,35]:
 ids=np.flatnonzero((tri[:,:,0].min(1)<=x)&(tri[:,:,0].max(1)>=x));t=tri[ids];a=t[:,1,:2]-t[:,0,:2];b=t[:,2,:2]-t[:,0,:2];det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 samples=[]
 for y in np.arange(175,241,.5):
  q=np.array([x,-y])-t[:,0,:2];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/det;w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/det;inside=np.flatnonzero((u>=-1e-7)&(w>=-1e-7)&(u+w<=1+1e-7))
  if not len(inside):continue
  heights=t[inside,0,2]*(1-u[inside]-w[inside])+t[inside,1,2]*u[inside]+t[inside,2,2]*w[inside];k=inside[heights.argmax()];n=np.cross(t[k,1]-t[k,0],t[k,2]-t[k,0]);samples.append(dict(y=float(y),z=float(heights.max()),slope_deg=float(np.degrees(np.arctan2(np.linalg.norm(n[:2]),abs(n[2])))),global_face=int(d['global_faces'][ids[k]])))
 rows.append(dict(x=x,samples=samples))
(H/'current-profiles.json').write_text(json.dumps(dict(source_inspection=json.loads((H/'inspection.json').read_text()),profiles=rows,scope='Topmost upward sand/seabed triangle intersection from freshly inspected Blender source; no underside faces, no rendered-water inference.'),indent=2)+'\n')
for r in rows:
 print(r['x'],[(s['y'],round(s['z'],2),round(s['slope_deg'],1)) for s in r['samples'] if s['y']%5==0])
