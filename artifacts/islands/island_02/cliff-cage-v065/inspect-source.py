"""Read the qualified immediate parent through Blender MCP before mutation."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent.with_name('cliff-cage-v063');OUT=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')

def run():
    q=json.loads((H/'config.json').read_text());manifest=json.loads((H/'manifest.json').read_text());source=Path(manifest['source'])
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array'];cache={};now={};records=[]
    for o in bpy.data.objects:
        key=o.data.as_pointer()
        if key not in cache:cache[key]=G['signature'](o)
        now[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
    assert json.loads(json.dumps(now))==json.loads((source.parent/'source-readback.json').read_text())
    for row in manifest['records']:
        name=row['name'];o=bpy.data.objects[name];m=o.data;d=np.load(source.parent/(name+'.npz'))
        assert not o.modifiers and np.array_equal(np.asarray(o.matrix_world),np.eye(4))
        assert np.array_equal(a(m.vertices,'co',3,np.float32),d['blender_vertices_m'])
        assert np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),d['triangles'])
        assert np.array_equal(np.array([tuple(x.vector) for x in m.corner_normals],np.float32).reshape(-1,3,3),d['corner_normals_blender'])
        records.append(dict(name=name,vertices=len(m.vertices),triangles=len(m.polygons),saved_normals_exact=True))
    result=dict(result='SAVED63_INSPECTED_FOR_VOLUME65',pid=os.getpid(),source=str(source),source_sha256=manifest['source_sha256'],objects=len(now),plants=822,records=records,unchanged=True)
    (OUT/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result
