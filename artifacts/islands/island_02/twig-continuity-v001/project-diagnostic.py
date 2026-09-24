from pathlib import Path
import json,gzip,numpy as np
from scipy.spatial.transform import Rotation
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;w=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));specs=json.loads((H/'variants.json').read_text())['variants'];cam=np.array([251640,323520,5300]);yaw=np.deg2rad(102.52880859375);forward=np.array([np.cos(yaw),np.sin(yaw),0]);right=np.array([-np.sin(yaw),np.cos(yaw),0]);up=np.array([0,0,1]);basis=np.array([right,up,forward]);target=np.array([237.,73.]);rows=[]
for spec in specs:
 d=dict(np.load(R/spec['exports'][0]['arrays']));triids=np.flatnonzero(np.isin(d['material_indices'],[0,2]));tri=d['vertices_cm'][d['faces'][triids]]*[1,-1,1];poses=w['actors'][spec['actor']]['components'][spec['component']]['instance_local_transforms']
 for index,t in enumerate(poses):
  if np.linalg.norm(np.array(t[:3])-cam)>6000:continue
  q=(tri*np.array(t[7:]))@Rotation.from_quat(t[3:7]).as_matrix().T+np.array(t[:3])-cam;view=q@basis.T;pixels=view[:,:,:2]/view[:,:,2:]*[640,-640]+[640,450];centre=pixels.mean(1);distance=np.linalg.norm(centre-target,axis=1);distance[view[:,:,2].min(1)<10]=1e9
  for ix in np.argsort(distance)[:3]:rows.append(dict(mesh=spec['name'],instance=index,role=int(d['material_indices'][triids[ix]]),triangle=int(triids[ix]),score=float(distance[ix]),pixels=pixels[ix].tolist(),source_triangle_m=(d['vertices_cm'][d['faces'][triids[ix]]]*.01).tolist()))
rows.sort(key=lambda x:x['score']);(H/'projected-fragments.json').write_text(json.dumps(rows[:30],indent=2)+'\n');print(json.dumps(rows[:5],indent=1))
