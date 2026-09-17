"""Independent replacement-disk proof, including new UVs and per-vertex provenance."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v036')
def run():
    old=np.load(S/'SM_Island02_Sector_04.npz');d=np.load(H/'SM_Island02_Sector_04.npz');b=np.load(H/'boundary-survey.npz');mask=b['selected_faces'];ids=d['retopology_faces'];out=np.ones(len(d['triangles']),bool);out[ids]=False;f=d['triangles'];v=d['blender_vertices_m'];ov=old['blender_vertices_m'];n=len(ov)
    assert np.array_equal(v[:n],ov)
    for key in ('triangles','uv','roles','parent_faces'):assert np.array_equal(d[key][out],old[key][~mask]),key
    assert np.array_equal(d['common_cap_vertex_ids'],old['common_cap_vertex_ids']) and np.array_equal(v[d['common_cap_vertex_ids']],ov[old['common_cap_vertex_ids']])
    new=f[ids];edges=np.sort(np.concatenate([new[:,[0,1]],new[:,[1,2]],new[:,[2,0]]]),axis=1);e,c=np.unique(edges,axis=0,return_counts=True);assert {tuple(x) for x in e[c==1]}=={tuple(x) for x in b['boundary_edges']}
    assert np.all(c<=2)
    scale=json.loads((H/'config.json').read_text())['retopology']['uv_metres_per_tile'];expected=np.stack([-v[new,1],v[new,2]],axis=2)/scale;error=float(abs(expected-d['uv'][ids]).max());assert error<=2e-6
    pf=d['retopology_vertex_source_faces'];weights=d['retopology_vertex_source_barycentric'];assert len(pf)==len(v)-n and np.max(abs(weights.sum(1)-1))<1e-8
    for key in ('before_vertices','stable_chart','top_values','parent29_surface_vertices'):
        assert np.array_equal(d[key][:n],old[key])
        a=old[key][old['triangles'][pf]];interp=np.einsum('ij,ijk->ik',weights,a) if a.ndim==3 else np.einsum('ij,ij->i',weights,a);assert np.array_equal(d[key][n:],interp),key
    with np.load(S/'SM_Island02_Sector_05.npz') as a,np.load(H/'SM_Island02_Sector_05.npz') as c:assert a.files==c.files and all(np.array_equal(a[k],c[k]) for k in a.files)
    with (H/'DriftwoodCove_CliffCage.blend').open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
    r=dict(result='CONSTRAINED_RETOPOLOGY_LOCAL_DELTA_PASS',source_sha256=sha,old_positions_exact=len(ov),untouched_faces_exact=int(out.sum()),removed_faces=int(mask.sum()),new_faces=len(ids),triangle_reduction=len(old['triangles'])-len(f),exact_boundary_edges=len(b['boundary_edges']),new_uv_max_error=error,new_uv_metres_per_tile=scale,per_vertex_canonical_provenance_exact=True,sector05_all_arrays_exact36=True,geometry_difference_scope='New disk replaces selected faces; every pre-existing vertex remains exact. New interior positions are blended to the old boundary. New continuous UV projection is limited to rebuilt faces.')
    (H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
