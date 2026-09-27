"""Read-only conversion of current native beds to common Blender metres."""
from pathlib import Path
import bpy,os,json,gzip,numpy as np
H=Path(__file__).parent
def main():
 assert os.getpid()==25844 and not bpy.data.is_dirty and not bpy.data.filepath
 report=[]
 inspection=json.loads((H/'inspection.json').read_text())
 for row in inspection['targets']:
  if not row['label'].startswith('NavRuntime_'):continue
  key=row['label'].replace('NavRuntime_','');data=json.loads(gzip.decompress((H/(row['mesh'].split('.')[-1]+'-geometry.json.gz')).read_bytes()));t=row['facts']['world_transform'];assert t[3:7]==[0,0,0,1];vs=[];fs=[];offset=0
  for s in data['sections']:
   v=np.asarray(s['vertices_local_cm']);f=np.asarray(s['triangles']).reshape(-1,3);vs.append(v);fs.append(f+offset);offset+=len(v)
  v=(np.concatenate(vs)*np.array(t[7:])+np.array(t[:3]))/100;v[:,1]*=-1;f=np.concatenate(fs)
  _,first,inv=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True);v=v[first];f=inv[f]
  edges,ct=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[ct==1]
  np.savez_compressed(H/(key+'-source.npz'),vertices=v,triangles=f,boundary=boundary)
  local=(v[:,1]<-120)&(v[:,1]>-190)&(abs(v[:,0])<100)
  tri=v[f];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);q=local[f].any(1)
  report.append(dict(key=key,vertices=len(v),triangles=len(f),bounds_m=[v.min(0).tolist(),v.max(0).tolist()],boundary_edges=len(boundary),nonmanifold_edges=int((ct>2).sum()),entrance_up_faces=int((n[q,2]>0).sum()),entrance_down_faces=int((n[q,2]<0).sum())))
 result=dict(result='CURRENT_HOME_BEDS_CONVERTED_READ_ONLY',pid=os.getpid(),scene=[dict(name=o.name,type=o.type) for o in bpy.data.objects],meshes=report);(H/'source-inspection.json').write_text(json.dumps(result,indent=2));return result
