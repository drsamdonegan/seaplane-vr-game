"""Verify the four serialized crown meshes before native import."""
from pathlib import Path
import importlib.util,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_broadleaf_fbx',ROOT/'scripts/game/canopy_fbx.py');F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
p=json.loads((ROOT/'scripts/game/broadleaf_forest.json').read_text());source=ROOT/p['source_directory'];manifest=json.loads((source/'manifest.json').read_text());rows=[]
for row in manifest['lods']:
    file=source/(row['name']+'.fbx');asset=F.parse(file);data=np.load(source/(row['name']+'.npz'))
    assert asset['model']==asset['geometry']==row['name'] and asset['uv_count']==1
    assert np.array_equal(asset['faces'],data['faces'])
    assert np.array_equal(asset['corner_normals'],data['normals'][data['loops']])
    assert np.array_equal(asset['material_indices'],data['roles']) and asset['material_slots']==row['materials']
    error=float(np.max(np.abs(asset['vertices_cm']-data['xyz'].astype(float)*100)));assert error<.00005
    raw,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));geometry=next(o for o in F.child(raw,'Objects').elems if o.id==b'Geometry');layer=F.child(geometry,'LayerElementUV')
    values=np.asarray(F.child(layer,'UV').props[0]).reshape(-1,2);indices=np.asarray(F.child(layer,'UVIndex').props[0]);assert np.array_equal(values[indices],data['uv0'][data['loops']])
    rows.append(dict(name=row['name'],triangles=len(asset['faces']),positions_max_error_cm=error,indices_uvs_normals_roles_exact=True))
out=ROOT/'gates/forest-source/fbx-verification.json';assert not out.exists();out.write_text(json.dumps(dict(result='PASS',lods=rows,native_imported=False),indent=2)+'\n');print(json.dumps(dict(result='PASS',lods=len(rows))))
