"""Rebuild only the changed02/03 shared closure, preserving the qualified outer caps."""
from pathlib import Path
import bpy,bmesh,numpy as np,runpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
def rebuild(o,v,n,centre):
    G=runpy.run_path(str(Path(__file__).parent.parent/'massing-v032/author-qualified-source.py'));a=G['array']
    ring=runpy.run_path(str(Path(__file__).parent.parent/'lagoon-wall-v003/rebuild-caps.py'))['ring']
    old=o.data;f=a(old.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=a(old.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
    mi=a(old.polygons,'material_index',1,np.int32);sm=a(old.polygons,'use_smooth',1,np.bool_)
    xy=v[:,:2].astype(float)*[1,-1]-centre;theta=np.arctan2(xy[:,1],xy[:,0]);col=144 if o.name.endswith('_02') else 0
    at=abs(theta-theta[col*232])<1e-6;mask=np.all(at[f],axis=1);keep=~mask;preserved=f[keep]
    edges=np.sort(np.concatenate([preserved[:,[0,1]],preserved[:,[1,2]],preserved[:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True)
    boundary=ring(unique[(count==1)&np.all(at[unique],axis=1)].tolist())
    chart=np.c_[np.linalg.norm(n[:,:2].astype(float)*[1,-1]-centre,axis=1),n[:,2]];coords=chart[boundary]
    if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:boundary.reverse();coords=chart[boundary]
    cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True)
    assert len(cv)==len(coords) and all(len(x)==1 for x in orig),'Changed closure must have a simple, distinct outline'
    mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])];cap=np.array(boundary)[mapped[tris]]
    assert len(cap)==int(mask.sum())==len(boundary)-2
    # Match the original outward winding without recalculating untouched faces.
    before_normal=np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]).sum(0)
    normal=np.cross(n[cap[:,1]]-n[cap[:,0]],n[cap[:,2]]-n[cap[:,0]]).sum(0)
    if np.dot(before_normal,normal)<0:cap=cap[:,[0,2,1]]
    nf=f.copy();nf[mask]=cap;nuv=uv.copy();nuv[mask]=(chart[cap]/8).astype(np.float32)
    mesh=bpy.data.meshes.new(old.name+'_SharedFracturedClosure');mesh.from_pydata(n.tolist(),[],nf.tolist());mesh.update()
    for mat in old.materials:mesh.materials.append(mat)
    mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',nuv.ravel())
    mesh.polygons.foreach_set('material_index',mi);mesh.polygons.foreach_set('use_smooth',sm)
    flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges};changed=np.any(n!=v,axis=1)
    newsharp=np.array([flags.get(tuple(sorted(e.vertices)),False) and not all(changed[x] for x in e.vertices) for e in mesh.edges],bool)
    mesh.edges.foreach_set('use_edge_sharp',newsharp);mesh.update();o.data=mesh
    bm=bmesh.new();bm.from_mesh(mesh);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(p.calc_area() for p in bm.faces);bm.free()
    assert closed and volume>0 and area>1e-10
    assert np.array_equal(a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)[keep],f[keep])
    assert np.array_equal(a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)[keep],uv[keep])
    return dict(shared_cap_triangles=int(mask.sum()),noncap_topology_uv_roles_exact=True,minimum_triangle_area_m2=area,positive_volume_m3=volume,closed_manifold=True),mask
