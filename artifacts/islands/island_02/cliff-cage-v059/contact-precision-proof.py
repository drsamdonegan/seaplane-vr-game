"""Predict first-hit ownership from the imported float32 centimetre geometry.

This does not read native hit results. It preserves the original ray and point,
and screens all 18 source arrays using the documented FBX unit conversion.
"""
from pathlib import Path
import hashlib, json
import numpy as np

H = Path(__file__).parent
S = H.with_name('massing-v035')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

data = json.loads((H / 'source-contact-rays.json').read_text())
ray = next(r for r in data['rays'] if r['label'] == 'SM_Island02_Sector_04-role0-1')
a = np.array(ray['start_m']) * 100
direction = np.array(ray['end_m']) * 100 - a
records, sources = [], []
for p in sorted(S.glob('SM_Island02_*.npz')):
    path = H / p.name if (H / p.name).exists() else p
    d = np.load(path)
    v = (d['blender_vertices_m'].astype(float) * [100, -100, 100]).astype(np.float32).astype(float)
    tri = v[d['triangles']]
    ids = np.flatnonzero(np.all(tri.max(1) >= np.minimum(a, a + direction) - 1e-9, axis=1) & np.all(tri.min(1) <= np.maximum(a, a + direction) + 1e-9, axis=1))
    x = tri[ids]; e1 = x[:, 1] - x[:, 0]; e2 = x[:, 2] - x[:, 0]
    cross = np.cross(direction, e2); det = np.einsum('ij,ij->i', e1, cross)
    valid = abs(det) > 1e-14; inv = np.zeros(len(det)); inv[valid] = 1 / det[valid]
    tv = a - x[:, 0]; u = np.einsum('ij,ij->i', tv, cross) * inv; q = np.cross(tv, e1)
    w = np.einsum('j,ij->i', direction, q) * inv; t = np.einsum('ij,ij->i', e2, q) * inv
    valid &= (u >= -1e-9) & (w >= -1e-9) & (u + w <= 1 + 1e-9) & (t >= 0) & (t <= 1)
    for k in np.flatnonzero(valid):
        records.append(dict(mesh=p.stem, face=int(ids[k]), parameter=float(t[k]), hit_cm=(a + t[k] * direction).tolist(), triangle_native_cm=x[k].tolist(), barycentric=[float(1-u[k]-w[k]), float(u[k]), float(w[k])]))
    sources.append(dict(mesh=p.stem, path=str(path), sha256=sha(path)))
records.sort(key=lambda r: r['parameter'])
assert len(sources) == 18 and len(records) == 2
assert [r['mesh'] for r in records] == ['SM_Island02_Sector_03', 'SM_Island02_Sector_04']
original = json.loads((H / 'contact-interface03-proof.json').read_text())
assert original['ray'] == ray and original['intersections'][0]['mesh'] == ray['mesh']
assert records[0]['parameter'] < records[1]['parameter']
out = dict(result='FLOAT32_CENTIMETRE_SOURCE_FIRST_HIT_OWNERSHIP', ray=ray,
           source_rays_sha256=sha(H/'source-contact-rays.json'),
           metre_proof_sha256=sha(H/'contact-interface03-proof.json'),
           intersections=records, sources=sources,
           expected_native_mesh=records[0]['mesh'],
           native_first_hit_separation_cm=float(np.linalg.norm(np.array(records[0]['hit_cm'])-records[1]['hit_cm'])),
           original_source_separation_cm=float(np.linalg.norm(np.array(original['intersections'][0]['hit_m'])-original['intersections'][1]['hit_m'])*100),
           scope='One unchanged ray has unique03 ownership after source vertices are quantized to the actual imported float32 centimetre representation; native CHECK must also find both exact triangles in the native meshes. No alternate owner or new distance tolerance is accepted.')
target = H / 'contact-precision-proof.json'
assert not target.exists()
target.write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('ray','sources','intersections')}))
