"""Offline source ray inspection at visible rim defects; does not edit any scene."""
from pathlib import Path
import json,numpy as np,math,hashlib
H=Path(__file__).absolute().parent;P=H.with_name('home-cliff-join-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
view=read(H/'views.json')['forest_edge_south'];meta=read(H/'wide-before-forest_edge_south.json')
eye=np.array(view['position_cm'])/100;forward=np.array(view['target_cm'])/100-eye;forward/=np.linalg.norm(forward)
right=np.cross([0,0,1],forward);right/=np.linalg.norm(right);up=np.cross(forward,right)
fov=meta['cameraFOV'];w,h=2038,788
samples=[('thin_soil_tip',[150,650]),('projecting_soil',[350,610]),('apparent_opening',[450,695]),('stone_below',[500,735]),('central_lip',[1000,565])]
meshes=[]
for name in ['upper','coast']:
 p=P/('wall-'+name+'.npz');d=np.load(p);v=d['vertices'].astype(float);v[:,1]*=-1;t=d['triangles'];a=v[t[:,0]];e1=v[t[:,1]]-a;e2=v[t[:,2]]-a
 meshes.append((name,p,a,e1,e2,d['material_indices']))
rows=[]
for name,(px,py) in samples:
 direction=forward+right*((px/w*2-1)*math.tan(math.radians(fov/2)))+up*((1-py/h*2)*math.tan(math.radians(fov/2))*h/w);direction/=np.linalg.norm(direction);hits=[]
 for mesh,p,a,e1,e2,m in meshes:
  pv=np.cross(np.broadcast_to(direction,e2.shape),e2);det=np.einsum('ij,ij->i',e1,pv);valid=abs(det)>1e-9;inv=np.zeros_like(det);inv[valid]=1/det[valid];tv=eye-a;u=np.einsum('ij,ij->i',tv,pv)*inv;qv=np.cross(tv,e1);b=np.einsum('j,ij->i',direction,qv)*inv;distance=np.einsum('ij,ij->i',e2,qv)*inv;valid&=(u>=0)&(b>=0)&(u+b<=1)&(distance>0)
  for i in np.flatnonzero(valid):hits.append(dict(mesh=mesh,triangle=int(i),material=int(m[i]),distance_m=float(distance[i]),position_ue_m=(eye+direction*distance[i]).tolist(),source_angular_sector_deg=float(np.degrees(np.arctan2(-(eye+direction*distance[i])[1]-195.25,(eye+direction*distance[i])[0])))))
 rows.append(dict(name=name,pixel=[px,py],terrain_intersections=sorted(hits,key=lambda x:x['distance_m'])[:6]))
out=dict(result='OFFLINE_SOUTHERN_RIM_RAY_SURVEY',camera=view,fov=fov,render_size=[w,h],samples=rows,limitations='Source terrain only, no foliage/root cards or material WPO. Compare native isolated actor views before attributing the visible artifact or editing geometry. No flight tests.')
(H/'southern-rim-ray-survey.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(rows,indent=2))
