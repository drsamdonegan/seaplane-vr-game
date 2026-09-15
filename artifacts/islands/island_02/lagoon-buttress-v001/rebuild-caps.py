"""Rebuild inspected planar closures and preserve their exterior normal separation."""
from pathlib import Path
import bpy,bmesh,numpy as np,runpy,math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

def rebuild(o,v,n,centre,sharp_angle):
    G=runpy.run_path(str(Path(__file__).parent.parent/'massing-v033/author-qualified-source.py'));a=G['array']
    ring=runpy.run_path(str(Path(__file__).parent.parent/'lagoon-wall-v003/rebuild-caps.py'))['ring']
    old=o.data;f=a(old.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=a(old.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
    mi=a(old.polygons,'material_index',1,np.int32);sm=a(old.polygons,'use_smooth',1,np.bool_)
    xy=v[:,:2].astype(float)*[1,-1]-centre;theta=np.arctan2(xy[:,1],xy[:,0]);chart=np.c_[np.linalg.norm(n[:,:2].astype(float)*[1,-1]-centre,axis=1),n[:,2]]
    nf=f.copy();nuv=uv.copy();combined=np.zeros(len(f),bool);perimeters=set();records=[]
    for col in (0,144):
        at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6
        mask=np.all(at[f],axis=1);edges=np.sort(np.concatenate([f[mask][:,[0,1]],f[mask][:,[1,2]],f[mask][:,[2,0]]]),axis=1)
        unique,count=np.unique(edges,axis=0,return_counts=True);boundary_edges=unique[count==1]
        perimeters.update(tuple(x) for x in boundary_edges);boundary=ring(boundary_edges.tolist())
        assert len(np.unique(f[mask]))==len(boundary),'Inspected closures have no interior vertices'
        # An unchanged outer study closure retains its original triangulation and UVs.
        changed=not np.array_equal(v[boundary],n[boundary])
        if changed:
            coords=chart[boundary]
            if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:boundary.reverse();coords=chart[boundary]
            cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True)
            assert len(cv)==len(coords) and all(len(x)==1 for x in orig),'Closure outline must stay simple and distinct'
            mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])];cap=np.array(boundary)[mapped[tris]]
            assert len(cap)==int(mask.sum())==len(boundary)-2
            before_normal=np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]).sum(0)
            normal=np.cross(n[cap[:,1]]-n[cap[:,0]],n[cap[:,2]]-n[cap[:,0]]).sum(0)
            if np.dot(before_normal,normal)<0:cap=cap[:,[0,2,1]]
            nf[mask]=cap;nuv[mask]=(chart[cap]/8).astype(np.float32);combined|=mask
        records.append(dict(column=col,triangles=int(mask.sum()),boundary_vertices=len(boundary),rebuilt=changed))
    mesh=bpy.data.meshes.new(old.name+'_LagoonComposition');mesh.from_pydata(n.tolist(),[],nf.tolist());mesh.update()
    for mat in old.materials:mesh.materials.append(mat)
    mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',nuv.ravel())
    mesh.polygons.foreach_set('material_index',mi);mesh.polygons.foreach_set('use_smooth',sm)
    flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges};moved=np.any(n!=v,axis=1)
    bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.normal_update()
    edits=0
    for e in bm.edges:
        key=tuple(sorted(x.index for x in e.verts));was=flags.get(key,False)
        if key in perimeters:sharp=was or any(moved[x] for x in key)
        elif all(moved[x] for x in key):sharp=e.calc_face_angle(0)>math.radians(sharp_angle)
        else:sharp=was
        e.smooth=not sharp;edits+=sharp!=was
    closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(p.calc_area() for p in bm.faces)
    assert closed and volume>0 and area>1e-10,(o.name,closed,volume,area)
    bm.to_mesh(mesh);bm.free();mesh.update();o.data=mesh
    assert np.array_equal(a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)[~combined],f[~combined])
    assert np.array_equal(a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)[~combined],uv[~combined])
    actual={tuple(sorted(e.vertices)):e.use_edge_sharp for e in mesh.edges}
    assert all(actual[k] for k in perimeters if flags.get(k) or any(moved[x] for x in k))
    return dict(closures=records,sharp_flags_changed=edits,cap_perimeter_normals_separated=True,noncap_topology_uv_roles_exact=True,minimum_triangle_area_m2=area,positive_volume_m3=volume,closed_manifold=True),combined
