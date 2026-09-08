"""Compare the native rendered crown's geometry, roles, UVs and normals."""
from pathlib import Path
import gzip,hashlib,importlib.util,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_broadleaf_native_compare',ROOT/'scripts/game/verify_pine_material_native.py');V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
p=json.loads((ROOT/'scripts/game/broadleaf_forest.json').read_text());source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text());rows=[]
for lod in range(4):
    folder=ROOT/'gates/mcp'/('broadleaf-readback-'+str(lod));receipt=json.loads((folder/'result.json').read_text());file=folder/'render.json.gz';assert receipt['result']=='BROADLEAF_READBACK'+str(lod)+'_PASS' and receipt['readback']['sha256']==hashlib.sha256(file.read_bytes()).hexdigest()
    payload=json.loads(gzip.decompress(file.read_bytes()));assert payload['lod']==lod and payload['source_manifest_sha256']==hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest()
    sections=[];roles=[]
    for section in payload['sections']:
        vertices=np.asarray(section['vertices']);indices=np.asarray(section['indices']);triangles=vertices[indices].reshape(-1,3,8);sections.append(triangles);roles.extend([section['slot']]*len(triangles))
    data=np.load(source/(m['lods'][lod]['name']+'.npz'));rows.append(dict(lod=lod,**V.compare(data,np.concatenate(sections),np.asarray(roles),'render')))
out=ROOT/'gates/forest-native/render-verification.json';assert not out.exists();out.write_text(json.dumps(dict(result='PASS',lods=rows,tangents_verified=False,material_appearance_accepted=False,AAA_accepted=False),indent=2)+'\n');print(json.dumps(dict(result='PASS',lods=rows)))
