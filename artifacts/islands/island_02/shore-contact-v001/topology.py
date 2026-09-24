"""Order-independent triangle position proof, including corrected cap connectivity."""
import hashlib,struct
def fingerprint(parts):
    triangles=[]
    for vertices,faces in parts:
        points=[tuple(float(x) for x in p) for p in vertices]
        triangles.extend(tuple(sorted(points[int(i)] for i in face)) for face in faces)
    triangles.sort();h=hashlib.sha256()
    for triangle in triangles:h.update(struct.pack('<9f',*(x for p in triangle for x in p)))
    return dict(triangles=len(triangles),unoriented_triangle_positions_sha256=h.hexdigest())

def source_proof():
    from pathlib import Path
    import bpy,numpy as np,json,runpy
    root=Path('C:/Users/User/Desktop/seaplane-vr-game');out=Path(__file__).parent
    e=json.loads((out/'export-manifest.json').read_text());source=out/'DriftwoodCove_ShoreContact.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==e['source_sha256']
    G=runpy.run_path(str(root/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'));rows={}
    for row in e['meshes']:
        m=bpy.data.objects[row['name']].data
        vertices=G['array'](m.vertices,'co',3,np.float32)*np.array([100,-100,100],np.float32)
        faces=G['array'](m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        rows[row['name']]=fingerprint([(vertices,faces)])
        old=np.load(root/'artifacts/islands/island_02/massing-v030'/(row['name']+'.npz'))
        prior=fingerprint([(old['blender_vertices_m']*np.array([100,-100,100],np.float32),old['triangles'])])
        assert rows[row['name']]['triangles']==prior['triangles'] and rows[row['name']]!=prior
    r=dict(result='REPAIRED_TOPOLOGY_SOURCE_PROOF',source_sha256=e['source_sha256'],meshes=rows)
    (out/'topology-expectations.json').write_text(json.dumps(r,indent=2)+'\n')
    e['topology_expectations_sha256']=hashlib.sha256((out/'topology-expectations.json').read_bytes()).hexdigest()
    (out/'export-manifest.json').write_text(json.dumps(e,indent=2)+'\n')
    return dict(result=r['result'],meshes=len(rows),all_differ_from_original_connectivity=True)
