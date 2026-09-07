"""Standalone FBX readback of geometry, original UVs and the new trunk blend channel."""
from pathlib import Path
import importlib.util
import json
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pine_material_fbx',ROOT/'scripts/game/canopy_fbx.py')
F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
p=json.loads((ROOT/'scripts/game/pine_material_parity.json').read_text(encoding='utf-8'))
source=ROOT/p['source_directory'];manifest=json.loads((source/'manifest.json').read_text(encoding='utf-8'))
rows=[]
for row in manifest['lods']:
    file=source/(row['name']+'.fbx');asset=F.parse(file);data=np.load(source/(row['name']+'.npz'))
    assert asset['model']==asset['geometry']==row['name'] and asset['uv_count']==2
    assert np.array_equal(asset['faces'],data['faces'])
    assert np.array_equal(asset['corner_normals'],data['normals'][data['loops']])
    assert np.array_equal(asset['material_indices'],data['roles'])
    assert len(asset['material_slots'])==4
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
        uv_facts.append({'channel':i,'exact_source_corners':True,'min':uv.min(0).tolist(),'max':uv.max(0).tolist()})
    rows.append({'name':row['name'],'triangles':len(asset['faces']),'geometry_indices_normals_material_roles_exact':True,'position_error_cm':error,'uvs':uv_facts})
out=ROOT/'gates/pine-material-parity/fbx-readback.json';assert not out.exists()
out.write_text(json.dumps({'result':'PINE_MATERIAL_SOURCE_FBX_PASS','native_imported':False,'rows':rows},indent=2),encoding='utf-8')
print(json.dumps({'result':'PINE_MATERIAL_SOURCE_FBX_PASS','lods':len(rows)}))
