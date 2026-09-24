"""Use verified pre-shape cap identities; current V35 cap boundaries are curved in XY."""
from pathlib import Path
import bpy,numpy as np,runpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent
G=runpy.run_path(str(H.parent/'massing-v033/author-qualified-source.py'));a=G['array']

def plan(o,v,n):
    ring=runpy.run_path(str(H.parent/'lagoon-wall-v003/rebuild-caps.py'))['ring']
    m=o.data;f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=a(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
    history=np.load(H.parent/'lagoon-shape-v002'/(o.name+'.npz'))
    current=np.load(H.parent/'massing-v035'/(o.name+'.npz'))
    assert np.array_equal(v,current['blender_vertices_m']) and np.array_equal(f,current['triangles'])
    old=history['before_vertices'];oldfaces=history['before_triangles']
    xy=old[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0])
    chart=np.c_[np.linalg.norm(n[:,:2].astype(float)*[1,-1]-[0,161.16],axis=1),n[:,2]]
    nf=f.copy();nuv=uv.copy();combined=np.zeros(len(f),bool);perimeters=set();records=[]
    for col in (0,144):
        at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6;mask=np.all(at[oldfaces],axis=1);assert mask.any()
        assert set(np.unique(f[mask]))==set(np.unique(oldfaces[mask]))
        edges=np.sort(np.concatenate([f[mask][:,[0,1]],f[mask][:,[1,2]],f[mask][:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True)
        perimeter=unique[count==1];perimeters.update(tuple(x) for x in perimeter);boundary=ring(perimeter.tolist())
        assert len(np.unique(f[mask]))==len(boundary),'No new cap interior vertices expected'
        changed=not np.array_equal(v[boundary],n[boundary])
        if changed:
            coords=chart[boundary]
            if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:boundary.reverse();coords=chart[boundary]
            cv,ce,cf,orig,unused,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True)
            assert len(cv)==len(coords) and all(len(x)==1 for x in orig)
            mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])];cap=np.array(boundary)[mapped[tris]]
            assert len(cap)==int(mask.sum())==len(boundary)-2
            before=np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]).sum(0)
            normal=np.cross(n[cap[:,1]]-n[cap[:,0]],n[cap[:,2]]-n[cap[:,0]]).sum(0)
            if np.dot(before,normal)<0:cap=cap[:,[0,2,1]]
            nf[mask]=cap;nuv[mask]=(chart[cap]/8).astype(np.float32);combined|=mask
        records.append(dict(column=col,triangles=int(mask.sum()),boundary_vertices=len(boundary),rebuilt=changed))
    return dict(faces=nf,uv=nuv,mask=combined,perimeters=perimeters,records=records)

def apply(o,v,n,p):
    old=o.data;flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges}
    roles=a(old.polygons,'material_index',1,np.int32);smooth=a(old.polygons,'use_smooth',1,np.bool_)
    m=bpy.data.meshes.new(old.name+'_ShapeClosure');m.from_pydata(n.tolist(),[],p['faces'].tolist());m.update()
    for mat in old.materials:m.materials.append(mat)
    m.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',p['uv'].ravel())
    m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',smooth)
    moved=np.any(v!=n,axis=1)
    for e in m.edges:
        key=tuple(sorted(e.vertices));sharp=flags.get(key,False)
        if key in p['perimeters'] and any(moved[x] for x in key):sharp=True
        e.use_edge_sharp=sharp
    m.update();o.data=m
    assert np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),p['faces'])
    if old.users==0:bpy.data.meshes.remove(old)
