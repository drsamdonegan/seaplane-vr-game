"""Read-only vertical contact analysis of exported rendered ledges."""
from pathlib import Path
import json,gzip,numpy as np,math
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
def weight(z):
 t=np.clip((z-3)/62,0,1);return 1-t*t*(3-2*t)
F=read(H/'fit-proposal.json');D=read(H/'fit-inputs.json');grounds=[]
for row in read(H/'visible-supports.json'):
 for s in raw(H/row['file'])['sections']:
  t=np.asarray(s['vertices_world_cm'])[np.asarray(s['triangles']).reshape(-1,3)];grounds.append((row['label'],t))
def hits(point,top,bottom):
 out=[]
 for label,t in grounds:
  lo=t.min(1);hi=t.max(1);m=(lo[:,0]<=point[0])&(hi[:,0]>=point[0])&(lo[:,1]<=point[1])&(hi[:,1]>=point[1])&(hi[:,2]>=bottom)&(lo[:,2]<=top);v=t[m]
  if not len(v):continue
  a=v[:,0];b=v[:,1]-a;c=v[:,2]-a;p=np.asarray(point)[:2]-a[:,:2];det=b[:,0]*c[:,1]-b[:,1]*c[:,0];valid=abs(det)>1e-8;v=v[valid];a=a[valid];b=b[valid];c=c[valid];p=p[valid];det=det[valid]
  u=(p[:,0]*c[:,1]-p[:,1]*c[:,0])/det;w=(b[:,0]*p[:,1]-b[:,1]*p[:,0])/det;z=a[:,2]+u*b[:,2]+w*c[:,2];ok=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(z<=top)&(z>=bottom)
  out.extend((float(h),label) for h in z[ok])
 return sorted(out,reverse=True)
rows=[]
for key in [(7,142),(19,1)]:
 r=next(x for x in F['rows'] if (x['group'],x['instance'])==key);item=D['groups'][key[0]]['instances'][key[1]];q=item['rotation'];theta=2*math.atan2(q[2],q[3]);matrix=np.array([[math.cos(theta),-math.sin(theta),0],[math.sin(theta),math.cos(theta),0],[0,0,1]])@np.diag(item['scale']);root=raw(H/D['roots'][key[0]]['file']);pos=np.array(r['position_cm']);points=[]
 for s in root['lods'][0]['sections']:
  p=np.asarray(s['vertices']);p=p[p[:,2]<65];w=weight(p[:,2]);p[:,:2]*=1+r['width_delta']*w[:,None];p[:,2]-=r['depth_local_cm']*w;points.extend((p@matrix.T+pos).tolist())
 p=np.asarray(points);samples=p[np.linspace(0,len(p)-1,24,dtype=int)];details=[]
 for point in samples:
  h=hits(point,pos[2]+300,pos[2]-1000);details.append(dict(point=point.tolist(),hits=h[:4]))
 rows.append(dict(group=key[0],instance=key[1],position=pos.tolist(),centre_hits=hits(pos,pos[2]+300,pos[2]-1000),minimum_root_z=float(p[:,2].min()),samples=details))
(H/'visible-contact-measurements.json').write_text(json.dumps(rows,indent=2));print(json.dumps([{k:r[k] for k in ['group','instance','position','centre_hits','minimum_root_z']} for r in rows],indent=2))
