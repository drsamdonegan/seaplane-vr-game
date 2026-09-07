"""Independent binary export checks; scene acceptance still requires Unreal pixels."""
from pathlib import Path
import json
import numpy as np
import canopy_fbx as F

ROOT = Path(__file__).resolve().parents[2]


def main():
    source = ROOT / 'artifacts/environment/shore-rocks-v1'
    manifest = json.loads((source / 'manifest.json').read_text())
    rows = []
    for asset in manifest['assets']:
        for lod in asset['lods']:
            value = F.parse(source / (lod['name'] + '.fbx'))
            xyz = value['vertices_cm'] * [1, -1, 1]
            assert len(value['faces']) == lod['triangles']
            assert value['material_slots'] == [asset['source']] and value['uv_count'] == 1
            # Blender stores scale_length as float32: .01 becomes .009999999776.
            assert abs(value['unit_scale'] - 1) < 1e-6
            error = float(np.max(np.abs(np.array([xyz.min(0), xyz.max(0)]) - lod['bounds_unreal_cm'])))
            assert error < .005
            vertices, faces = value['vertices_cm'], value['faces']
            geom = np.cross(vertices[faces[:, 1]]-vertices[faces[:, 0]], vertices[faces[:, 2]]-vertices[faces[:, 0]])
            dot = (geom * value['corner_normals'].reshape(-1, 3, 3).mean(1)).sum(1)
            rows.append({'name': lod['name'], 'triangles': len(faces), 'uv_channels': value['uv_count'],
                         'bounds_error_cm': error, 'nonpositive_winding_normal_faces': int((dot <= 0).sum()),
                         'unit_scale': value['unit_scale'], 'axes': value['axes']})
    out = ROOT / 'docs/audits/2026-09-07-shore-rocks/fbx-preflight.json'
    out.write_text(json.dumps(rows, indent=2) + '\n')
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
