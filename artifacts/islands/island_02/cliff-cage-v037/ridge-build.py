"""Load the validated bedding-aligned replacement for a saved Blender revision."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v036')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build():
    q=json.loads((H/'config.json').read_text());p=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and sha(p)==q['immediate_parent_sha256']
    proof=json.loads((H/'retopology-report.json').read_text());assert proof['source_sha256']==sha(p) and proof['cache_sha256']==sha(H/'retopology-cache.npz') and proof['script_sha256']==sha(H/'retopology.py') and proof['field_sha256']==sha(H/'surface-field.py') and proof['config_sha256']==sha(H/'config.json')
    assert not proof['source_area_failures'] and not proof['native_zero_faces'] and not proof['nonmanifold_edges'] and not proof['bad_winding_edges']
    with np.load(H/'retopology-cache.npz') as pack:d={k:pack[k] for k in pack.files if k!='construction_smooth'};smooth=pack['construction_smooth']
    old=np.load(S/'SM_Island02_Sector_04.npz');assert np.array_equal(d['blender_vertices_m'][:len(old['blender_vertices_m'])],old['blender_vertices_m'])
    r=dict(result='BEDDING_ALIGNED_RETOPOLOGY_BUILT',vertices=len(d['blender_vertices_m']),triangles=len(d['triangles']),closed=True,volume_m3=proof['volume_m3'],minimum_triangle_area_m2=proof['minimum_source_area_m2'],added_vertices=proof['new_vertices'],added_triangles=-proof['net_triangle_reduction'],all_existing_positions_exact36=True,exact_interface_edges=proof['boundary_vertices'],untouched_faces_exact=proof['unmodified_faces_exact'],uv_policy='Only rebuilt faces use continuous local Y/Z projection at8metres per tile; outside face UVs exact36. Old seam discontinuities measured and archived.')
    (H/'build-result.json').write_text(json.dumps(r,indent=2)+'\n');return d,smooth,r
