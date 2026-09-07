"""Standalone source FBX readback and added-face collision controls; no scene changes."""
from pathlib import Path
import copy
import importlib.util
import json
import math
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'gates/cliff-transition'
spec = importlib.util.spec_from_file_location('_transition_fbx', ROOT / 'scripts/game/canopy_fbx.py')
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
p = json.loads((ROOT / 'scripts/game/environment_cliff_transition.json').read_text(encoding='utf-8'))
source = ROOT / p['source_directory']
manifest = json.loads((source / 'manifest.json').read_text(encoding='utf-8'))
bindings = json.loads((ROOT / 'gates/mcp/ef3-transition-inspect-1/result.json').read_text(encoding='utf-8'))['bindings']
rows, controls = [], []
for row in manifest['rows']:
    asset = F.parse(source / (row['name'] + '.fbx'))
    old = F.parse(ROOT / p['source_geometry_directory'] / (row['name'] + '.fbx'))
    expected = np.load(source / (row['name'] + '.npz'))
    assert asset['model'] == asset['geometry'] == row['name']
    assert np.array_equal(asset['faces'], expected['faces'])
    assert np.array_equal(asset['corner_normals'], old['corner_normals'])
    error = float(np.max(np.abs(asset['vertices_cm'] - expected['verts'].astype(float) * 100)))
    assert error < .003 and asset['uv_count'] == 1 and asset['unit_scale'] == float(np.float32(.01)) * 100
    assert asset['material_slots'] == ['mountainside', 'Transition_Limestone']
    assert np.all(asset['material_indices'][:row['original_triangles']] == 0)
    assert np.all(asset['material_indices'][row['original_triangles']:] == 1)
    normals = asset['corner_normals']
    normal_error = float(np.max(np.abs(np.linalg.norm(normals, axis=1) - 1)))
    assert np.isfinite(normals).all() and normal_error < 2e-6
    points = expected['verts'][expected['faces'][row['original_triangles']:]].astype(float)
    cross = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    lengths = np.linalg.norm(cross, axis=1)
    normals = cross / lengths[:, None]
    centers = points.mean(axis=1)
    eligible = np.flatnonzero((abs(normals[:, 2]) > .8) & (centers[:, 2] < 7))
    assert len(eligible)
    chosen = eligible[np.argmax(lengths[eligible])]
    point = centers[chosen] * [100, -100, 100]
    normal = normals[chosen] * [1, -1, 1]
    binding = next(b for b in bindings if b['mesh'].endswith('.' + row['name']))
    controls.append({'name': row['name'], 'source_added_face': int(chosen), 'source_area_m2': float(lengths[chosen] / 2), 'component': binding['component'], 'point_cm': point.tolist(), 'start_cm': (point + normal * 100).tolist(), 'end_cm': (point - normal * 100).tolist()})
    rows.append({'name': row['name'], 'triangles': len(asset['faces']), 'indices_exact': True, 'normal_vectors_exact_v1': True, 'position_error_cm': error, 'normal_length_error': normal_error, 'material_roles_exact': True, 'unit_scale': asset['unit_scale'], 'axes': asset['axes']})
result = {'result': 'CLIFF_TRANSITION_V2_FBX_READBACK_PASS', 'native_imported': False, 'rows': rows}
for name, value in [('fbx-v2-readback.json', result), ('bridge-positive-controls.json', {'controls': controls})]:
    path = WORK / name
    assert not path.exists(), 'Preserve prior receipt'
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')
views = json.loads((ROOT / 'docs/audits/2026-09-06-pass2-exit/views/manifest.json').read_text(encoding='utf-8-sig'))
args = copy.deepcopy(views['views'][0]['arguments'])
args['captureTransform']['location'] = {'x': 10900, 'y': -4500, 'z': 170}
args['captureTransform']['rotation'] = {'yaw': math.degrees(math.atan2(-300, 1000)), 'pitch': math.degrees(math.atan2(230, math.hypot(1000, 300))), 'roll': 0}
(WORK / 'bridge-view-arguments.json').write_text(json.dumps(args, indent=2), encoding='utf-8')
print(json.dumps(result))
