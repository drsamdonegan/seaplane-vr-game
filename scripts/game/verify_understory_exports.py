"""Check understory export dimensions/UV/material/normal data independently of Blender."""
from pathlib import Path
import hashlib, json
import numpy as np
import canopy_fbx as F

ROOT = Path(__file__).resolve().parents[2]


def main():
    source = ROOT/'artifacts/environment/understory-v1/triangulated'
    manifest = json.loads((source/'manifest.json').read_text())
    for name, digest in manifest['files'].items():
        assert hashlib.sha256((source/name).read_bytes()).hexdigest() == digest
    rows = []
    for variant in manifest['variants']:
        for lod in variant['lods']:
            parsed = F.parse(source/(lod['name']+'.fbx'))
            assert len(parsed['faces']) == lod['triangles']
            assert parsed['material_slots'] == [variant['asset']] and parsed['uv_count'] == 1
            assert abs(parsed['unit_scale']-1) < 1e-6
            cm = parsed['vertices_cm']*[1,-1,1]
            error = float(np.max(np.abs(np.array([cm.min(0),cm.max(0)])-lod['bounds_unreal_cm'])))
            assert error < .0001
            normal_length = np.linalg.norm(parsed['corner_normals'],axis=1)
            assert np.isfinite(normal_length).all() and np.max(np.abs(normal_length-1)) < .001
            rows.append({'name':lod['name'],'triangles':lod['triangles'],'uv_channels':1,'bounds_error_cm':error,
                         'normal_length_error':float(np.max(np.abs(normal_length-1))), 'height_cm':float(cm[:,2].max()-cm[:,2].min())})
    target = ROOT/'gates/understory-source/export-verification.json'
    assert not target.exists()
    target.write_text(json.dumps(rows,indent=2)+'\n')
    print('Verified',len(rows),'FBX exports; maximum bound error cm',max(r['bounds_error_cm'] for r in rows))


if __name__ == '__main__':
    main()
