"""REJECTED radial-projection pilot. Use smooth-fit.py for the retained revision."""
import numpy as np
from mathutils import Vector

def fit(vertices,matrix,tree,q):
    v=np.asarray(vertices,dtype=np.float64);M=np.asarray(matrix);inv=np.linalg.inv(M[:3,:3]);out=v.copy();cut=q['preserve_above_local_z_m'];base=q['full_contact_local_z_m'];ids=np.flatnonzero(v[:,2]<cut)
    # Query the local foot of each vertical column, avoiding overhead cliff ledges.
    p=v[ids].copy();p[:,2]=base;world=p@M[:3,:3].T+M[:3,3];offset=np.zeros_like(world)
    anchor=M[:3,3]+M[:3,:3]@np.array([0,0,-.15]);near,n,_,_=tree.find_nearest(Vector(anchor));assert (Vector(anchor)-near).dot(n)<0,'Need an interior root anchor'
    for j,point in enumerate(world):
        closest,normal,face,distance=tree.find_nearest(Vector(point))
        assert closest is not None
        if (Vector(point)-closest).dot(normal)>0:
            direction=anchor-point;distance=np.linalg.norm(direction);direction/=distance
            hit,n,face,travel=tree.ray_cast(Vector(point),Vector(direction),float(distance))
            assert hit is not None,'Exterior foot must enter terrain before interior anchor'
            offset[j]=np.asarray(hit)-point+direction*q['bury_world_m']
    t=np.clip((v[ids,2]-base)/(cut-base),0,1);weight=1-t*t*(3-2*t)
    delta=offset*weight[:,None]
    assert np.linalg.norm(delta,axis=1).max(initial=0)<=q['maximum_displacement_world_m']
    out[ids]+=delta@inv.T
    assert np.array_equal(out[v[:,2]>=cut],v[v[:,2]>=cut])
    return out.astype(np.float32),dict(vertices_affected=int((np.linalg.norm(delta,axis=1)>1e-6).sum()),maximum_world_displacement_m=float(np.linalg.norm(delta,axis=1).max(initial=0)))

def update_normals(mesh,before,after,arr):
    """Preserve untouched corner normals; recompute normals only around changed roots."""
    old=arr(mesh.corner_normals,'vector',3,np.float32);loops=arr(mesh.loops,'vertex_index',1,np.int32)
    mesh.calc_loop_triangles();faces=arr(mesh.loop_triangles,'vertices',3,np.int32);polys=arr(mesh.loop_triangles,'polygon_index',1,np.int32)
    starts=arr(mesh.polygons,'loop_start',1,np.int32);totals=arr(mesh.polygons,'loop_total',1,np.int32)
    changed=np.linalg.norm(after-before,axis=1)>1e-7
    changed_faces=changed[faces].any(1)
    area=np.cross(after[faces[:,1]]-after[faces[:,0]],after[faces[:,2]]-after[faces[:,0]])
    # Imported trunks duplicate vertices at UV boundaries. Average by coincident position.
    root_faces=np.flatnonzero(changed_faces);root_vertices=np.unique(faces[root_faces]);_,groups=np.unique(np.round(after[root_vertices],5),axis=0,return_inverse=True)
    index=np.full(len(after),-1,np.int32);index[root_vertices]=groups;normal=np.zeros((groups.max(initial=-1)+1,3),float)
    for k in range(3):np.add.at(normal,index[faces[root_faces,k]],area[root_faces])
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-15)
    changed_polys=np.unique(polys[root_faces]);corner_ids=np.concatenate([np.arange(starts[p],starts[p]+totals[p]) for p in changed_polys])
    # A quad can include a corner on its other triangle. Keep that untouched normal.
    corner_ids=corner_ids[index[loops[corner_ids]]>=0];old[corner_ids]=normal[index[loops[corner_ids]]]
    mesh.vertices.foreach_set('co',after.ravel());mesh.update();mesh.normals_split_custom_set(old.tolist());mesh.update()
    a=np.linalg.norm(np.cross(before[faces[:,1]]-before[faces[:,0]],before[faces[:,2]]-before[faces[:,0]]),axis=1)
    b=np.linalg.norm(area,axis=1)
    return dict(changed_faces=int(changed_faces.sum()),new_degenerate_faces=int(((a>1e-10)&(b<=1e-10)).sum()),upper_corner_normals_preserved=True)
