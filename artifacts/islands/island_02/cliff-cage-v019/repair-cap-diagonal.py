"""Replace one cap ear shortcut with a spoke through the actual boundary corner.

The same coordinate-bound change is applied to both sides of the shared cap.
No cap vertex moves. Direct tests include the previously intersecting wall face
even when it now shares the boundary vertex, rather than relying on that exclusion.
"""
import numpy as np
def hits(a,b):
    result=[];e1=b[1]-b[0];e2=b[2]-b[0]
    for k in range(3):
        start=a[k];direction=a[(k+1)%3]-start;p=np.cross(direction,e2);det=np.dot(e1,p)
        if abs(det)<np.finfo(float).eps*np.linalg.norm(e1)*np.linalg.norm(e2)*np.linalg.norm(direction)*10:continue
        tvec=start-b[0];u=np.dot(tvec,p)/det;q=np.cross(tvec,e1);w=np.dot(direction,q)/det;t=np.dot(e2,q)/det
        if u>=0 and w>=0 and u+w<=1 and 1e-5<t<1-1e-5:result.append(dict(edge=k,t=float(t),barycentric=[float(1-u-w),float(u),float(w)]))
    return result

def run(d,name):
    v=d['blender_vertices_m'].astype(float);f=d['triangles'].copy();uv=d['uv'].copy();ci=d['common_cap_vertex_ids'];a,b,c,e=map(int,ci[[138,140,139,3776]])
    expected=np.array([[49.650123596191406,-191.42572021484375,32.326133728027344],[49.6593017578125,-191.4145050048828,32.18174362182617],[49.64970016479492,-191.4145050048828,32.28947448730469],[50.2471923828125,-192.09576416015625,32.]])
    assert np.array_equal(v[[a,b,c,e]],expected)
    ids=np.flatnonzero(np.any(f==a,axis=1)&np.any(f==b,axis=1));assert len(ids)==2 and np.all(ids>=len(f)-int(d['common_cap_face_count']));old=f[ids].copy()
    assert {frozenset(t) for t in old}=={frozenset((a,b,c)),frozenset((a,b,e))}
    assert not np.any(np.any(f==c,axis=1)&np.any(f==e,axis=1))
    new=np.array([[c,a,e],[c,e,b]],np.int32)
    def cross(t):return np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    oc=cross(old);nc=cross(new)
    if np.dot(nc.sum(0),oc.sum(0))<0:new=new[:,[0,2,1]];nc=cross(new)
    assert np.all(nc@oc.T>0) and np.linalg.norm(nc,axis=1).min()*.5>1e-10
    values={}
    for tri,coords in zip(old,uv[ids]):
        for vertex,value in zip(tri,coords):
            vertex=int(vertex)
            if vertex in values:assert np.array_equal(values[vertex],value)
            values[vertex]=value.copy()
    f[ids]=new;uv[ids]=np.array([[values[int(x)] for x in tri] for tri in new])
    direct=[]
    if name.endswith('05'):
        wall=1572;assert np.array_equal(d['triangles'][wall],[337,48053,48054])
        for triangle in new:
            assert not hits(v[f[wall]],v[triangle]) and not hits(v[triangle],v[f[wall]])
            direct.append(dict(wall_face=wall,cap_triangle=triangle.tolist(),proper_crossings=0,shared_vertex_exclusion_disabled=True))
    out=dict(d);out['triangles']=f;out['uv']=uv
    return out,dict(name=name,result='SHARED_CAP_EAR_DIAGONAL_REPAIRED',old=old.tolist(),new=new.tolist(),common_cap_ordinals=[138,140,139,3776],all_positions_exact=True,uv_values_exact=True,positive_orientation=True,direct_wall_checks=direct)
