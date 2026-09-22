"""Trace saved native camera pixels to verified LOD0 sediment, without refraction."""
from pathlib import Path
import json,hashlib,gzip
import numpy as np
from PIL import Image
H=Path(__file__).parent;P=H.with_name('shore-grade-native-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
frame=P/'aaa142-bank-motion-1--native-020.png';meta=read(frame.with_suffix('.json'));assert sha(frame)==meta['sha256'];width,height=Image.open(frame).size
group=read(P/'group.json');world=json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes()));t=world['actors'][group['actor']]['components'][group['component']]['world_transform'];q=np.array(t[3:7]);x,y,z,w=q
rotation=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
assert np.allclose(t[7:],[1,1,1]);eye=np.array(list(meta['cameraLocation'].values()));eye=(eye-np.array(t[:3]))@rotation
pitch,yaw=np.deg2rad([meta['cameraRotation']['pitch'],meta['cameraRotation']['yaw']]);assert meta['cameraRotation']['roll']==0
forward=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)]);right=np.array([-np.sin(yaw),np.cos(yaw),0]);up=np.cross(forward,right)
focal=width/(2*np.tan(np.deg2rad(meta['cameraFOV']/2)));tri=[];normal=[];role=[];ids=[]
report=read(P/'aaa142-candidate-dump-1--result.json');inputs=[]
for row in report['sections']:
 if row['section'] not in (1,3,4):continue
 arrays={}
 for k,d in row['files'].items():
  path=P/('aaa142-candidate-dump-1--'+Path(d['path']).name);assert sha(path)==d['sha256'];inputs.append({'file':str(path),'sha256':d['sha256']})
  arrays[k]=np.fromfile(path,np.uint32 if k=='indices' else np.float32).reshape(-1,2 if k=='uv' else 3)
 tris=arrays['positions'][arrays['indices']].astype(float);ns=arrays['normals'][arrays['indices']].astype(float);select=(abs(tris[:,:,0]).min(1)<8000)&(tris[:,:,1].max(1)>15000)&(tris[:,:,1].min(1)<26000)
 tri.append(tris[select]);normal.append(ns[select]);role.extend([row['role']]*int(select.sum()));ids.extend(np.flatnonzero(select).tolist())
tri=np.concatenate(tri);normal=np.concatenate(normal);a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a;s=eye-a;sxe=np.cross(s,e1);answers=[]
for px in [350,500,650,800,950,1100]:
 for py in range(300,681,10):
  direction=(forward+(px+.5-width/2)/focal*right+(height/2-py-.5)/focal*up)@rotation
  cross=np.cross(direction,e2);det=(e1*cross).sum(1);valid=abs(det)>1e-10;inv=np.divide(1,det,out=np.zeros_like(det),where=valid);u=(s*cross).sum(1)*inv;v=(sxe*direction).sum(1)*inv;dist=(e2*sxe).sum(1)*inv;hitmask=valid&(u>=0)&(v>=0)&(u+v<=1)&(dist>0);dist=np.where(hitmask,dist,np.inf);i=int(np.argmin(dist))
  if not np.isfinite(dist[i]):continue
  hit=eye+dist[i]*direction;gn=np.cross(e1[i],e2[i]);gn/=np.linalg.norm(gn);sn=normal[i,0]*(1-u[i]-v[i])+normal[i,1]*u[i]+normal[i,2]*v[i];sn/=np.linalg.norm(sn)
  answers.append(dict(pixel=[px,py],local_m=(hit/100).tolist(),role=role[i],native_triangle=ids[i],geometric_slope_deg=float(np.degrees(np.arccos(abs(gn[2])))),shading_slope_deg=float(np.degrees(np.arccos(abs(sn[2])))),absorption_weight=float(np.clip(-hit[2]/160,0,1)),deep_weight=float(np.clip(-hit[2]/850,0,1)**1.3)))
result=dict(result='SAVED_NATIVE_CAMERA_SEDIMENT_RAYS',frame_sha256=meta['sha256'],camera=meta,size=[width,height],focal_pixels=focal,source_inputs=inputs,samples=answers,scope='Pinhole rays using captured horizontal FOV and exact component transform. Selected sediment LOD0 only; excludes water refraction, other occluders and renderer temporal effects. Association evidence, not definitive visible-surface ownership.')
(H/'rays.json').write_text(json.dumps(result,indent=2)+'\n')
for row in answers:
 if row['pixel'][0] in [500,800] and 350<=row['pixel'][1]<=590:print(row['pixel'],np.round(row['local_m'],2).tolist(),round(row['geometric_slope_deg'],1),round(row['deep_weight'],3),row['role'])
