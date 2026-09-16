"""One diagnosed seam-adjacent sliver: flip its internal diagonal, keep every vertex.

This recipe is deliberately scoped to the exact saved failure. The seam itself is
not flipped. Both triangles retain one original parent and existing UV values.
"""
from pathlib import Path
import numpy as np,runpy,json
H=Path(__file__).parent

def run(d,name):
    if name!='SM_Island02_Sector_04':return d
    v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'].copy();uv=d['uv'].copy();parents=d['parents']
    old=np.array([[107105,107104,107093],[107104,107092,107093]],np.int32)
    new=np.array([[107105,107104,107092],[107105,107092,107093]],np.int32)
    ids=np.array([np.flatnonzero(np.all(f==tri,axis=1)).item() for tri in old]);assert np.all(parents[ids]==38423)
    verts=np.unique(old);assert np.all(np.any(v[verts]!=ref[verts],axis=1))
    seam_fn=runpy.run_path(str(H/'refine.py'))['uv_seams'];before_seams=seam_fn(f,uv)
    assert (107093,107104) not in before_seams and (107104,107105) in before_seams
    # New diagonal must not already occur elsewhere in the mesh.
    assert not np.any(np.any(f==107105,axis=1)&np.any(f==107092,axis=1))
    def cross(x,tri):return np.cross(x[tri[:,1]]-x[tri[:,0]],x[tri[:,2]]-x[tri[:,0]])
    oc=cross(v.astype(float),old);nc=cross(v.astype(float),new)
    ro=cross(ref.astype(float),old);rn=cross(ref.astype(float),new)
    assert np.all(nc@oc.T>0) and np.all(rn@ro.T>0)
    old_area=np.linalg.norm(oc,axis=1)*.5;new_area=np.linalg.norm(nc,axis=1)*.5
    assert new_area.min()>old_area.min()*10 and new_area.min()>1e-10
    points=v[verts].astype(float);center=points.mean(axis=0);_,_,axes=np.linalg.svd(points-center)
    plane_error=float(np.max(abs((points-center)@axes[-1])))
    assert plane_error<2e-5
    values={}
    for face,face_uv in zip(old,uv[ids]):
        for vertex,value in zip(face,face_uv):
            vertex=int(vertex)
            if vertex in values:assert np.array_equal(values[vertex],value)
            values[vertex]=value.copy()
    f[ids]=new;uv[ids]=np.array([[values[int(x)] for x in tri] for tri in new])
    assert seam_fn(f,uv)==before_seams
    result=dict(d);result['triangles']=f;result['uv']=uv
    report=dict(result='DIAGNOSED_INTERNAL_DIAGONAL_RETRIANGULATED',name=name,faces=ids.tolist(),parent=38423,old=old.tolist(),new=new.tolist(),old_areas_m2=old_area.tolist(),new_areas_m2=new_area.tolist(),four_vertex_plane_residual_m=plane_error,all_vertices_exact=True,original_parent_exact=True,uv_values_and_seam_set_exact=True,reference_and_render_winding_positive=True)
    (H/(name+'-normal-retriangulation.json')).write_text(json.dumps(report,indent=2)+'\n')
    return result
