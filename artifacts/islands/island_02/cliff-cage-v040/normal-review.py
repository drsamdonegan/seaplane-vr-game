"""Read actual saved geometric flat normals; no claim of old control-plane alignment."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent
def run():
    m=json.loads((H/'manifest.json').read_text());p=Path(m['source']);assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==m['source_sha256'];records=[]
    for row in m['records']:
        d=np.load(H/(row['name']+'.npz'));mesh=bpy.data.objects[row['name']].data;v=np.array([tuple(x.co) for x in mesh.vertices],np.float32);f=np.array([tuple(x.vertices) for x in mesh.polygons]);cn=np.array([tuple(x.vector) for x in mesh.corner_normals],np.float32).reshape(-1,3,3)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles']) and np.array_equal(cn,d['corner_normals_blender'])
        ids=d['explicit_flat_normal_faces'];xyz=v.astype(float);n=np.cross(xyz[f[ids,1]]-xyz[f[ids,0]],xyz[f[ids,2]]-xyz[f[ids,0]]);n/=np.linalg.norm(n,axis=1)[:,None]
        normal=cn[ids].astype(float);length=np.linalg.norm(normal,axis=2);assert length.min()>.5;normal/=length[:,:,None];error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',normal,n),-1,1)));assert error.max()<.1
        records.append(dict(name=row['name'],selected_faces=len(ids),maximum_saved_geometric_normal_error_degrees=float(error.max()),all_saved_corner_normals_exact=True))
    result=dict(result='SAVED_GEOMETRIC_FLAT_NORMALS_PASS',source_sha256=m['source_sha256'],records=records,old_control_plane_alignment_claimed=False)
    (H/'source-normal-review.json').write_text(json.dumps(result,indent=2)+'\n');return result
