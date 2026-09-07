"""Read actual five-slot FBX exports without launching an engine or editing assets."""
from pathlib import Path
import hashlib, importlib.util, json, sys
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pine_cluster_fbx',ROOT/'scripts/game/canopy_fbx.py')
F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
p=json.loads((ROOT/'scripts/game/pine_cluster_source.json').read_text())
source=ROOT/p['candidate_directory'];work=ROOT/p['work_directory']
manifest=json.loads((source/'manifest.json').read_text())
assert manifest['result']=='SOURCE_CLUSTER_EXPORTED'
assert hashlib.sha256((ROOT/p['source_blend']).read_bytes()).hexdigest()==p['source_sha256']
for name,digest in manifest['files'].items():
    assert hashlib.sha256((source/name).read_bytes()).hexdigest()==digest,name
rows=[]
for row in manifest['lods']:
    file=source/(row['name']+'.fbx');asset=F.parse(file);data=np.load(source/(row['name']+'.npz'))
    assert asset['model']==asset['geometry']==row['name'] and asset['uv_count']==2
    assert np.array_equal(asset['faces'],data['faces'])
    assert np.array_equal(asset['corner_normals'],data['normals'][data['loops']])
    assert np.array_equal(asset['material_indices'],data['roles'])
    assert asset['material_slots']==manifest['material_slots']
    assert np.bincount(asset['material_indices'],minlength=5).tolist()==row['triangles_by_role']
    error=float(np.max(np.abs(asset['vertices_cm']-data['xyz'].astype(float)*100)))
    assert error<.00005 and asset['unit_scale']==float(np.float32(.01))*100
    raw,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file))
    geometry=next(o for o in F.child(raw,'Objects').elems if o.id==b'Geometry')
    layers=[e for e in geometry.elems if e.id==b'LayerElementUV']
    uv_facts=[]
    for i,layer in enumerate(layers):
        values=np.asarray(F.child(layer,'UV').props[0]).reshape(-1,2)
        indices=np.asarray(F.child(layer,'UVIndex').props[0])
        uv=values[indices]
        assert np.array_equal(uv,data['uv'+str(i)][data['loops']])
        uv_facts.append(dict(channel=i,exact_source_corners=True,min=uv.min(0).tolist(),max=uv.max(0).tolist()))
    rows.append(dict(name=row['name'],triangles=len(asset['faces']),geometry_indices_normals_material_roles_exact=True,
                     material_slots=asset['material_slots'],position_error_cm=error,uvs=uv_facts))
out=work/'fbx-readback.json';assert not out.exists()
out.write_text(json.dumps(dict(result='PINE_CLUSTER_SOURCE_FBX_PASS',native_imported=False,rows=rows),indent=2))
print(json.dumps(dict(result='PINE_CLUSTER_SOURCE_FBX_PASS',lods=len(rows))))
