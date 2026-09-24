"""Read back paired faces/edges and preserved external caps from saved Blender data."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent
def run():
    manifest=json.loads((H/'manifest.json').read_text());source=Path(manifest['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    with source.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==manifest['source_sha256']
    closure=runpy.run_path(str(H/'shared-closure.py'));faces=[];edges=[];records=[]
    for i,name in enumerate(('SM_Island02_Sector_04','SM_Island02_Sector_05')):
        d=np.load(H/(name+'.npz'));o=bpy.data.objects[name];v=np.asarray([tuple(x.co) for x in o.data.vertices],np.float32);f=np.asarray([tuple(x.vertices) for x in o.data.polygons],np.int32)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
        count=int(d['common_cap_face_count']);cap=f[-count:];boundary=closure['ring'](cap)
        assert len(boundary)==int(d['cap_boundary_count'])
        face_map={}
        for t in cap:
            key=tuple(sorted(v[j].tobytes() for j in t));normal=np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]]);face_map[key]=normal
        assert len(face_map)==count;faces.append(face_map)
        edges.append({tuple(sorted((v[a].tobytes(),v[b].tobytes()))) for a,b in zip(boundary,np.roll(boundary,-1))})
        old=np.load(H.with_name('massing-v035')/(name+'.npz'));ov=old['blender_vertices_m'];of=old['triangles'];external=closure['masks'](name,of)[i];actual=f[external[d['parent_faces']]]
        assert np.array_equal(actual,of[external]) and np.array_equal(v[np.unique(actual)],ov[np.unique(actual)])
        orig=int(d['original_vertex_count']);assert np.array_equal(v[:orig,2],ov[:,2]) and np.array_equal(v[:orig][ov[:,2]<=3],ov[ov[:,2]<=3])
        records.append(dict(name=name,vertices=len(v),triangles=len(f),paired_cap_faces=count,common_boundary_edges=len(boundary),external_cap_faces_exact=len(actual),original_z_exact=True,original_below3m_exact=True))
    assert edges[0]==edges[1] and set(faces[0])==set(faces[1])
    dots=[float(np.dot(faces[0][k],faces[1][k])) for k in faces[0]];assert max(dots)<0
    result=dict(result='JOINED_CLIFF_SAVED_SOURCE_JOIN_PASS',source_sha256=manifest['source_sha256'],records=records,paired_cap_faces=len(faces[0]),exact_opposite_face_normals=True,paired_boundary_edges=len(edges[0]),both_external_pilot_caps_exact=True,scope='Exact saved mesh positions/topology and face winding. Does not establish generated-normal continuity or native visual acceptance.')
    (H/'source-join-review.json').write_text(json.dumps(result,indent=2)+'\n');return result
