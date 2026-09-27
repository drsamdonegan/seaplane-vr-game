"""Convert freshly inspected active native surfaces into common Blender metres."""
from pathlib import Path
import bpy,os,json,gzip,numpy as np
H=Path(__file__).parent
def main():
 assert os.getpid()==9680 and not bpy.data.is_dirty and not bpy.data.filepath
 report=[]
 for key in ['Pier','East','Backing','Plateau']:
  data=json.loads(gzip.decompress((H/(key+'-mesh.json.gz')).read_bytes()));meta=data['metadata'];t=meta['world_transform'];assert t[3:7]==[0,0,0,1];vs=[];fs=[];ms=[];offset=0
  for si,s in enumerate(data['sections']):
   v=np.array(s['vertices']);f=np.array(s['triangles']).reshape(-1,3);vs.append(v);fs.append(f+offset);ms.append(np.full(len(f),s['material_index']));offset+=len(v)
  v=(np.concatenate(vs)*np.array(t[7:])+np.array(t[:3]))/100;v[:,1]*=-1;f=np.concatenate(fs);m=np.concatenate(ms)
  _,first,inv=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True);v=v[first];f=inv[f];assert not np.any((f[:,0]==f[:,1])|(f[:,1]==f[:,2])|(f[:,2]==f[:,0]))
  edges,ct=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[ct==1];np.savez_compressed(H/(key+'-source.npz'),vertices=v,triangles=f,materials=m,boundary=boundary)
  region=(v[:,0]>50)&(v[:,0]<90)&(v[:,1]>110)&(v[:,1]<154)&(v[:,2]>30);local=v[region];top=local[np.argsort(local[:,2])[-12:]]
  report.append(dict(key=key,vertices=len(v),triangles=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],boundary_edges=len(boundary),nonmanifold_edges=int((ct>2).sum()),crest_bounds=[local.min(0).tolist(),local.max(0).tolist()],highest_crest_points=top.tolist()))
 result=dict(result='FRESH_CREST_SURFACES_CONVERTED',pid=os.getpid(),scene=[dict(name=o.name,type=o.type) for o in bpy.data.objects],meshes=report);(H/'source-inspection.json').write_text(json.dumps(result,indent=2));return result
