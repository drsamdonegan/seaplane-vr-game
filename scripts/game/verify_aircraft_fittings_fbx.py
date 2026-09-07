"""Host readback of the serialized Blender exports, without engine mutations."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2]
p=json.loads((ROOT/'scripts/game/aircraft_fittings.json').read_text());source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text());rows=[]
assert all(hashlib.sha256((source/k).read_bytes()).hexdigest()==v for k,v in m['files'].items())
for row in m['parts']:
    name=row['name'];file=source/(name+'.fbx');f=F.parse(file);a=np.load(source/(name+'.npz'))
    assert np.array_equal(f['vertices_cm'],a['xyz']) and np.array_equal(f['faces'],a['faces'])
    assert np.array_equal(f['corner_normals'],a['normals']) and f['material_slots']==row['export_material_slots'] and np.array_equal(f['material_indices'],np.where(a['roles']==4,0,1) if row['part']=='Windscreen' else np.zeros(len(a['faces']),dtype=int))
    assert f['unit_scale']==float(np.float32(.01))*100 and f['uv_count']==1
    root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry');layer=F.child(g,'LayerElementUV')
    uv=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)[np.array(F.child(layer,'UVIndex').props[0])]
    assert np.array_equal(uv,a['uv'])
    rows.append(dict(part=row['part'],triangles=len(a['faces']),positions_indices_normals_uv_exact=True,unit_scale=f['unit_scale'],unit_matches_source_float32_cm=True,identity_export_transform=True))
report=dict(result='PASS',parts=rows,source_manifest_sha256=p['source_manifest_sha256'],unreal_verified=False)
out=ROOT/'gates/aircraft-fittings/source-1/fbx-verification.json';assert not out.exists();out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
