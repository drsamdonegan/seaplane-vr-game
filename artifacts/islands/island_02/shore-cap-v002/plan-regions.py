"""Read-only Blender MCP: triangulate bounded connected cap regions in their true plane."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent;PARENT=OUT.parent/'shore-rock-v001'
SHA='c17e9c5347e35871e1d29cced3ae7d02c6de7bb5d3f5d9147865f6dac1a340dd'
def components(selected,neighbors):
    unseen=set(selected);groups=[]
    while unseen:
        seed=min(unseen);unseen.remove(seed);group={seed};todo=[seed]
        while todo:
            i=todo.pop()
            for j in neighbors[i]:
                if j in unseen:unseen.remove(j);group.add(j);todo.append(j)
        groups.append(group)
    return groups
def loop(edges):
    adj={}
    for a,b in edges:
        adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
    assert all(len(v)==2 for v in adj.values()),'Boundary is not a ring'
    path=[min(adj)];previous=None
    while True:
        nxt=next(v for v in adj[path[-1]] if v!=previous)
        if nxt==path[0]:break
        assert nxt not in path
        previous=path[-1];path.append(nxt)
    assert len(path)==len(adj),'Multiple boundary loops'
    return path
def inside_boundary(points,polygon):
    a=polygon;b=np.roll(a,-1,axis=0);edge=b-a;length2=np.sum(edge*edge,axis=1)
    result=[]
    for point in points:
        t=np.clip(np.sum((point-a)*edge,axis=1)/np.maximum(length2,1e-20),0,1)
        on=np.min(np.linalg.norm(a+t[:,None]*edge-point,axis=1))<1e-7
        cross=((a[:,1]>point[1])!=(b[:,1]>point[1]))
        ray=a[cross,0]+(point[1]-a[cross,1])*(b[cross,0]-a[cross,0])/(b[cross,1]-a[cross,1])
        result.append(on or bool(np.count_nonzero(ray>point[0])%2))
    return np.array(result)
def propose(v,f,region,chart,desired,full_boundary):
    ids=np.array(sorted(region));part=f[ids]
    edges=np.sort(np.concatenate([part[:,[0,1]],part[:,[1,2]],part[:,[2,0]]]),axis=1)
    unique,counts=np.unique(edges,axis=0,return_counts=True);assert np.all(counts<=2)
    boundary=loop(unique[counts==1]);vertices=np.unique(part);lookup={int(n):i for i,n in enumerate(vertices)}
    face=[lookup[n] for n in boundary];coords=chart[vertices]
    polygon=coords[face]
    if np.sum(polygon[:,0]*np.roll(polygon[:,1],-1)-polygon[:,1]*np.roll(polygon[:,0],-1))<0:face.reverse()
    cv,ce,cf,originals,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[face],0,1e-7,True)
    assert len(cv)==len(coords) and all(len(x)==1 for x in originals),'Boundary intersects or merges'
    mapped=vertices[[x[0] for x in originals]]
    triangles=np.array(cf,dtype=np.int32)[[0 in labels for labels in regions]];triangles=mapped[triangles]
    assert len(triangles)==len(ids) and set(triangles.ravel())==set(vertices),('Bounded region coverage',len(triangles),len(ids),sorted(set(vertices)-set(triangles.ravel())))
    normals=np.cross(v[triangles[:,1]].astype(float)-v[triangles[:,0]],v[triangles[:,2]].astype(float)-v[triangles[:,0]])
    sign=normals@desired;assert np.all(abs(sign)>1e-8)
    triangles[sign<0]=triangles[sign<0,::-1]
    # An old folded internal edge can be a simple region boundary while still
    # crossing the real cliff outline. Check the proposal against the complete
    # original cap silhouette, including every intermediate outline vertex.
    edge_indices=np.unique(np.sort(np.concatenate([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]]),axis=1),axis=0)
    samples=np.concatenate([chart[triangles].mean(1),chart[edge_indices].mean(1)])
    assert inside_boundary(samples,full_boundary).all(),'Proposed faces escape the true cliff outline'
    for i,j in edge_indices:
        a=chart[i];b=chart[j];c=full_boundary;d=np.roll(c,-1,axis=0)
        cross=lambda x,y:x[...,0]*y[...,1]-x[...,1]*y[...,0]
        ab_c=cross(b-a,c-a);ab_d=cross(b-a,d-a);cd_a=cross(d-c,a-c);cd_b=cross(d-c,b-c)
        assert not np.any((ab_c*ab_d < -1e-12)&(cd_a*cd_b < -1e-12)),'Proposed diagonal crosses the true outline'
    def directed_boundary(fs):
        es=[(int(a),int(b)) for t in fs for a,b in zip(t,np.roll(t,-1))];seen=set(es)
        return {e for e in seen if (e[1],e[0]) not in seen}
    assert directed_boundary(triangles)==directed_boundary(part),'New boundary winding differs'
    return ids,triangles,dict(faces=len(ids),boundary_vertices=len(boundary),total_vertices=len(vertices),z_bounds_m=[float(v[vertices,2].min()),float(v[vertices,2].max())],vertex_ids=vertices.tolist())
def run():
    source=PARENT/'DriftwoodCove_ShoreRock.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SHA
    results=[]
    for sector,col in ((3,144),(4,0)):
        name=f'SM_Island02_Sector_{sector:02d}';o=bpy.data.objects[name];d=np.load(PARENT/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles']
        assert np.array_equal(np.array([tuple(x.co) for x in o.data.vertices],np.float32),v)
        assert np.array_equal(np.array([tuple(x.vertices) for x in o.data.polygons],np.int32),f)
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);a=theta[col*232]
        at=abs(theta-a)<1e-6;cap=np.all(at[f],axis=1);changed=np.any(v!=d['before_vertices'],axis=1)
        selected=set(np.flatnonzero(cap&np.any(changed[f],axis=1)).tolist());original_selected=set(selected)
        cap_ids=set(np.flatnonzero(cap).tolist());edge_faces={}
        for i in cap_ids:
            for x,y in zip(f[i],np.roll(f[i],-1)):edge_faces.setdefault(tuple(sorted([int(x),int(y)])),[]).append(i)
        neighbors={i:set() for i in cap_ids}
        for faces in edge_faces.values():
            for i in faces:neighbors[i].update(j for j in faces if j!=i)
        chart=np.c_[np.linalg.norm(xy,axis=1),v[:,2]];desired=np.array([-np.sin(a),-np.cos(a),0])*(1 if col==144 else -1)
        all_edges=np.sort(np.concatenate([f[cap][:,[0,1]],f[cap][:,[1,2]],f[cap][:,[2,0]]]),axis=1)
        unique,counts=np.unique(all_edges,axis=0,return_counts=True);full_boundary=chart[loop(unique[counts==1])]
        attempts=[];solution=None
        for step in range(len(cap_ids)):
            groups=components(selected,neighbors);proposals=[];failures=[]
            for group in groups:
                try:proposals.append(propose(v,f,group,chart,desired,full_boundary))
                except AssertionError as error:failures.append(dict(faces=len(group),reason=str(error)))
            attempts.append(dict(expansion=step,selected_faces=len(selected),groups=len(groups),failures=failures))
            if not failures:solution=proposals;break
            enlarged=selected|{j for i in selected for j in neighbors[i]}
            if enlarged==selected:break
            selected=enlarged
        result=dict(name=name,column=col,cap_faces=len(cap_ids),original_seed_faces=len(original_selected),attempts=attempts,found=solution is not None)
        if solution:
            new=f.copy();records=[]
            for ids,triangles,record in solution:new[ids]=triangles;records.append(record)
            changed_faces=np.any(new!=f,axis=1);assert np.all(cap[changed_faces])
            np.savez_compressed(OUT/(name+'-plan.npz'),vertices=v,before_triangles=f,after_triangles=new,selected_faces=np.array(sorted(selected)),changed_faces=np.flatnonzero(changed_faces))
            result.update(regions=records,changed_triangles=int(changed_faces.sum()),source_positions_exact=True)
        results.append(result)
    report=dict(result='BOUNDED_CAP_REGION_PLAN',parent_sha256=SHA,records=results,all_solved=all(r['found'] for r in results),source_untouched=not bpy.data.is_dirty)
    (OUT/'region-plan.json').write_text(json.dumps(report,indent=2)+'\n')
    return {**report,'records':[{k:v for k,v in r.items() if k!='regions'} for r in results]}
