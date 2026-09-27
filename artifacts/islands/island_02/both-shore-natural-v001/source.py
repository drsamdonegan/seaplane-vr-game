from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('arch-continuity-v001')/'DriftwoodCove_ArchContinuity01.blend'
BASE='9d67657d98db078be0b0a2c689e93388b844708e4cecaa5ac427b5931626e5d7'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 assert sha(P)==BASE and not bpy.data.is_dirty;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);n=arr(m.polygons,'normal',3)
 eligible=(abs(v[:,0])<70)&(v[:,1]<-170)&(v[:,1]>-252)&(v[:,2]<4)&(v[:,2]>-25)
 chosen=np.flatnonzero(np.all(eligible[f],axis=1)&np.isin(mat,[1,3])&(n[:,2]>.05));ids=np.unique(f[chosen]);mapping=np.full(len(v),-1,np.int32);mapping[ids]=np.arange(len(ids));faces=mapping[f[chosen]]
 np.savez_compressed(H/'current-bank.npz',vertices=v[ids],faces=faces,global_vertices=ids,global_faces=chosen,materials=mat[chosen],normals=n[chosen])
 r=dict(result='CURRENT_COMPACT_BANK_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(v),faces=len(f),crop_vertices=len(ids),crop_faces=len(chosen),uvs=[x.name for x in m.uv_layers],colors=[x.name for x in m.color_attributes],matrix_world=[list(row) for row in o.matrix_world],clean=not bpy.data.is_dirty)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def inspect_normals():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 d=np.load(H/'current-bank.npz');m=bpy.data.objects['SM_Island02_Continuous69'].data;n=arr(m.corner_normals,'vector',3).reshape(-1,3,3)[d['global_faces']];v=d['vertices'];f=d['faces'];counts=np.bincount(f.ravel(),minlength=len(v));sums=np.zeros((len(v),3));np.add.at(sums,f.ravel(),n.reshape(-1,3));avg=sums/np.maximum(counts[:,None],1);avg/=np.maximum(np.linalg.norm(avg,axis=1)[:,None],1e-20);dots=np.einsum('ijk,ijk->ij',n,avg[f]);angles=np.degrees(np.arccos(np.clip(dots,-1,1)));region=(abs(v[:,0])<28)&(-v[:,1]>218)&(-v[:,1]<237);chosen=np.any(region[f],axis=1);worst=np.argsort(angles[chosen].max(1))[-20:];ids=np.flatnonzero(chosen)[worst]
 np.savez_compressed(H/'bank-normals.npz',normals=n)
 r=dict(result='BANK_CUSTOM_NORMALS_INSPECTED',custom_normals=m.has_custom_normals,max_corner_disagreement_deg=float(angles[chosen].max()),p95_corner_disagreement_deg=float(np.percentile(angles[chosen],95)),worst=[dict(centre=v[f[i]].mean(0).tolist(),angle=float(angles[i].max())) for i in ids]);(H/'normal-inspection.json').write_text(json.dumps(r,indent=2));return r
def restore_failed_author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and sha(P)==BASE
 m=bpy.data.objects['SM_Island02_Continuous69'].data;p=np.load(H/'flank-proposal.npz');v=arr(m.vertices,'co',3);assert np.array_equal(v[p['global_vertices']],p['vertices'])
 r=dict(result='UNSAVED_OWNED_NORMAL_ENCODING_ATTEMPT_RESTORED',pid=os.getpid(),source_sha256=BASE);bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;(H/'author01-restored.json').write_text(json.dumps(r));return r
