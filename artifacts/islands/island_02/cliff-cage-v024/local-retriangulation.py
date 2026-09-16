"""Fresh measured diagonal repair, preserving positions and exact per-vertex UV values."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent
def run(d,name):
    plan=json.loads((H/'local-triangulation-plan.json').read_text());q=json.loads((H/'config.json').read_text())
    assert plan['source_sha256']==q['source_sha256'] and plan['control_sha256']==q['control_source']['sha256'] and not plan['remaining_bad_faces']
    if name not in plan['sections']:return d
    f=d['triangles'].copy();uv=d['uv'].copy();v=d['vertices'].astype(float);ref=d['reference_vertices'];seam_fn=runpy.run_path(str(H/'refine.py'))['uv_seams'];seams=seam_fn(f,uv);rows=[]
    def cross(a,t):return np.cross(a[t[:,1]]-a[t[:,0]],a[t[:,2]]-a[t[:,0]])
    for patch in plan['sections'][name]:
        vi=np.array(patch['vertex_ids']);assert np.array_equal(v[vi],patch['expected_positions']) and np.array_equal(ref[vi],patch['expected_reference'])
        old=np.array(patch['old']);new=np.array(patch['new']);ids=np.array([np.flatnonzero(np.all(f==tri,axis=1)).item() for tri in old]);assert np.all(d['parents'][ids]==patch['parent'])
        assert tuple(sorted(set(old[0])&set(old[1]))) not in seams
        a,b=sorted(set(new[0])&set(new[1]));assert not np.any(np.any(f==a,axis=1)&np.any(f==b,axis=1))
        nc=cross(v,new);rn=cross(ref,new);assert np.all(nc@cross(v,old).sum(0)>0) and np.all(rn@np.array(patch['original_parent_normal'])>0)
        assert np.linalg.norm(nc,axis=1).min()*.5>1e-10
        points=v[vi];_,_,axes=np.linalg.svd(points-points.mean(0));residual=float(np.max(abs((points-points.mean(0))@axes[-1])));assert residual<2e-5
        values={}
        for tri,tex in zip(old,uv[ids]):
            for vertex,value in zip(tri,tex):
                if int(vertex) in values:assert np.array_equal(values[int(vertex)],value)
                values[int(vertex)]=value.copy()
        f[ids]=new;uv[ids]=np.array([[values[int(x)] for x in tri] for tri in new]);rows.append(dict(parent=patch['parent'],old=old.tolist(),new=new.tolist(),plane_residual_m=residual))
    assert seam_fn(f,uv)==seams
    out=dict(d);out['triangles']=f;out['uv']=uv
    (H/(name+'-local-retriangulation.json')).write_text(json.dumps(dict(result='FRESH_MEASURED_DIAGONAL_REPAIR',repairs=rows,all_positions_reference_and_uv_values_exact=True,uv_seam_set_exact=True),indent=2)+'\n')
    return out
