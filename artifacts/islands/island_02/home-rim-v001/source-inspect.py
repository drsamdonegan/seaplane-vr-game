"""Fresh native ridge assembled in Blender world metres for connected authoring."""
from pathlib import Path
import bpy,numpy as np,json,gzip,os
H=Path(__file__).parent
def load(path):
 d=json.loads(gzip.decompress(path.read_bytes()));v=[];f=[];offset=0
 for s in d['sections']:
  a=np.array(s['vertices'],float);v.append(a);f.append(np.array(s['triangles'],int).reshape(-1,3)+offset);offset+=len(a)
 v=np.concatenate(v);f=np.concatenate(f);t=d['metadata']['world_transform'];assert t[3:7]==[0,0,0,1]
 v=(v*np.array(t[7:])+np.array(t[:3]))/100;v[:,1]*=-1
 return v,f,d['metadata']
def main():
 assert os.getpid()==17280 and not bpy.data.is_dirty and not bpy.data.filepath
 vs=[];fs=[];panels=[];offset=0;meta=[]
 for i in range(3,14):
  v,f,t=load(H/('r'+str(i)+'-mesh.json.gz'));vs.append(v);fs.append(f+offset);panels.extend([i]*len(f));offset+=len(v);meta.append(t)
 raw=np.concatenate(vs);faces=np.concatenate(fs)
 # Native lighting partitions share exact source positions. Quantization only
 # identifies seam duplicates; retain the first exact coordinate for each group.
 keys=np.round(raw,6);_,first,inv=np.unique(keys,axis=0,return_index=True,return_inverse=True);v=raw[first];f=inv[faces]
 assert not np.any((f[:,0]==f[:,1])|(f[:,1]==f[:,2])|(f[:,2]==f[:,0]))
 edges,counts=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[counts==1]
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(n,axis=1);assert areas.min()>1e-10;n/=areas[:,None]
 np.savez_compressed(H/'ridge-source.npz',vertices=v,triangles=f,panels=np.array(panels),boundary=boundary)
 qv,qf,qm=load(H/'backingq-mesh.json.gz');pv,pf,pm=load(H/'backingv-mesh.json.gz')
 report=dict(result='CURRENT_RIDGE_GEOMETRY_INSPECTED',pid=os.getpid(),scene_objects=[dict(name=o.name,type=o.type) for o in bpy.data.objects],vertices=len(v),triangles=len(f),boundary_edges=len(boundary),nonmanifold_edges=int((counts>2).sum()),bounds_m=[v.min(0).tolist(),v.max(0).tolist()],surface_normals_z_percentiles=np.percentile(n[:,2],[0,10,25,50,75,90,100]).tolist(),query_triangles=len(qf),physical_triangles=len(pf),render_partitions=meta)
 (H/'source-inspection.json').write_text(json.dumps(report,indent=2));return {k:x for k,x in report.items() if k!='render_partitions'}
