from pathlib import Path
import json,gzip,numpy as np
H=Path(__file__).parent
cam=json.loads((H/'views.json').read_text())['home_arcs'];eye=np.array(cam['position_cm']);f=np.array(cam['target_cm'])-eye;f=f/np.linalg.norm(f);right=np.cross([0,0,1],f);right/=np.linalg.norm(right);up=np.cross(f,right)
data=[]
for name in ['Beach','DeepSeabed','EntranceSeabed','LagoonFloor','OuterShelf']:
 d=json.loads(gzip.decompress((H/('NavRuntime_SM_NAV_'+name+'-geometry.json.gz')).read_bytes()))
 for sec in d['sections']:
  v=np.asarray(sec['vertices_cm']);tri=np.asarray(sec['triangles']).reshape(-1,3);data.append((name,v[tri],tri))
out=[]
for x,y in [(1770,540),(1770,580),(1770,610),(1880,540),(1910,540),(1700,520),(1500,550),(1100,430),(1000,580)]:
 ray=f+right*((x-1019)/1019)-up*((y-395)/1019);ray/=np.linalg.norm(ray);hits=[]
 for name,v,tri in data:
  a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];h=np.cross(ray,b);det=np.einsum('ij,ij->i',a,h);inv=np.where(abs(det)>1e-12,1/det,0);s=eye-v[:,0];u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,a);w=q@ray*inv;t=np.einsum('ij,ij->i',b,q)*inv;valid=(u>=0)&(w>=0)&(u+w<=1)&(t>0)&(abs(det)>1e-12)
  for i in np.where(valid)[0]:hits.append(dict(mesh=name,point_cm=(eye+ray*t[i]).tolist(),distance_cm=float(t[i]),triangle=int(i),vertices_cm=v[i].tolist(),indices=tri[i].tolist()))
 hits.sort(key=lambda a:a['distance_cm']);out.append(dict(pixel=[x,y],hits=hits))
(H/'facet-locations.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
