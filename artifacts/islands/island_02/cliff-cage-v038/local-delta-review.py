from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v037')
def run():
    a=np.load(S/'SM_Island02_Sector_04.npz');b=np.load(H/'SM_Island02_Sector_04.npz');v=b['blender_vertices_m'];old=a['blender_vertices_m'];first=len(v)-len(a['retopology_vertex_source_faces'])
    for key in a.files:
        if key not in ('blender_vertices_m','corner_normals_blender','explicit_flat_normal_faces'):assert np.array_equal(a[key],b[key]),key
    assert np.array_equal(v[:first],old[:first]) and np.array_equal(v[:,1:],old[:,1:])
    boundary=a['retopology_boundary_vertices'];assert np.array_equal(v[boundary],old[boundary])
    changed=np.flatnonzero(np.any(v!=old,axis=1));assert np.all(changed>=first)
    f=b['triangles'];mask=np.ones(len(f),bool);mask[b['retopology_faces']]=False;assert np.array_equal(v[f[mask]],old[f[mask]])
    with np.load(S/'SM_Island02_Sector_05.npz') as c,np.load(H/'SM_Island02_Sector_05.npz') as d:assert c.files==d.files and all(np.array_equal(c[k],d[k]) for k in c.files)
    with (H/'DriftwoodCove_CliffCage.blend').open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
    r=dict(result='LOCAL_WEATHERING_DELTA_PASS',source_sha256=sha,moved_vertices=len(changed),maximum_displacement_m=float(abs(v-old).max()),preexisting_vertices_exact=first,untouched_faces_exact=int(mask.sum()),boundary_vertices_exact=len(boundary),all_y_z_indices_uv_roles_provenance_exact37=True,sector05_all_arrays_exact37=True)
    (H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
