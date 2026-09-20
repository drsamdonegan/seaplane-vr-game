"""Read-only source/native placement contact check against the retained sand triangles."""
from pathlib import Path
import numpy as np,json,gzip
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));ground=np.load(H.with_name('beach-occlusion-v001')/'receiver-source.npz');v=ground['vertices'];tri=v[ground['triangles']];tree=cKDTree(tri[:,:,:2].mean(1));rows=[]
for g in json.loads((H/'groups.json').read_text()):
 e=json.loads((H/('SM_BeachTuft02_'+g['variant']+'-expected.json')).read_text());verts=np.array(e['vertices_cm']);faces=e['triangles'];parent=list(range(len(verts)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for face in faces:
  for j in (1,2):a,b=root(face[0]),root(face[j]);parent[max(a,b)]=min(a,b)
 groups={}
 for i in range(len(verts)):groups.setdefault(root(i),[]).append(i)
 roots=np.array([verts[idx][np.argmin(verts[idx,2])] for idx in groups.values()]);c=world['actors'][g['actor']]['components'][g['component']];assert c['world_transform']==[0,0,0,0,0,0,1,1,1,1]
 for instance,t in enumerate(c['instance_local_transforms']):
  points=Rotation.from_quat(t[3:7]).apply(roots*t[7:])+t[:3];p=(points-[234000,312000,0])/100;x=p[:,0]*.8-p[:,1]*.6;y=-(p[:,0]*.6+p[:,1]*.8);xy=np.c_[x,y];idx=tree.query(xy,k=128)[1];q=tri[idx];a=q[:,:,0,:2];u=q[:,:,1,:2]-a;v=q[:,:,2,:2]-a;d=xy[:,None,:]-a;det=u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0];safe=np.where(abs(det)>1e-12,det,1);b=(d[:,:,0]*v[:,:,1]-d[:,:,1]*v[:,:,0])/safe;c0=(u[:,:,0]*d[:,:,1]-u[:,:,1]*d[:,:,0])/safe;inside=(abs(det)>1e-12)&(b>=-1e-7)&(c0>=-1e-7)&(b+c0<=1+1e-7);z=q[:,:,0,2]+b*(q[:,:,1,2]-q[:,:,0,2])+c0*(q[:,:,2,2]-q[:,:,0,2]);z=np.where(inside,z,-np.inf).max(1);assert np.isfinite(z).all(),(g['variant'],instance,'Outside inspected beach receiver');gap=p[:,2]-z;third=len(roots)//3;assert len(roots)%3==0;rows.append(dict(variant=g['variant'],instance=instance,roots=len(roots),old_max_m=float(gap[:third].max()),old_min_m=float(gap[:third].min()),added_max_m=float(gap[third:].max()),added_min_m=float(gap[third:].min())))
result=dict(result='BEACH_TUFT_ROOT_CONTACT_OBSERVED',instances=len(rows),roots=sum(x['roots'] for x in rows),maximum_original_gap_m=max(x['old_max_m'] for x in rows),maximum_added_gap_m=max(x['added_max_m'] for x in rows),maximum_added_minimum_gap_m=max(x['added_min_m'] for x in rows),rows=rows,scope='Lowest source vertex of every disconnected scanned blade, mapped through unchanged native instance poses onto retained beach sand triangles. Geometric visual contact only; grass is NoCollision.');(H/'root-contact.json').write_text(json.dumps(result,indent=2)+'\n');assert len(rows)==283 and result['maximum_added_minimum_gap_m']<0, result;print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
