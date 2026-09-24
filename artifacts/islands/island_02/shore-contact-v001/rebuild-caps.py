"""Retriangulate planar sector closures after the shared wall outline changes."""
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

def ring(edges):
    adj={}
    for a,b in edges:
        adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
    assert all(len(v)==2 for v in adj.values())
    route=[min(adj)];prev=None
    while True:
        nxt=next(v for v in adj[route[-1]] if v!=prev)
        if nxt==route[0]:break
        assert nxt not in route
        prev=route[-1];route.append(nxt)
    assert len(route)==len(adj)
    return route

def rebuild(o,old_vertices,new_vertices,centre,columns=(0,144)):
    old=o.data;f=np.array([tuple(p.vertices) for p in old.polygons],np.int32)
    uv=np.array([tuple(x.uv) for x in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
    mi=np.array([p.material_index for p in old.polygons],np.int32);sm=np.array([p.use_smooth for p in old.polygons],bool)
    oldxy=old_vertices[:,:2].astype(float)*[1,-1]-centre;theta=np.arctan2(oldxy[:,1],oldxy[:,0])
    masks=[np.all((abs(theta-theta[col*232])<1e-6)[f],axis=1) for col in columns]
    caps=np.logical_or.reduce(masks);keep=~caps
    assert all(m.sum()>100 for m in masks)
    if len(masks)==2:assert not np.any(masks[0]&masks[1])
    original_normals=np.array([tuple(n.vector) for n in old.corner_normals],np.float32).reshape(-1,3,3)
    assert len(old.uv_layers)==1
    nf=f[keep];nuv=uv[keep];nmi=mi[keep];nsm=sm[keep]
    xy=new_vertices[:,:2].astype(float)*[1,-1]-centre;chart=np.c_[np.linalg.norm(xy,axis=1),new_vertices[:,2]]
    edges=np.sort(np.concatenate([nf[:,[0,1]],nf[:,[1,2]],nf[:,[2,0]]]),axis=1)
    unique,count=np.unique(edges,axis=0,return_counts=True);assert np.all(count<=2);open_edges=unique[count==1]
    cap_rows=[]
    for col,mask in zip(columns,masks):
        at=abs(theta-theta[col*232])<1e-6;boundary=ring(open_edges[np.all(at[open_edges],axis=1)].tolist());coords=chart[boundary]
        if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:
            boundary.reverse();coords=chart[boundary]
        cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True)
        assert len(cv)==len(coords) and all(len(x)==1 for x in orig),'Closure outline crosses or merges vertices'
        mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])]
        cap=np.array(boundary)[mapped[tris]];assert len(cap)==len(boundary)-2
        role=int(np.bincount(mi[mask]).argmax());nf=np.vstack([nf,cap]);nuv=np.concatenate([nuv,(chart[cap]/8).astype(np.float32)])
        nmi=np.r_[nmi,np.full(len(cap),role,np.int32)];nsm=np.r_[nsm,np.zeros(len(cap),bool)]
        cap_rows.append(dict(column=col,old_triangles=int(mask.sum()),new_triangles=len(cap),boundary_vertices=len(boundary)))
    assert len(nf)==len(f),'Same closed boundary and original vertices must retain triangle count'
    mesh=bpy.data.meshes.new(old.name+'_Reprofiled');mesh.from_pydata(new_vertices.tolist(),[],nf.tolist());mesh.update()
    for mat in old.materials:mesh.materials.append(mat)
    mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',nuv.ravel())
    mesh.polygons.foreach_set('material_index',nmi);mesh.polygons.foreach_set('use_smooth',nsm)
    attr=old.attributes.get('sharp_edge')
    if attr:
        flags={tuple(sorted(e.vertices)):bool(attr.data[e.index].value) for e in old.edges}
        mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',np.array([flags.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    area=min(p.calc_area() for p in bm.faces);volume=bm.calc_volume(signed=True)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and area>1e-10 and volume>0,(o.name,area,volume)
    bm.to_mesh(mesh);bm.free();mesh.update();o.data=mesh
    assert np.array_equal(np.array([tuple(v.co) for v in mesh.vertices],np.float32),new_vertices)
    # Recalculation may reverse closure winding. Every preserved face, corner UV and role stays exact.
    read_f=np.array([tuple(p.vertices) for p in mesh.polygons],np.int32)
    read_uv=np.array([tuple(x.uv) for x in mesh.uv_layers.active.data],np.float32).reshape(-1,3,2)
    assert np.array_equal(read_f[:keep.sum()],f[keep]) and np.array_equal(read_uv[:keep.sum()],uv[keep])
    assert np.array_equal(np.array([p.material_index for p in mesh.polygons])[:keep.sum()],mi[keep])
    preserved_normals=np.array([tuple(n.vector) for n in mesh.corner_normals],np.float32).reshape(-1,3,3)
    # Some existing sector boundaries share smooth-normal groups with the hidden cap.
    # Keep their authored exterior shading explicitly when the cap's triangulation changes.
    preserved_normals[:keep.sum()]=original_normals[keep]
    mesh.normals_split_custom_set(preserved_normals.reshape(-1,3).tolist());mesh.update()
    actual_normals=np.array([tuple(n.vector) for n in mesh.corner_normals],np.float32).reshape(-1,3,3)[:keep.sum()]
    normal_error=float(np.max(np.abs(actual_normals-original_normals[keep])))
    assert normal_error<1e-5,('Visible face normals changed',o.name,normal_error)
    return dict(closures=cap_rows,noncap_topology_uv_materials_exact=True,noncap_maximum_corner_normal_component_error=normal_error,minimum_area_m2=area,volume_m3=volume)
