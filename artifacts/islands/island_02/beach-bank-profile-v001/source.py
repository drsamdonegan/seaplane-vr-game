from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 b=json.loads((H/'baseline.json').read_text())['production'];p=Path(b['source']['source']);assert sha(p)==b['source']['sha256'];assert not bpy.data.is_dirty
 bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);n=arr(m.polygons,'normal',3)
 eligible=(abs(v[:,0])<70)&(v[:,1]<-170)&(v[:,1]>-252)&(v[:,2]<4)&(v[:,2]>-25)
 chosen=np.flatnonzero(np.all(eligible[f],axis=1)&np.isin(mat,[1,3])&(n[:,2]>.05));ids=np.unique(f[chosen]);mapping=np.full(len(v),-1,np.int32);mapping[ids]=np.arange(len(ids));faces=mapping[f[chosen]]
 assert len(chosen)>1000 and np.all(faces>=0)
 np.savez_compressed(H/'current-bank.npz',vertices=v[ids],faces=faces,global_vertices=ids,global_faces=chosen,materials=mat[chosen],normals=n[chosen])
 r=dict(result='CURRENT_BANK_SOURCE_INSPECTED',pid=os.getpid(),source=str(p),sha256=sha(p),scene_objects=len(bpy.context.scene.objects),terrain_vertices=len(v),terrain_faces=len(f),crop_vertices=len(ids),crop_faces=len(chosen),selection='Upward facing sand/seabed whole triangles: abs(x)<70m, local y170..252m, z-25..4m; Blender local Y is negative.',bounds=[v[ids].min(axis=0).tolist(),v[ids].max(axis=0).tolist()],matrix_world=[list(row) for row in o.matrix_world],materials=[x.name for x in m.materials],clean=not bpy.data.is_dirty)
 assert r['terrain_vertices']==1525888 and r['terrain_faces']==3049728 and r['clean'];(H/'inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
