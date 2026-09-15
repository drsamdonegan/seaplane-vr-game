"""Pin actual triangle connectivity, not just unchanged vertex positions."""
from pathlib import Path
import json,runpy,numpy as np
HERE=Path(__file__).parent;Q=HERE.parent/'shore-contact-v001'
fingerprint=runpy.run_path(str(Q/'topology.py'))['fingerprint']
manifest=json.loads((HERE/'manifest.json').read_text());qualified=json.loads((Q/'topology-expectations.json').read_text())['meshes']
proof={}
for row in manifest['meshes']:
    d=np.load(HERE/(row['name']+'.npz'))
    p=fingerprint([(d['unreal_vertices_cm'],d['triangles'])]);assert p['triangles']==row['triangles']
    if row['name'] in qualified:assert p==qualified[row['name']]
    row['triangle_positions_sha256']=p['unoriented_triangle_positions_sha256'];proof[row['name']]=p
(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(HERE/'topology-expectations.json').write_text(json.dumps(dict(result='CANONICAL18_TOPOLOGY_PINNED',source_sha256=manifest['source_sha256'],qualified10_exact=True,meshes=proof),indent=2)+'\n')
print(json.dumps(dict(result='CANONICAL18_TOPOLOGY_PINNED',meshes=len(proof),qualified10_exact=True)))
