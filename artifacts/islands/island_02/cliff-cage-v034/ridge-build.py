"""Load and validate the read-only adaptive proposal before Blender source save."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent;P=H.with_name('cliff-cage-v029');S=H.with_name('cliff-cage-v033')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build():
    q=json.loads((H/'config.json').read_text());source=P/q['candidate'];assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
    proof=json.loads((H/'adaptive-report.json').read_text());quality=json.loads((H/'adaptive-quality.json').read_text());after=quality['proposed34']
    assert proof['cache_sha256']==sha(H/'adaptive-cache.npz') and proof['script_sha256']==sha(H/'adaptive-triangulation.py') and proof['field_sha256']==sha(H/'surface-field.py')==sha(S/'surface-field.py')
    assert not quality['nonmanifold_edge_count'] and not quality['bad_winding_edge_count'] and not after['source_area_guard_failures'] and not after['native_zero_area_faces']
    with np.load(H/'adaptive-cache.npz') as p:d={k:p[k] for k in p.files if k!='construction_smooth'};smooth=p['construction_smooth']
    with np.load(P/'SM_Island02_Sector_04.npz') as p:old={k:p[k] for k in p.files}
    with np.load(S/'SM_Island02_Sector_04.npz') as p:assert np.array_equal(d['blender_vertices_m'][:len(old['blender_vertices_m'])],p['blender_vertices_m'])
    parents=np.array([g['parent'] for g in proof['groups']]);untouched=~np.isin(d['parent_faces'],parents);before_untouched=~np.isin(old['parent_faces'],parents)
    assert np.array_equal(d['triangles'][untouched],old['triangles'][before_untouched]) and np.array_equal(d['uv'][untouched],old['uv'][before_untouched])
    assert np.array_equal(d['roles'][untouched],old['roles'][before_untouched])
    v=d['blender_vertices_m'].astype(float);f=d['triangles'];xyz=v[f];volume=float(np.einsum('ij,ij->i',xyz[:,0],np.cross(xyz[:,1],xyz[:,2])).sum()/6);assert volume>0
    capcount=int(d['common_cap_face_count']);assert np.array_equal(f[-capcount:],old['triangles'][-capcount:]) and np.array_equal(v[d['common_cap_vertex_ids']],old['blender_vertices_m'][old['common_cap_vertex_ids']])
    report=dict(result='ADAPTIVE_BEDDING_TRIANGULATION_BUILT',vertices=len(v),triangles=len(f),closed=True,volume_m3=volume,minimum_triangle_area_m2=after['minimum_source_area_m2'],added_vertices=proof['added_vertices'],added_triangles=proof['added_triangles'],all_original_positions_exact33=True,outside_parent_patch_topology_uv_roles_exact=int(untouched.sum()),preserved_shared_cap_faces=capcount,budget_stopped=proof['budget_stopped'],refinement_converged=proof['refinement_converged'],quality=quality)
    write(H/'build-result.json',report);return d,smooth,report
