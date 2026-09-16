"""Blender MCP: prove a matching curved closure without changing exterior geometry."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def inside(points,poly):
    result=np.zeros(len(points),bool);x,y=points.T
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        if a[1]==b[1]:continue
        result^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return result
def harmonic(coords,tri,positions,boundary_count,limit):
    """Cotangent Laplacian with exact Dirichlet perimeter and explicit CG residual."""
    edges=[];weights=[]
    for k in range(3):
        i,j=tri[:,(k+1)%3],tri[:,(k+2)%3];u=coords[i]-coords[tri[:,k]];v=coords[j]-coords[tri[:,k]]
        area=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]);assert np.all(area>1e-12)
        edges.append(np.sort(np.c_[i,j],axis=1));weights.append(.5*np.einsum('ij,ij->i',u,v)/area)
    unique,index=np.unique(np.concatenate(edges),axis=0,return_inverse=True);w=np.bincount(index,weights=np.concatenate(weights))
    row=np.r_[unique[:,0],unique[:,1]];col=np.r_[unique[:,1],unique[:,0]];w=np.r_[w,w]
    selected=row>=boundary_count;row=row[selected]-boundary_count;col=col[selected];w=w[selected]
    size=len(coords)-boundary_count;diagonal=np.bincount(row,weights=w,minlength=size);assert np.all(diagonal>0)
    free=col>=boundary_count
    def mul(x):return diagonal*x-np.bincount(row[free],weights=w[free]*x[col[free]-boundary_count],minlength=size)
    result=positions.astype(float).copy();reports=[]
    for axis in range(3):
        rhs=np.bincount(row[~free],weights=w[~free]*result[col[~free],axis],minlength=size)
        x=result[boundary_count:,axis].copy();r=rhs-mul(x);z=r/diagonal;p=z.copy();rho=np.dot(r,z)
        for iteration in range(4000):
            if np.max(abs(r))<limit:break
            ap=mul(p);denom=np.dot(p,ap);assert denom>0
            alpha=rho/denom;x+=alpha*p;r-=alpha*ap;z=r/diagonal;next_rho=np.dot(r,z);p=z+(next_rho/rho)*p;rho=next_rho
        residual=float(np.max(abs(rhs-mul(x))));assert residual<limit*2,residual
        result[boundary_count:,axis]=x;reports.append(dict(axis=axis,iterations=iteration,residual=residual))
    return result,reports
def run():
    q=json.loads((H/'config.json').read_text());source=H.with_name('canopy-v026')/'DriftwoodCove_Canopy.blend';target=H/q['candidate']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not target.exists()
    assert sha(source)==q['source_sha256'] and json.loads((H/'source-inspection.json').read_text())['source_sha256']==q['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    ring=runpy.run_path(str(H.with_name('lagoon-wall-v003')/'rebuild-caps.py'))['ring']
    compose=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
    shape=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text());centre=np.array(q['centre_xy_m'])
    def snapshot():
        cache={};r={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            r[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        return r
    before=snapshot();assert len(before)==840
    records=[];inputs=[]
    for sector,col in q['sectors_and_columns']:
        name=f'SM_Island02_Sector_{sector:02d}';o=bpy.data.objects[name];m=o.data
        v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        history=np.load(H.with_name('lagoon-shape-v002')/(name+'.npz'));raw=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m']
        xy=history['before_vertices'][:,:2].astype(float)*[1,-1]-centre;angles=np.arctan2(xy[:,1],xy[:,0]);theta=angles[col*232]
        mask=np.all((abs(np.arctan2(np.sin(angles-theta),np.cos(angles-theta)))<1e-6)[history['before_triangles']],axis=1)
        assert mask.sum()==232
        cap=f[mask];edges=np.sort(np.concatenate([cap[:,[0,1]],cap[:,[1,2]],cap[:,[2,0]]]),axis=1);unique,n=np.unique(edges,axis=0,return_counts=True)
        boundary=np.array(ring(unique[n==1].tolist()),np.int32);assert len(boundary)==234
        r=np.linalg.norm(raw[boundary,:2].astype(float)*[1,-1]-centre,axis=1);chart=np.c_[r,v[boundary,2].astype(float)]
        if np.sum(chart[:,0]*np.roll(chart[:,1],-1)-chart[:,1]*np.roll(chart[:,0],-1))<0:boundary=boundary[::-1];chart=chart[::-1]
        inputs.append(dict(name=name,o=o,v=v,f=f,raw=raw,mask=mask,boundary=boundary,chart=chart,theta=theta))
    master=inputs[0];boundary=master['boundary'];poly=master['chart'];theta=master['theta']
    # Select a stable perimeter start so both sides inherit the identical cap.
    start=int(np.lexsort((poly[:,1],poly[:,0]))[0]);poly=np.roll(poly,-start,axis=0);boundary=np.roll(boundary,-start)
    step=q['interior_spacing_m'];x,y=np.meshgrid(np.arange(np.ceil(poly[:,0].min()/step)*step,poly[:,0].max(),step),np.arange(np.ceil(poly[:,1].min()/step)*step,poly[:,1].max(),step))
    points=np.c_[x.ravel(),y.ravel()];points=points[inside(points,poly)]
    # Keep extra points off the boundary; CDT must preserve every perimeter edge.
    clearance=np.full(len(points),np.inf)
    for pa,pb in zip(poly,np.roll(poly,-1,axis=0)):
        d=pb-pa;t=np.clip(((points-pa)*d).sum(1)/np.dot(d,d),0,1)
        clearance=np.minimum(clearance,np.linalg.norm(points-pa-t[:,None]*d,axis=1))
    points=points[clearance>.12*step];coords=np.concatenate([poly,points])
    cv,ce,cf,orig,unused,regions=delaunay_2d_cdt([Vector(p) for p in coords],[],[list(range(len(poly)))],0,1e-7,True)
    assert len(cv)==len(coords) and all(len(ids)==1 for ids in orig),'No merged or crossing input vertices permitted'
    mapping=np.array([ids[0] for ids in orig]);tri=mapping[np.array([f for f,ids in zip(cf,regions) if 0 in ids],np.int32)]
    assert np.all([len(t)==3 for t in tri]);assert set(np.unique(tri))==set(range(len(coords)))
    def mapped(points):
        raw=np.c_[centre[0]+np.cos(theta)*points[:,0],centre[1]+np.sin(theta)*points[:,0],points[:,1]]
        result=compose(raw,shape)*[1,-1,1];result[:,2]=points[:,1];return result
    projected=mapped(coords);projected[:len(poly)]=master['v'][boundary]
    solved,solver=harmonic(coords,tri,projected,len(poly),q['harmonic_residual_limit_m'])
    new=solved.astype(np.float32);new[:len(poly)]=master['v'][boundary]
    # Z is affine in this chart and must survive the harmonic fill.
    assert np.max(abs(solved[:,2]-coords[:,1]))<1e-6
    radial=((new[:,:2]*[1,-1]-centre)*[np.cos(theta),np.sin(theta)]).sum(1)
    actual_chart=np.c_[radial,new[:,2]]
    def signed_area(points):
        u=points[tri[:,1]]-points[tri[:,0]];v=points[tri[:,2]]-points[tri[:,0]]
        return u[:,0]*v[:,1]-u[:,1]*v[:,0]
    projected_area=signed_area(actual_chart);assert np.all(projected_area*signed_area(coords)>0),'Folded radial-height projection'
    edges=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
    errors=[]
    for fraction in (.25,.5,.75):
        uv=coords[edges[:,0]]*(1-fraction)+coords[edges[:,1]]*fraction
        actual=new[edges[:,0]].astype(float)*(1-fraction)+new[edges[:,1]]*fraction
        errors.extend(np.linalg.norm(mapped(uv)-actual,axis=1).tolist())
    maximum=float(max(errors)) # Report divergence from the impossible unconstrained warp; not a passing bound.
    common_keys={master['v'][i].tobytes():j for j,i in enumerate(boundary)};common_faces=[]
    try:
        for row in inputs:
            o=row['o'];m=o.data;v=row['v'];f=row['f'];mask=row['mask'];b=row['boundary']
            assert set(common_keys)=={v[i].tobytes() for i in b}
            id_by_common={common_keys[v[i].tobytes()]:int(i) for i in b}
            ids=np.r_[[id_by_common[i] for i in range(len(poly))],np.arange(len(v),len(v)+len(points))]
            nv=np.concatenate([v,new[len(poly):]]);cap=ids[tri]
            reference=np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]).sum(0)
            normal=np.cross(nv[cap[:,1]]-nv[cap[:,0]],nv[cap[:,2]]-nv[cap[:,0]]).sum(0)
            if np.dot(reference,normal)<0:cap=cap[:,[0,2,1]]
            common_faces.append({tuple(sorted(nv[i].tobytes() for i in t)) for t in cap})
            uv=a(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);roles=a(m.polygons,'material_index',1,np.int32);smooth=a(m.polygons,'use_smooth',1,np.bool_)
            assert len(set(roles[mask]))==1;role=int(roles[mask][0]);chart_by_id={int(i):coords[j] for j,i in enumerate(ids)}
            cuv=np.array([[chart_by_id[int(i)]/8 for i in t] for t in cap],np.float32)
            nf=np.concatenate([f[~mask],cap]);nuv=np.concatenate([uv[~mask],cuv]);nr=np.r_[roles[~mask],np.full(len(cap),role,np.int32)];ns=np.r_[smooth[~mask],np.zeros(len(cap),bool)]
            mesh=bpy.data.meshes.new(m.name+'_SharedCurvedClosure');mesh.from_pydata(nv.tolist(),[],nf.tolist());mesh.update()
            for mat in m.materials:mesh.materials.append(mat)
            mesh.uv_layers.new(name=m.uv_layers.active.name).data.foreach_set('uv',nuv.ravel());mesh.polygons.foreach_set('material_index',nr);mesh.polygons.foreach_set('use_smooth',ns)
            sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in m.edges}
            mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
            bm=bmesh.new();bm.from_mesh(mesh);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(t.calc_area() for t in bm.faces);bm.free()
            assert closed and volume>0 and area>1e-10
            assert np.array_equal(a(mesh.vertices,'co',3,np.float32)[:len(v)],v)
            assert np.array_equal(a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)[:(~mask).sum()],f[~mask])
            o.data=mesh
            if m.users==0:bpy.data.meshes.remove(m)
            np.savez_compressed(H/(row['name']+'.npz'),blender_vertices_m=nv,triangles=nf,uv=nuv,roles=nr,common_cap_vertex_ids=ids,original_vertex_count=len(v),old_cap_mask=mask)
            records.append(dict(name=row['name'],vertices=len(nv),triangles=len(nf),cap_triangles=len(cap),cap_added_interior_vertices=len(points),all_original_vertices_exact=True,all_external_faces_uv_roles_exact=True,closed=closed,volume_m3=volume,minimum_triangle_area_m2=area))
        assert common_faces[0]==common_faces[1]
        after=snapshot();names={r['name'] for r in records};assert all(before[n]==after[n] for n in before if n not in names)
        assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        write(H/'source-before.json',before);write(H/'source-readback.json',after)
        result=dict(result='MATCHED_CURVED_CLOSURE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],records=records,exact_common_cap_faces=len(common_faces[0]),maximum_sampled_unconstrained_warp_difference_m=maximum,harmonic_solver=solver,minimum_projected_double_area_m2=float(abs(projected_area).min()),objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,all_original_vertices_exact=True,all_external_faces_uv_roles_exact=True,retained=False,full_AAA_complete=False,scope='Source internal closure prerequisite only; no wall deformation, native import, visible normals/art or package acceptance. Unconstrained warp difference remains explicit because authored perimeter chords stay exact.')
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
