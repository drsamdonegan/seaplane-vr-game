"""Correct only changed flat wall corners; preserve automatic normals outside them."""
import numpy as np
from pathlib import Path
import json
def run(mesh,vertices,faces,smooth,reference,capcount):
    automatic=np.array([tuple(x.vector) for x in mesh.corner_normals],np.float32).reshape(-1,3,3);sharp=np.array([e.use_edge_sharp for e in mesh.edges],bool)
    chosen=(~smooth)&np.any(np.any(vertices!=reference,axis=1)[faces],axis=1);chosen[-capcount:]=False;ids=np.flatnonzero(chosen)
    xyz=vertices.astype(float);n=np.cross(xyz[faces[ids,1]]-xyz[faces[ids,0]],xyz[faces[ids,2]]-xyz[faces[ids,0]]);length=np.linalg.norm(n,axis=1);assert np.all(length>0);n/=length[:,None]
    wanted=np.zeros_like(automatic);wanted[ids]=n[:,None,:];mesh.normals_split_custom_set(wanted.reshape(-1,3).tolist());mesh.update()
    actual=np.array([tuple(x.vector) for x in mesh.corner_normals],np.float32).reshape(-1,3,3)
    assert np.array_equal(actual[~chosen],automatic[~chosen]) and np.array_equal(sharp,np.array([e.use_edge_sharp for e in mesh.edges]))
    cn=actual[ids].astype(float);cn/=np.linalg.norm(cn,axis=2)[:,:,None];error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',cn,n),-1,1)))
    bad=np.flatnonzero(error.max(axis=1)>=.1)
    diagnostic=dict(mesh=mesh.name,chosen_faces=len(ids),failed_faces=len(bad),maximum_error_degrees=float(error.max()),rows=[dict(face=int(ids[k]),error_degrees=error[k].tolist(),wanted=n[k].tolist(),automatic=automatic[ids[k]].tolist(),actual=actual[ids[k]].tolist(),vertices=vertices[faces[ids[k]]].tolist()) for k in bad[:30]])
    (Path(__file__).parent/'normal-diagnostic.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    (Path(__file__).parent/(mesh.name+'-normal-diagnostic.json')).write_text(json.dumps(diagnostic,indent=2)+'\n')
    if len(bad):np.savez_compressed(Path(__file__).parent/'normal-stage.npz',vertices=vertices,faces=faces,smooth=smooth,reference=reference,capcount=capcount,sharp=sharp,automatic=automatic,actual=actual,chosen=chosen)
    assert not len(bad)
    return dict(corner_normals_blender=actual,explicit_flat_normal_faces=ids,report=dict(explicit_flat_faces=len(ids),maximum_geometric_normal_error_degrees=float(error.max()),unedited_corner_normals_exact=True,sharp_flags_exact=True))
