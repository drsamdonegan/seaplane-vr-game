"""Independent read-only NPZ comparison against immediate art parent29."""
from pathlib import Path
import json,numpy as np,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v029')
def run():
    q=json.loads((H/'config.json').read_text());rows=[]
    for sector in (4,5):
        name=f'SM_Island02_Sector_{sector:02d}'
        with np.load(H/(name+'.npz')) as a,np.load(S/(name+'.npz')) as b:
            for key in ('triangles','uv','roles','parent_faces','before_vertices','stable_chart','top_values','common_cap_vertex_ids'):
                assert np.array_equal(a[key],b[key]),(name,key)
            v=a['blender_vertices_m'];old=b['blender_vertices_m'];changed=np.any(v!=old,axis=1)
            assert np.array_equal(v[:,1:],old[:,1:])
            lo,hi,bottom,top=q['surface_patch']['bounds'];outside=(-old[:,1]<lo)|(-old[:,1]>hi)|(old[:,2]<bottom)|(old[:,2]>top)
            assert not np.any(changed&outside)
            if sector==5:assert not changed.any() and np.array_equal(a['corner_normals_blender'],b['corner_normals_blender'])
            # Retained28 ledge3 region expressed in the original stable chart.
            xy=b['stable_chart'][:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m']
            retained=(u>-7.2)&(u<.5)&(old[:,2]>19.7)&(old[:,2]<22.5);assert not np.any(changed&retained)
            rows.append(dict(name=name,moved_vertices=int(changed.sum()),topology_uv_and_provenance_exact=True,y_z_exact=True,outside_patch_exact=True,retained28_ledge_exact=True))
    r=dict(result='IMMEDIATE_PARENT_DELTA_PASS',source_sha256=hashlib.sha256((H/q['candidate']).read_bytes()).hexdigest(),parent_sha256=q['immediate_parent_sha256'],records=rows)
    (H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':run()
