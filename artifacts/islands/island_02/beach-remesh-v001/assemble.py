"""Merge the conforming patch into the untouched terrain and prove its depth bound."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;d=np.load(H/'terrain-before.npz');p=np.load(H/'patch-proposal.npz');c=json.loads((H/'design-config.json').read_text())
v=d['vertices'];f=d['faces'];ids=p['global_vertex_ids'];keep=np.ones(len(f),bool);keep[p['source_faces']]=False
mapping=np.concatenate([ids,np.arange(len(v),len(v)+len(p['vertices'])-len(ids))]).astype(np.int32)
new=np.concatenate([v,p['vertices'][len(ids):]]);new[ids]=p['vertices'][:len(ids)];faces=np.concatenate([f[keep],mapping[p['faces']]]);parents=np.concatenate([np.flatnonzero(keep),p['parents']]);materials=d['materials'][parents]
outside=np.unique(f[keep]);assert np.array_equal(new[outside],v[outside]),'Adjacent original geometry changed'
patch_start=int(keep.sum());affected=np.arange(patch_start,len(faces));changed=np.concatenate([np.flatnonzero(np.any(new[:len(v)]!=v,axis=1)),np.arange(len(v),len(new))])
# Check every original top face crossing the intended rectangle belongs to the patch.
q=v[f].astype(float);nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);tx=q[:,:,0];ty=-q[:,:,1];rect=c['protected_bed_rectangle_m']
cross=(tx.min(1)<=rect[1][0])&(tx.max(1)>=rect[0][0])&(ty.min(1)<=rect[1][1])&(ty.max(1)>=rect[0][1])&(nn[:,2]>0)&np.isin(d['materials'],[1,3]);assert not np.any(cross&keep)
q=new[faces[affected]].astype(float);tx=q[:,:,0];ty=-q[:,:,1];cross=(tx.min(1)<=rect[1][0])&(tx.max(1)>=rect[0][0])&(ty.min(1)<=rect[1][1])&(ty.max(1)>=rect[0][1]);maximum=float(q[cross,:,2].max());assert maximum<=c['protected_bed_ceiling_m']+1e-6
np.savez_compressed(H/'proposal.npz',vertices=new,faces=faces,materials=materials,parents=parents,affected_faces=affected,changed_vertices=changed,unchanged_face_count=patch_start)
r=dict(result='CONFORMING_TERRAIN_ASSEMBLED',vertices=len(new),triangles=len(faces),unchanged_triangles=patch_start,refined_triangles=len(affected),whole_channel_triangles=int(cross.sum()),whole_channel_maximum_z_m=maximum,outside_patch_vertices_exact=True,protected_rectangle_m=rect,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),patch_sha256=hashlib.sha256((H/'patch-proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
(H/'assembly-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
