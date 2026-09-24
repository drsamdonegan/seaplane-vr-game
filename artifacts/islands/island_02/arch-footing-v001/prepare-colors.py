"""Independently derive expected source POINT colours from refinement provenance."""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001')
q=np.load(H/'proposal-closed.npz');base=np.load(P/'expected-colors.npz')['vertex_rgba'];old=np.load(P/'terrain-before.npz')['faces'];f=q['faces'];refined=q['refined_faces'];parents=q['parent'];bary=q['barycentric']
values=np.zeros((len(q['vertices']),4),np.float32);values[:len(base)]=base
derived=np.einsum('ijk,ikl->ijl',bary,base[old[parents[refined]]]).astype(np.float32);mask=f[refined]>=len(base);values[f[refined][mask]]=derived[mask]
assert len(np.unique(f[refined][mask]))==len(values)-len(base)
np.savez_compressed(H/'expected-colors.npz',vertex_rgba=values)
print(json.dumps(dict(result='SHALLOW_CORNER_EXPECTED_POINT_COLORS_PREPARED',vertices=len(values),original_vertices=len(base))))
