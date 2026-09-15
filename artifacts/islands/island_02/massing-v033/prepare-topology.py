"""Pin all eighteen meshes to the qualified cap repair or exact V32 topology."""
from pathlib import Path
import json,runpy,numpy as np
HERE=Path(__file__).parent
fingerprint=runpy.run_path(str(HERE.parent/'shore-contact-v001/topology.py'))['fingerprint']
manifest=json.loads((HERE/'manifest.json').read_text())
cap={r['name']:r for r in json.loads((HERE.parent/'inner-face-v003/export-manifest.json').read_text())['meshes']}
prior=json.loads((HERE.parent/'massing-v032/topology-expectations.json').read_text())['meshes']
proof={}
assert not (HERE/'topology-expectations.json').exists()
for row in manifest['meshes']:
    d=np.load(HERE/(row['name']+'.npz'))
    p=fingerprint([(d['unreal_vertices_cm'],d['triangles'])])
    assert p['triangles']==row['triangles']
    if row['name'] in cap:
        assert p['unoriented_triangle_positions_sha256']==cap[row['name']]['triangle_positions_sha256']
    else:
        assert p==prior[row['name']]
    row['triangle_positions_sha256']=p['unoriented_triangle_positions_sha256'];proof[row['name']]=p
(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(HERE/'topology-expectations.json').write_text(json.dumps(dict(result='CANONICAL18_TOPOLOGY_PINNED',source_sha256=manifest['source_sha256'],qualified_inner_face3_exact=True,remaining_v32_16_exact=True,meshes=proof),indent=2)+'\n')
print(json.dumps(dict(result='CANONICAL18_TOPOLOGY_PINNED',meshes=len(proof),qualified_inner_face3_exact=True,remaining_v32_16_exact=True)))
