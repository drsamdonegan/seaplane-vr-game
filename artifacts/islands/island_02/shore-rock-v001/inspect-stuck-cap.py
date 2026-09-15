"""Flip inverted low closure diagonals; leave upper caps and exterior faces untouched."""
import bpy,bmesh,numpy as np
def rebuild(o,old_vertices,new_vertices,centre,columns=(0,144)):
    assert np.array_equal(old_vertices,new_vertices)
    old=o.data;v=old_vertices;f=np.array([tuple(p.vertices) for p in old.polygons],np.int32)
    uv=np.array([tuple(x.uv) for x in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
    mi=np.array([p.material_index for p in old.polygons],np.int32);sm=np.array([p.use_smooth for p in old.polygons],bool)
    normals=np.array([tuple(n.vector) for n in old.corner_normals],np.float32).reshape(-1,3,3)
    xy=v[:,:2]*[1,-1]-centre;theta=np.arctan2(xy[:,1],xy[:,0]);chart=np.c_[np.linalg.norm(xy,axis=1),v[:,2]]
    new=f.copy();changed=set();records=[]
    for col in columns:
        angle=theta[col*232];at=abs(theta-angle)<1e-6;cap=np.all(at[f],axis=1)
        low=cap&(v[f,2].max(1)<=12.0001)
        desired=np.array([-np.sin(angle),-np.cos(angle),0])*(1 if col==144 else -1)
        def orient(t):return float(np.dot(np.cross(v[t[1]].astype(float)-v[t[0]],v[t[2]].astype(float)-v[t[0]]),desired))
        initial=[int(i) for i in np.flatnonzero(low) if orient(new[i])<-1e-8]
        flips=[]
        for attempt in range(300):
            bad=[int(i) for i in np.flatnonzero(low) if orient(new[i])<-1e-8]
            if not bad:break
            progress=False
            for i in bad:
                t=new[i]
                for k in range(3):
                    a,b=int(t[k]),int(t[(k+1)%3]);op=int(t[(k+2)%3])
                    neighbours=np.flatnonzero(np.isin(new,[a,b]).sum(1)==2)
                    if len(neighbours)!=2:continue
                    j=int(next(x for x in neighbours if x!=i))
                    if not low[j]:continue
                    other=int(next(x for x in new[j] if x not in (a,b)))
                    if any(np.isin(new,[op,other]).sum(1)==2):continue
                    candidates=[np.array([op,a,other],np.int32),np.array([op,other,b],np.int32)]
                    # Preserve the union's directed boundary rather than correcting a folded face independently.
                    boundary=[]
                    for old_t in (new[i],new[j]):
                        for x,y in zip(old_t,np.roll(old_t,-1)):
                            if {int(x),int(y)}!={a,b}:boundary.append((int(x),int(y)))
                    expected=set(boundary)
                    found=None
                    for x in (candidates[0],candidates[0][::-1]):
                        for y in (candidates[1],candidates[1][::-1]):
                            edges=[(int(a0),int(b0)) for tri in (x,y) for a0,b0 in zip(tri,np.roll(tri,-1))]
                            external={edge for edge in edges if {edge[0],edge[1]}!={op,other}}
                            if external==expected and max(0,-orient(x))+max(0,-orient(y)) < max(0,-orient(new[i]))+max(0,-orient(new[j]))-1e-8 and abs(orient(x))>1e-8 and abs(orient(y))>1e-8:found=(x,y)
                    if found is None:continue
                    new[i],new[j]=found;changed.update((i,j));flips.append(dict(faces=[i,j],old_edge=[a,b],new_edge=[op,other]));progress=True;break
                if progress:break
            if not progress:
                from pathlib import Path
                np.savez_compressed(Path(__file__).parent/'stuck-cap.npz',vertices=v,triangles=new,bad=np.array(bad),eligible=low)
                raise AssertionError(('No valid local diagonal flip',o.name,col,bad))
        else:raise AssertionError('Unexpected repair iterations')
        records.append(dict(column=col,inverted_low_faces=len(initial),flips=flips,remaining_inverted_low_faces=0))
    if not changed:return dict(closures=records,changed_cap_faces=0,noncap_topology_uv_materials_exact=True,noncap_maximum_corner_normal_component_error=0,all_vertices_exact=True)
    ids=np.array(sorted(changed));keep=np.ones(len(f),bool);keep[ids]=False
    newuv=uv.copy();newuv[ids]=(chart[new[ids]]/8).astype(np.float32)
    mesh=bpy.data.meshes.new(old.name+'_BankCaps');mesh.from_pydata(v.tolist(),[],new.tolist());mesh.update()
    for material in old.materials:mesh.materials.append(material)
    assert len(old.uv_layers)==1
    mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',newuv.ravel())
    mesh.polygons.foreach_set('material_index',mi);mesh.polygons.foreach_set('use_smooth',sm)
    attr=old.attributes.get('sharp_edge')
    if attr:
        flags={tuple(sorted(e.vertices)):bool(attr.data[e.index].value) for e in old.edges}
        mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',np.array([flags.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
    mesh.update();o.data=mesh
    bm=bmesh.new();bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    area=min(p.calc_area() for p in bm.faces);volume=bm.calc_volume(signed=True);bm.free()
    assert area>1e-10 and volume>0
    read=np.array([tuple(n.vector) for n in mesh.corner_normals],np.float32).reshape(-1,3,3)
    error=float(np.max(abs(read[keep]-normals[keep])))
    assert error<1e-5,('Unchanged face normals changed',o.name,error)
    assert np.array_equal(np.array([tuple(p.vertices) for p in mesh.polygons])[keep],f[keep])
    assert np.array_equal(np.array([tuple(x.uv) for x in mesh.uv_layers.active.data]).reshape(-1,3,2)[keep],uv[keep])
    return dict(closures=records,changed_cap_faces=len(ids),noncap_topology_uv_materials_exact=True,noncap_maximum_corner_normal_component_error=error,minimum_area_m2=area,volume_m3=volume,all_vertices_exact=True)
