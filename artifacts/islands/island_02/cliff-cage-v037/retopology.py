"""Construct a boundary-conforming bedding grid in Blender, without saving a scene."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,time
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v036')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256'];assert not (H/'retopology-cache.npz').exists()
    with np.load(S/'SM_Island02_Sector_04.npz') as pack:d={k:pack[k] for k in pack.files}
    survey=json.loads((H/'boundary-survey.json').read_text());assert len(survey['loops'])==1
    b=np.load(H/'boundary-survey.npz');mask=b['selected_faces'];loop=b['loop'];v=d['blender_vertices_m'];f=d['triangles'];coords=np.c_[-v[:,1],v[:,2]].astype(float);poly=coords[loop];centre=poly.mean(0)
    field=runpy.run_path(str(H/'surface-field.py'));spec=q['retopology'];step=spec['target_spacing_m']
    def inside_distance(points):
        inside=np.zeros(len(points),bool);distance=np.full(len(points),np.inf)
        for a,c in zip(poly,np.roll(poly,-1,axis=0)):
            delta=c-a;t=np.clip(((points-a)*delta).sum(1)/(delta@delta),0,1);distance=np.minimum(distance,np.linalg.norm(points-(a+t[:,None]*delta),axis=1))
            if a[1]!=c[1]:inside^=((a[1]>points[:,1])!=(c[1]>points[:,1]))&(points[:,0]<(c[0]-a[0])*(points[:,1]-a[1])/(c[1]-a[1])+a[0])
        return inside,distance
    # Check the interface polygon for proper crossings before triangulation.
    crossings=[];ends=np.roll(poly,-1,axis=0)
    for i,(a,c) in enumerate(zip(poly,ends)):
        ids=np.arange(i+2,len(poly));ids=ids[ids!=(i-1)%len(poly)];e=ends[ids]-poly[ids];den=cross(c-a,e);valid=abs(den)>1e-15;ta=np.zeros(len(ids));tb=ta.copy();ta[valid]=cross(poly[ids][valid]-a,e[valid])/den[valid];tb[valid]=cross(poly[ids][valid]-a,c-a)/den[valid]
        hit=ids[valid&(ta>1e-8)&(ta<1-1e-8)&(tb>1e-8)&(tb<1-1e-8)];crossings.extend([[i,int(j)] for j in hit])
    assert not crossings,crossings[:20]
    y0,y1=poly[:,0].min(),poly[:,0].max();columns=np.unique(np.r_[np.arange(y0+.16,y1,step),[p['y_m'] for p in q['expanded_profiles'] if y0<p['y_m']<y1]])
    knots,_=field['profiles_at'](q,columns);counts=np.maximum(1,np.ceil(np.max(np.diff(knots,axis=1),axis=0)/step).astype(int));rows=[]
    for j,count in enumerate(counts):
        for k in range(count):rows.append(knots[:,j]+(knots[:,j+1]-knots[:,j])*(k/count))
    rows.append(knots[:,-1]);zs=np.array(rows).T;grid=np.stack([np.broadcast_to(columns[:,None],zs.shape),zs],axis=2);flat=grid.reshape(-1,2);inside,dist=inside_distance(flat);keep=inside&(dist>.10)
    gid=np.full(len(flat),-1,np.int32);gid[keep]=np.arange(len(loop),len(loop)+keep.sum());points=np.vstack([poly,flat[keep]]);gi=gid.reshape(zs.shape);edges=[]
    for aa,bb in [(gi[:-1,:],gi[1:,:]),(gi[:,:-1],gi[:,1:])]:
        pairs=np.c_[aa.ravel(),bb.ravel()];pairs=pairs[np.all(pairs>=0,axis=1)];mid=points[pairs].mean(1);valid,dd=inside_distance(mid);edges.extend(pairs[valid&(dd>.04)].tolist())
    write(H/'retopology-progress.json',dict(stage='CDT',boundary_vertices=len(loop),grid_points=int(keep.sum()),constraints=len(edges),source_unchanged=True))
    out=delaunay_2d_cdt([Vector(p-centre) for p in points],edges,[list(range(len(loop)))],1,spec['cdt_epsilon_m'],True)
    ov,oe,of,ancestry,_,_=out;uv2=np.array([tuple(p) for p in ov],float)+centre;faces=np.array(of,np.int32);assert faces.ndim==2 and faces.shape[1]==3
    local_to_global=np.full(len(ov),-1,np.int32);input_map={}
    for i,ids in enumerate(ancestry):
        assert len(ids)<=1,dict(merged_inputs=ids)
        if ids:
            input_map[ids[0]]=i
            if ids[0]<len(loop):local_to_global[i]=loop[ids[0]];uv2[i]=poly[ids[0]]
    assert all(i in input_map for i in range(len(loop)))
    boundary_pairs=np.sort(np.c_[loop,np.roll(loop,-1)],axis=1)
    # Sample existing attributes through a 2D BVH; new triangles may span old parents.
    oldpatch=f[mask];xy=coords[oldpatch]-centre;area2=cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]);valid=area2>1e-12;oldids=np.flatnonzero(mask)[valid];oldpatch=oldpatch[valid]
    tree=BVHTree.FromPolygons([Vector((p[0]-centre[0],p[1]-centre[1],0)) for p in coords],oldpatch.tolist(),all_triangles=True)
    def sample(points):
        indices=[];weights=[];errors=[]
        for p in points:
            loc,normal,index,distance=tree.ray_cast(Vector((p[0]-centre[0],p[1]-centre[1],1)),Vector((0,0,-1)),2)
            if loc is None:
                loc,normal,index,distance=tree.find_nearest(Vector((p[0]-centre[0],p[1]-centre[1],0)));assert loc is not None and distance<=2e-5,(p.tolist(),distance)
            tri=coords[oldpatch[index]];a,c,e=tri;den=cross(c-a,e-a);w1=cross(p-a,e-a)/den;w2=cross(c-a,p-a)/den;weights.append([1-w1-w2,w1,w2]);indices.append(oldids[index]);errors.append(float(distance or 0))
        return np.array(indices),np.array(weights)
    newlocal=np.flatnonzero(local_to_global<0);newcoords=uv2[newlocal];pf,bary=sample(newcoords);oldtri=f[pf]
    def interp(array):return np.einsum('ij,ijk->ik',bary,array[oldtri]) if array.ndim==2 else np.einsum('ij,ij->i',bary,array[oldtri])
    backing=interp(v.astype(float));_,distance=inside_distance(newcoords);blend=field['smooth'](0,spec['boundary_blend_m'],distance);target=field['field'](q,newcoords);newv=np.c_[backing[:,0]+blend*(target-backing[:,0]),-newcoords[:,0],newcoords[:,1]].astype(np.float32)
    assert np.linalg.norm(newv-backing,axis=1).max()<spec['max_additional_displacement_m']
    local_to_global[newlocal]=np.arange(len(v),len(v)+len(newlocal));nv=np.vstack([v,newv]);newfaces=local_to_global[faces]
    # Exact boundary IDs and edges prove the new disk sews to the existing wall.
    edge=np.sort(np.concatenate([newfaces[:,[0,1]],newfaces[:,[1,2]],newfaces[:,[2,0]]]),axis=1);ee,cc=np.unique(edge,axis=0,return_counts=True);boundary=ee[cc==1]
    assert {tuple(x) for x in boundary}=={tuple(x) for x in boundary_pairs}
    assert np.all(cc<=2)
    # The removed wall contains28,073 existing UV seam vertices, including123
    # boundary vertices. Preserve every outside face UV exactly, and deliberately
    # give the rebuilt patch a continuous Y/Z projection at measured ~1/8 density.
    uv_survey=json.loads((H/'uv-survey.json').read_text());spread=uv_survey['maximum_spread']
    tex=(uv2/spec['uv_metres_per_tile']).astype(np.float32)
    newuv=tex[faces];mid=nv[newfaces].mean(1);newparents,_=sample(np.c_[-mid[:,1],mid[:,2]])
    # Interior parent IDs are nearest sampled source parents; per-corner provenance
    # is recorded separately because new faces deliberately cross old parent edges.
    capcount=int(d['common_cap_face_count']);first=int(np.flatnonzero(mask)[0]);outside=np.flatnonzero(~mask);before=outside[outside<first];after=outside[outside>=first]
    nf=np.concatenate([f[before],newfaces,f[after]]);uv=np.concatenate([d['uv'][before],newuv,d['uv'][after]]);roles=np.concatenate([d['roles'][before],np.zeros(len(newfaces),np.int32),d['roles'][after]]);parents=np.concatenate([d['parent_faces'][before],d['parent_faces'][newparents],d['parent_faces'][after]])
    smooth=np.array([p.use_smooth for p in bpy.data.objects['SM_Island02_Sector_04'].data.polygons]);sm=np.r_[smooth[before],np.zeros(len(newfaces),bool),smooth[after]]
    data=dict(d,blender_vertices_m=nv,triangles=nf,uv=uv,roles=roles,parent_faces=parents,before_vertices=np.vstack([d['before_vertices'],interp(d['before_vertices'])]),stable_chart=np.vstack([d['stable_chart'],interp(d['stable_chart'])]),top_values=np.r_[d['top_values'],interp(d['top_values'])],parent29_surface_vertices=np.vstack([d['parent29_surface_vertices'],interp(d['parent29_surface_vertices'])]),retopology_faces=np.arange(len(before),len(before)+len(newfaces),dtype=np.int32),retopology_boundary_vertices=loop,retopology_vertex_source_faces=pf,retopology_vertex_source_barycentric=bary)
    assert np.array_equal(nf[-capcount:],f[-capcount:]) and np.array_equal(nv[:len(v)],v)
    tri=nv[nf].astype(float);area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5;cm=(nv*np.array([100,-100,100],np.float32)).astype(float);na=np.linalg.norm(np.cross(cm[nf[:,1]]-cm[nf[:,0]],cm[nf[:,2]]-cm[nf[:,0]]),axis=1)*.5
    directed=np.concatenate([nf[:,[0,1]],nf[:,[1,2]],nf[:,[2,0]]]);unique,inverse,count=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True);winding=np.zeros(len(unique),int);np.add.at(winding,inverse,np.where(directed[:,0]<directed[:,1],1,-1))
    r=dict(result='BEDDING_CONSTRAINED_RETOPOLOGY_PROPOSAL',source_unchanged=not bpy.data.is_dirty,source_sha256=sha(source),removed_triangles=int(mask.sum()),new_patch_triangles=len(newfaces),net_triangle_reduction=len(f)-len(nf),vertices=len(nv),triangles=len(nf),new_vertices=len(newlocal),boundary_vertices=len(loop),boundary_edges_exact=True,all_existing_vertices_exact=True,unmodified_faces_exact=len(outside),minimum_source_area_m2=float(area.min()),minimum_native_area_cm2=float(na.min()),source_area_failures=np.flatnonzero(area<=1e-10).tolist(),native_zero_faces=np.flatnonzero(na<=0).tolist(),nonmanifold_edges=int((count!=2).sum()),bad_winding_edges=int((winding!=0).sum()),boundary_uv_max_spread=spread,grid_points=int(keep.sum()),constraints=len(edges),added_constraint_intersections=sum(not a for a in ancestry),maximum_additional_displacement_m=float(np.linalg.norm(newv-backing,axis=1).max()),volume_m3=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6),limitation='Read-only proposal; source save, roots, export/native correspondence and actual native appearance still pending.')
    write(H/'retopology-report.json',r);assert not r['source_area_failures'] and not r['native_zero_faces'] and not r['nonmanifold_edges'] and not r['bad_winding_edges'] and r['net_triangle_reduction']>0
    np.savez_compressed(H/'retopology-cache.npz',**data,construction_smooth=sm);r['cache_sha256']=sha(H/'retopology-cache.npz');r['script_sha256']=sha(Path(__file__));r['field_sha256']=sha(H/'surface-field.py');r['config_sha256']=sha(H/'config.json');write(H/'retopology-report.json',r);return r
