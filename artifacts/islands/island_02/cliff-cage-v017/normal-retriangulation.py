"""Two diagnosed slivers: flip internal diagonals, keep every vertex.

This recipe is deliberately scoped to the exact saved failure. The seam itself is
not flipped. Both triangles retain one original parent and existing UV values.
"""
from pathlib import Path
import numpy as np,runpy,json
H=Path(__file__).parent

def run(d,name):
    v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'].copy();uv=d['uv'].copy();parents=d['parents']
    if name=='SM_Island02_Sector_04':
        old=np.array([[107105,107104,107093],[107104,107092,107093]],np.int32)
        new=np.array([[107105,107104,107092],[107105,107092,107093]],np.int32)
        parent=38423;old_edge=(107093,107104);new_edge=(107092,107105)
    elif name=='SM_Island02_Sector_05':
        old=np.array([[146271,146270,146262],[146271,146262,146261]],np.int32)
        new=np.array([[146270,146262,146261],[146270,146261,146271]],np.int32)
        parent=60665;old_edge=(146262,146271);new_edge=(146261,146270)
    else:return d
    ids=np.array([np.flatnonzero(np.all(f==tri,axis=1)).item() for tri in old]);assert np.all(parents[ids]==parent)
    verts=np.unique(old);assert np.all(np.any(v[verts]!=ref[verts],axis=1))
    seam_fn=runpy.run_path(str(H/'refine.py'))['uv_seams'];before_seams=seam_fn(f,uv)
    assert old_edge not in before_seams
    if name.endswith('04'):assert (107104,107105) in before_seams
    # New diagonal must not already occur elsewhere in the mesh.
    assert not np.any(np.any(f==new_edge[0],axis=1)&np.any(f==new_edge[1],axis=1))
    def cross(x,tri):return np.cross(x[tri[:,1]]-x[tri[:,0]],x[tri[:,2]]-x[tri[:,0]])
    oc=cross(v.astype(float),old);nc=cross(v.astype(float),new)
    ro=cross(ref.astype(float),old);rn=cross(ref.astype(float),new)
    assert np.all(nc@oc.T>0) and np.all(rn@ro.T>0)
    old_area=np.linalg.norm(oc,axis=1)*.5;new_area=np.linalg.norm(nc,axis=1)*.5
    def quality(tris,area):
        xyz=v[tris].astype(float);length_sq=np.sum((xyz-np.roll(xyz,-1,axis=1))**2,axis=2)
        return 2*area/length_sq.max(axis=1)
    old_quality=quality(old,old_area);new_quality=quality(new,new_area)
    assert new_area.min()>1e-10 and new_quality.min()>old_quality.min()*2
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
    report=dict(result='DIAGNOSED_INTERNAL_DIAGONAL_RETRIANGULATED',name=name,faces=ids.tolist(),parent=parent,old=old.tolist(),new=new.tolist(),old_areas_m2=old_area.tolist(),new_areas_m2=new_area.tolist(),old_shape_quality=old_quality.tolist(),new_shape_quality=new_quality.tolist(),four_vertex_plane_residual_m=plane_error,all_vertices_exact=True,original_parent_exact=True,uv_values_and_seam_set_exact=True,reference_and_render_winding_positive=True)
    (H/(name+'-normal-retriangulation.json')).write_text(json.dumps(report,indent=2)+'\n')
    return result
