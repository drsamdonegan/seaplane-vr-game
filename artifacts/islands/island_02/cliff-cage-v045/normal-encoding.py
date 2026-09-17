"""Resolve custom-normal basis precision with orientation-preserving corner rotations."""
import bpy,numpy as np
def repair(mesh,v,f,uv,wanted,smooth,roles,sharp,selected):
 materials=list(mesh.materials);uvname=mesh.uv_layers.active.name;rotations=np.zeros(len(f),np.int32);attempts=[]
 def build(ff,uu,ww):
  m=bpy.data.meshes.new('NormalEncoding45');m.from_pydata(v.tolist(),[],ff.tolist());m.update()
  for mat in materials:m.materials.append(mat)
  m.uv_layers.new(name=uvname).data.foreach_set('uv',uu.ravel());m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',smooth);m.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in m.edges]));m.update();m.normals_split_custom_set(ww.reshape(-1,3).tolist());m.update();return m
 def error(m,ww):
  cn=np.array([tuple(c.vector) for c in m.corner_normals],np.float32).reshape(-1,3,3);an=cn[selected].astype(float);an/=np.linalg.norm(an,axis=2)[:,:,None];wn=ww[selected].astype(float);wn/=np.linalg.norm(wn,axis=2)[:,:,None];e=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',an,wn),-1,1))).max(1);return cn,e
 for iteration in range(4):
  cn,e=error(mesh,wanted);bad=selected[e>=.1]
  if not len(bad):return mesh,f,uv,wanted,cn,dict(rounds=attempts,corner_rotations=np.c_[np.flatnonzero(rotations),rotations[rotations!=0]].tolist(),maximum_smooth_encoding_error_degrees=float(e.max()))
  scores=[e[e>=.1]]
  for rotation in (1,2):
   ff=f.copy();uu=uv.copy();ww=wanted.copy();ff[bad]=np.roll(ff[bad],-rotation,axis=1);uu[bad]=np.roll(uu[bad],-rotation,axis=1);ww[bad]=np.roll(ww[bad],-rotation,axis=1);trial=build(ff,uu,ww);_,err=error(trial,ww);scores.append(err[np.isin(selected,bad)]);bpy.data.meshes.remove(trial)
  scores=np.stack(scores);chosen=scores.argmin(0);attempts.append(dict(iteration=iteration,bad_faces=bad.tolist(),scores_degrees=scores.T.tolist(),chosen_rotations=chosen.tolist()));assert np.any(chosen),attempts[-1]
  for rotation in (1,2):
   ids=bad[chosen==rotation];f[ids]=np.roll(f[ids],-rotation,axis=1);uv[ids]=np.roll(uv[ids],-rotation,axis=1);wanted[ids]=np.roll(wanted[ids],-rotation,axis=1);rotations[ids]=(rotations[ids]+rotation)%3
  old=mesh;mesh=build(f,uv,wanted);bpy.data.meshes.remove(old)
 raise AssertionError('Corner-order precision correction did not converge: '+repr(attempts))
