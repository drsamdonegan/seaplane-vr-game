"""Blender MCP: join the reviewed interior to the actual original 3D perimeter."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent;P=H.with_name('home-geology-v002')

def inside(p,polygon):
    x,y=p[:,0],p[:,1];out=np.zeros(len(p),bool)
    for a,b in zip(polygon,np.roll(polygon,-1,axis=0)):
        if abs(a[1]-b[1])<1e-12:continue
        out^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return out
def rings(edges):
    adj={}
    for a,b in edges:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
    assert all(len(x)==2 for x in adj.values()),'Inset must have simple boundary rings'
    todo=set(adj);out=[]
    while todo:
        start=min(todo);ring=[start];prior=None
        while True:
            nxt=next(x for x in adj[ring[-1]] if x!=prior)
            if nxt==start:break
            assert nxt not in ring;prior=ring[-1];ring.append(nxt)
        todo.difference_update(ring);out.append(np.array(ring,int))
    return out
def chart(v):return np.c_[np.arctan2(v[:,1]-105,v[:,0])*250,v[:,2]]

def retained_collar(f,boundary):
    original=set(map(tuple,np.sort(boundary,axis=1)));keep=np.isin(f,np.unique(boundary)).any(1)
    for iteration in range(30):
        # Retain small disconnected original pockets as part of the old collar.
        remaining=np.flatnonzero(~keep);parent=list(range(len(remaining)));edgeface={}
        def root(i):
            while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
            return i
        for i,tri in enumerate(f[remaining]):
            for a,b in zip(tri,np.roll(tri,-1)):
                e=tuple(sorted((int(a),int(b))))
                if e in edgeface:parent[root(i)]=root(edgeface[e])
                else:edgeface[e]=i
        labels=np.array([root(i) for i in range(len(remaining))]);big=np.argmax(np.bincount(labels));keep[remaining[labels!=big]]=True
        ff=f[keep];es=np.sort(np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1);es,count=np.unique(es,axis=0,return_counts=True)
        cut=np.array([e for e in es[count==1] if tuple(e) not in original]);degree=np.bincount(cut.ravel());bad=np.flatnonzero((degree!=0)&(degree!=2))
        if not len(bad):
            return f[keep],rings(cut),iteration+1
        keep|=np.isin(f,bad).any(1)
    raise RuntimeError('Original collar did not converge to one simple inner ring')

def main():
    assert not bpy.data.is_dirty
    source=P/'HomeEastGeology.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()=='d3c1d3eb33108322fd5de98fe7aebe1900003daab73c4c1c6620cee9c59054c5'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    old=np.load(P/'original-perimeter.npz');ov=old['vertices'];retained,cutloops,rounds=retained_collar(old['faces'],old['boundary'])
    # Keep every original 3D edge. Only the triangulation chart is relaxed to
    # separate projected overhang crossings; physical vertices never move.
    cutloops.sort(key=len,reverse=True);loop=np.concatenate(cutloops);boundary=ov[loop];q=chart(boundary);rawq=q.copy();oldpolys=[];offset=0
    for k,part in enumerate(cutloops):
        ids=np.arange(offset,offset+len(part));qp=q[ids].copy()
        for _ in range(64 if k==0 else 4):qp=.25*np.roll(qp,1,axis=0)+.5*qp+.25*np.roll(qp,-1,axis=0)
        q[ids]=qp;oldpolys.append(ids.tolist());offset+=len(part)
    polygon=q[oldpolys[0]]
    d=np.load(P/'refined-geometry.npz');v=d['vertices'];f=d['triangles'];c=chart(v)
    a=np.concatenate([q[poly] for poly in oldpolys]);b=np.concatenate([np.roll(q[poly],-1,axis=0) for poly in oldpolys]);ab=b-a;ab2=np.maximum((ab*ab).sum(1),1e-20);distance=np.empty(len(v))
    for start in range(0,len(v),1024):
        p=c[start:start+1024];ap=p[:,None]-a;w=np.clip((ap*ab).sum(2)/ab2,0,1);distance[start:start+len(p)]=np.sqrt(((ap-w[:,:,None]*ab)**2).sum(2).min(1))
    domain=np.zeros(len(c),bool)
    for poly in oldpolys:domain^=inside(c,q[poly])
    use=(distance>1.1)&domain;core=f[use[f].all(1)];assert len(core)>len(f)*.50
    e=np.sort(np.concatenate([core[:,[0,1]],core[:,[1,2]],core[:,[2,0]]]),axis=1);e,counts=np.unique(e,axis=0,return_counts=True);loops=rings(e[counts==1]);inner=np.concatenate(loops)
    innerq=c[inner];assert inside(innerq,polygon).all()
    coords=np.vstack([q,innerq]);n=len(q);newpolys=[];offset=n
    for part in loops:newpolys.append(list(range(offset,offset+len(part))));offset+=len(part)
    polys=oldpolys+newpolys
    # The triangulator resolves the touching outer-circuit constraints. Preserve
    # provenance so any unexpected crossing/merging is caught before source save.
    cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(p) for p in coords],[],polys,0,1e-8,True)
    report=dict(retained_original_collar_triangles=len(retained),collar_selection_rounds=rounds,retained_cut_rings=len(oldpolys),core_boundary_rings=len(newpolys),input_outer_vertices=n,outer_edges=n,parameter_chart_relaxed_only=True,maximum_chart_shift_m=float(np.linalg.norm(q-rawq,axis=1).max()),core_triangles=len(core),inner_vertices=len(inner),cdt_vertices=len(cv),cdt_faces=len(cf),new_crossing_vertices=sum(not x for x in orig),merged_input_vertices=sum(len(x)>1 for x in orig))
    (H/'triangulation-inspection.json').write_text(json.dumps(report,indent=2))
    assert len(cv)==len(coords) and all(len(x)==1 for x in orig),report
    face=np.array(cf,int);converted=np.array([x[0] for x in orig],int)[face]
    centre=coords[converted].mean(1);domain=np.zeros(len(centre),bool);core_domain=domain.copy()
    for poly in oldpolys:domain^=inside(centre,coords[poly])
    for poly in newpolys:core_domain^=inside(centre,coords[poly])
    # CDT supplies exact constrained-region membership. Centroid ray tests can
    # disagree on tiny faces beside almost collinear cut-loop vertices.
    exact_domain=np.array([sum(i<len(oldpolys) for i in ids)%2==1 for ids in regions])
    exact_core=np.array([sum(i>=len(oldpolys) for i in ids)%2==1 for ids in regions])
    report['centroid_region_disagreements']=int(np.count_nonzero((domain&~core_domain)!=(exact_domain&~exact_core)))
    domain,core_domain=exact_domain,exact_core
    collar=converted[domain&~core_domain]
    combined=np.vstack([ov,v]);mapping=np.r_[loop,len(ov)+inner];collar=mapping[collar]
    faces=np.vstack([retained,core+len(ov),collar]);used=np.unique(faces);remap=np.full(len(combined),-1,int);remap[used]=np.arange(len(used));vertices=combined[used];faces=remap[faces]
    tri=vertices[faces];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);mid=tri.mean(1);outward=normal[:,0]*mid[:,0]+normal[:,1]*(mid[:,1]-105)
    area=np.linalg.norm(normal,axis=1)*.5;assert area.min()>1e-9
    np.savez_compressed(H/'join-debug.npz',vertices=vertices,faces=faces,retained_count=len(retained),core_count=len(core),remap=remap,chart_coords=coords,chart_collar=converted[domain&~core_domain],loop=loop,inner=inner,old_lengths=np.array([len(x) for x in oldpolys]),regions=np.array([str(x) for x in regions]))
    e=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);edges,counts=np.unique(e,axis=0,return_counts=True);assert counts.max()==2,int(counts.max())
    perimeter=edges[counts==1];expected=np.sort(remap[old['boundary']],axis=1)
    assert set(map(tuple,perimeter))==set(map(tuple,expected)),(len(perimeter),len(expected))
    assert np.array_equal(vertices[remap[np.unique(retained)]],ov[np.unique(retained)])
    mesh=bpy.data.meshes.new('HomeCoastJoined03');mesh.from_pydata(vertices.tolist(),[],faces.tolist());mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    uv=mesh.uv_layers.new(name='UV0WorldPlanar');angles=np.arctan2(vertices[:,1]-105,vertices[:,0]);dist=np.interp(angles,d['angles'],d['distances'])
    for l in mesh.loops:uv.data[l.index].uv=(dist[l.vertex_index]/8,vertices[l.vertex_index,2]/8)
    ob=bpy.data.objects['SM_HomeEastGeology01'];ob.data=mesh
    # Same winding on both sides of an internal edge is a real join defect.
    oriented=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]);assert len(np.unique(oriented,axis=0))==len(oriented)
    proof=dict(report,result='EXACT_PERIMETER_JOIN_SOURCE_REVIEW_PENDING',vertices=len(vertices),triangles=len(faces),collar_triangles=len(collar),minimum_area_m2=float(area.min()),maximum_edge_incidence=int(counts.max()),negative_radial_faces=int((outward<0).sum()),internal_edge_winding_consistent=True,original_outer_positions_exact=True,original_outer_edges_exact=True,retained_collar_positions_exact=True,perimeter_edges=len(perimeter),source_study=True,collision_ready=False)
    np.savez_compressed(H/'joined-geometry.npz',vertices=vertices,triangles=faces,perimeter=perimeter,original_boundary=boundary)
    (H/'joined-candidate.json').write_text(json.dumps(proof,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastGeology.blend'),compress=True);return proof
def render():
    f=runpy.run_path(str(H.with_name('home-geology-v001')/'author.py'))['render'];f.__globals__['H']=H;return f()
