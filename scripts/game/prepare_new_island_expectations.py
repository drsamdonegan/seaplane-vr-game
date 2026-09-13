"""Extract host-side verification JSON from the Blender-verified source arrays; no scene edits."""
from pathlib import Path
import hashlib
import json
import numpy as np

root=Path(__file__).resolve().parents[2]
p=json.loads((root/'scripts/game/new_island.json').read_text())
directory=root/p['source_directory'];report=json.loads((directory/'manifest.json').read_text())
assert hashlib.sha256(Path(report['source']).read_bytes()).hexdigest()==report['source_sha256']
result={}
for mesh in report['meshes']:
    path=directory/(mesh['name']+'.npz');data=np.load(path)
    result[mesh['name']]=dict(vertices_cm=data['unreal_vertices_cm'].tolist(),triangles=len(data['triangles']),source_array_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
target=directory/'native-expectations.json';payload=json.dumps(result,separators=(',',':'))+'\n'
if target.exists():assert target.read_text()==payload,'Retain differing verification output'
else:target.write_text(payload,encoding='utf-8')
print(json.dumps(dict(result='EXPECTED_COORDINATES_READY',meshes=len(result),sha256=hashlib.sha256(target.read_bytes()).hexdigest())))
