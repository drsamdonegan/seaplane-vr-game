"""Independent saved-array comparison: original points, fixed field and protected faces."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent;P=H.with_name('cliff-cage-v029');S=H.with_name('cliff-cage-v033')
q=json.loads((H/'config.json').read_text());r=json.loads((H/'adaptive-report.json').read_text());parents=np.array([x['parent'] for x in r['groups']]);rows=[]
assert (H/'surface-field.py').read_bytes()==(S/'surface-field.py').read_bytes()
assert q['surface_patch']==json.loads((S/'config.json').read_text())['surface_patch']
for sector in (4,5):
    name=f'SM_Island02_Sector_{sector:02d}'
    with np.load(H/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
    with np.load(P/(name+'.npz')) as pack:p={k:pack[k] for k in pack.files}
    with np.load(S/(name+'.npz')) as pack:s={k:pack[k] for k in pack.files}
    v=d['blender_vertices_m'];n=len(p['blender_vertices_m']);assert np.array_equal(v[:n],s['blender_vertices_m'])
    if sector==5:
        assert all(np.array_equal(d[k],p[k]) for k in p);rows.append(dict(name=name,all_arrays_exact29=True));continue
    changed=np.any(v[:n]!=p['blender_vertices_m'],axis=1);y=-p['blender_vertices_m'][:,1];z=p['blender_vertices_m'][:,2];lo,hi,bottom,top=q['surface_patch']['bounds'];outside=(y<lo)|(y>hi)|(z<bottom)|(z>top);assert not np.any(changed&outside)
    a=~np.isin(d['parent_faces'],parents);b=~np.isin(p['parent_faces'],parents);assert np.array_equal(d['parent_faces'][a],p['parent_faces'][b])
    f=d['triangles'][a];oldf=p['triangles'][b];uv=d['uv'][a];olduv=p['uv'][b];match=np.zeros(len(f),bool);rotations=0
    for k in range(3):
        same=np.all(f==np.roll(oldf,k,axis=1),axis=1);assert np.array_equal(uv[same],np.roll(olduv,k,axis=1)[same]);match|=same
        if k:rotations+=int(same.sum())
    assert match.all() and np.array_equal(d['roles'][a],p['roles'][b])
    surface=runpy.run_path(str(H/'surface-field.py'));new=v[n:];coords=np.c_[-new[:,1],new[:,2]].astype(float);back=d['parent29_surface_vertices'][n:];expected=surface['evaluate'](q,coords,back[:,0],np.ones(len(new))).astype(np.float32);assert np.array_equal(new[:,0],expected)
    xy=p['stable_chart'][:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m'];retained=(u>-7.2)&(u<.5)&(z>19.7)&(z<22.5);assert not np.any(changed&retained)
    rows.append(dict(name=name,original_positions_exact33=n,new_vertices_sample_same33_field=len(new),outside_patch_original_positions_exact=True,retained28_ledge_original_positions_exact=True,outside_parent_patches_oriented_faces_uv_roles_exact=int(a.sum()),cyclic_orders_outside_rebuilt_groups=rotations))
result=dict(result='FIXED_FIELD_LOCAL_DELTA_PASS',source_sha256=hashlib.sha256((H/q['candidate']).read_bytes()).hexdigest(),field_byte_identical33=True,records=rows)
(H/'local-delta-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
