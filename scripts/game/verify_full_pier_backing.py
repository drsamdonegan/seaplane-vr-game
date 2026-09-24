"""Compare every oriented native backing triangle with the frozen FBX."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from verify_pier_lightmap_exports import geometry
from verify_pier_lightmap_native import matched

ROOT = Path(__file__).resolve().parents[2]


def main(output):
    profile_file = ROOT / 'scripts/game/continuous_cliff_native.json'
    profile = json.loads(profile_file.read_text(encoding='utf-8'))
    source = ROOT / profile['backing_repair_source']
    fbx = source / (profile['backing_repair_name'] + '.fbx')
    manifest = json.loads((source / 'manifest.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(fbx.read_bytes()).hexdigest() == manifest['fbx_sha256']
    source_mesh, _ = geometry(fbx, allow_unmaterialed=True)
    wanted = source_mesh['vertices_cm'][source_mesh['faces']] * [1, -1, 1]
    receipt = json.loads((Path(profile['backing_readback']) / 'result.json').read_text(encoding='utf-8'))
    assert receipt['result'] == 'CONTINUOUS_CLIFF_COLLISION_READ_PASS'
    triangles = []
    for chunk in receipt['backing_readback']:
        for key in ['positions', 'indices']:
            assert hashlib.sha256(Path(chunk[key]).read_bytes()).hexdigest() == chunk[key + '_sha256']
        vertices = np.fromfile(chunk['positions'], np.float32).reshape(-1, 3)
        indices = np.fromfile(chunk['indices'], np.uint32).reshape(-1, 3)
        assert len(vertices) == chunk['vertices'] and len(indices) == chunk['triangles']
        triangles.append(vertices[indices])
    expected, observed = matched(wanted, np.concatenate(triangles))
    error = float(abs(expected - observed).max())
    assert len(expected) == manifest['triangles'] and error < .02
    result = dict(result='PASS', triangles=len(expected), position_error_cm=error,
                  oriented_topology=True, fbx_sha256=manifest['fbx_sha256'],
                  native_readback=receipt['backing_readback'],
                  scope='Every native render triangle matches the frozen source backing; separate collision rays remain required.')
    destination = ROOT / output
    assert not destination.exists()
    destination.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    profile.update(backing_transport_verified=True, backing_transport_verification=output)
    profile_file.write_text(json.dumps(profile, indent=2) + '\n', encoding='utf-8')
    print({key: value for key, value in result.items() if key != 'native_readback'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    main(parser.parse_args().output)
