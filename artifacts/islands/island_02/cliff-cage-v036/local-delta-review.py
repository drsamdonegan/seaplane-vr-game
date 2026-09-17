"""Independent saved array proof: only bounded X changes on the34 topology."""
from pathlib import Path
import json,numpy as np,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035')
def run():
    q=json.loads((H/'config.json').read_text());records=[]
    for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
        with np.load(S/(name+'.npz')) as d:old={k:d[k] for k in d.files}
        with np.load(H/(name+'.npz')) as d:now={k:d[k] for k in d.files}
        if name.endswith('05'):
            assert old.keys()==now.keys() and all(np.array_equal(old[k],now[k]) for k in old);records.append(dict(name=name,all_arrays_exact35=True));continue
        a=old['blender_vertices_m'];b=now['blender_vertices_m'];assert a.shape==b.shape and np.array_equal(a[:,1:],b[:,1:])
        changed=np.any(a!=b,axis=1);lo,hi,bottom,top=q['surface_patch']['bounds'];inside=(-a[:,1]>=lo)&(-a[:,1]<=hi)&(a[:,2]>=bottom)&(a[:,2]<=top);assert not np.any(changed&~inside)
        assert np.array_equal(a[now['common_cap_vertex_ids']],b[now['common_cap_vertex_ids']])
        differences=[]
        for i,(of,nf) in enumerate(zip(old['triangles'],now['triangles'])):
            if np.array_equal(of,nf):assert np.array_equal(old['uv'][i],now['uv'][i]);continue
            valid=[r for r in (1,2) if np.array_equal(np.roll(of,-r),nf) and np.array_equal(np.roll(old['uv'][i],-r,axis=0),now['uv'][i])];assert len(valid)==1;differences.append(dict(face=i,cyclic_rotation=valid[0]))
        excluded={'blender_vertices_m','corner_normals_blender','explicit_flat_normal_faces','triangles','uv'}
        for key in old:
            if key not in excluded:assert np.array_equal(old[key],now[key]),key
        records.append(dict(name=name,vertices=len(b),triangles=len(now['triangles']),added_vertices=0,added_triangles=0,vertices_moved=int(changed.sum()),max_displacement_m=float(np.linalg.norm(a-b,axis=1).max()),outside_patch_exact=True,all_y_z_exact=True,shared_caps_exact=True,all_other_provenance_arrays_exact=True,oriented_topology_uv_exact=True,cyclic_rotations=differences))
    with (H/'DriftwoodCove_CliffCage.blend').open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    r=dict(result='EXPANDED_FIELD_LOCAL_DELTA_PASS',source_sha256=sha,records=records);(H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));return r
if __name__=='__main__':run()
