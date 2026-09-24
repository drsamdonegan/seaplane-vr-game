"""Apply measured, position-bound internal diagonal repairs for this source only."""
from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent
def run(d,name):
    plan=json.loads((H/'normal-repair-plan.json').read_text());assert plan['source_sha256']==json.loads((H/'config.json').read_text())['source_sha256']
    if name not in plan['sections']:return d
    v=d['vertices'].astype(float);ref=d['reference_vertices'];f=d['triangles'].copy();uv=d['uv'].copy();parents=d['parents'];seam_fn=runpy.run_path(str(H/'refine.py'))['uv_seams'];seams=seam_fn(f,uv);reports=[]
    def cross(x,t):return np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]])
    for patch in plan['sections'][name]:
        vi=np.array(patch['vertex_ids']);assert np.array_equal(v[vi],patch['expected_positions']) and np.array_equal(ref[vi],patch['expected_reference'])
        old=np.array(patch['old'],np.int32);new=np.array(patch['new'],np.int32);ids=np.array([np.flatnonzero(np.all(f==tri,axis=1)).item() for tri in old]);assert np.all(parents[ids]==patch['parent'])
        assert tuple(sorted(patch['edge'])) not in seams
        added=tuple(sorted(set(new[0])&set(new[1])));assert not np.any(np.any(f==added[0],axis=1)&np.any(f==added[1],axis=1))
        oc=cross(v,old);nc=cross(v,new);ro=cross(ref,old);rn=cross(ref,new);assert np.all(nc@oc.T>0) and np.all(rn@ro.T>0)
        old_area=np.linalg.norm(oc,axis=1)*.5;new_area=np.linalg.norm(nc,axis=1)*.5
        def quality(tris,area):
            xyz=v[tris];return 2*area/np.sum((xyz-np.roll(xyz,-1,axis=1))**2,axis=2).max(axis=1)
        gain=float(quality(new,new_area).min()/quality(old,old_area).min());assert new_area.min()>1e-10 and gain>2
        points=v[vi];_,_,axes=np.linalg.svd(points-points.mean(axis=0));plane_error=float(np.max(abs((points-points.mean(axis=0))@axes[-1])));assert plane_error<2e-5
        values={}
        for face,face_uv in zip(old,uv[ids]):
            for vertex,value in zip(face,face_uv):
                vertex=int(vertex)
                if vertex in values:assert np.array_equal(values[vertex],value)
                values[vertex]=value.copy()
        f[ids]=new;uv[ids]=np.array([[values[int(x)] for x in tri] for tri in new])
        reports.append(dict(old=old.tolist(),new=new.tolist(),parent=int(patch['parent']),shape_quality_gain=gain,quad_plane_error_m=plane_error,vertices_reference_and_uv_values_exact=True))
    assert seam_fn(f,uv)==seams
    out=dict(d);out['triangles']=f;out['uv']=uv;(H/(name+'-normal-retriangulation.json')).write_text(json.dumps(dict(result='POSITION_BOUND_INTERNAL_DIAGONAL_REPAIR',name=name,repairs=reports,uv_seam_set_exact=True),indent=2)+'\n');return out
