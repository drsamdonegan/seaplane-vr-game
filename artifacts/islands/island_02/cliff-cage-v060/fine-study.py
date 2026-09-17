"""Conform a finer lower-wall cell field before compressing residual facets.

Unlike independent vertex fairing, each existing grid cell receives one affine
X offset at fixed Y/Z. The saved57/59 conditioning can cause small departures from
exact cell alignment; those errors and all finite crossings remain explicit.
"""
from pathlib import Path
import bpy, numpy as np, json, runpy, hashlib, os, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree

H=Path(__file__).parent;S=H.with_name('cliff-cage-v059');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def run(prefix='fine'):
    started=time.monotonic();assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert source_hash=='eb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965'
    assert not (H/(prefix+'-geometry.json')).exists()
    d=np.load(H/'unfold-union.npz');ref=d['reference_vertices'].astype(float);f=d['triangles'];original=ref[f];parents=np.arange(len(f),dtype=np.int32);bary=np.broadcast_to(np.eye(3),(len(f),3,3)).copy();v=ref.copy()
    y0,y1,z0,z1,h=178.137,204.137,.837,16.837,.25;ny=104;nz=64
    cut=runpy.run_path(str(H.with_name("cliff-cage-v055")/"conforming-grid.py"))["cut"]
    planes=[(np.array([0.,-1,0]),y0+i*h) for i in range(1,ny,2)]+[(np.array([0.,0,1]),z0+i*h) for i in range(1,nz,2)]+[(np.array([0.,-1,1]),y0+z0+i*h) for i in range(1,ny+nz,2)]
    history=[]
    for k,(normal,plane) in enumerate(planes):
        p=ref[f];y=-p[:,:,1];z=p[:,:,2];eligible=(p[:,:,0].max(1)<65)&(y.min(1)>=y0-.00051)&(y.max(1)<=y1+.00051)&(z.min(1)>=z0-.00051)&(z.max(1)<=z1+.00051)
        ref,f,parents,bary,added=cut(ref,f,parents,bary,normal,plane,eligible)
        history.append(dict(plane=k,added=added,triangles=len(f)))
        if k%8==0 or k==len(planes)-1:write(prefix+"-progress.json",dict(pid=os.getpid(),stage="conforming_half_cells",planes=len(planes),history=history,elapsed=time.monotonic()-started))
    reconstruction=np.einsum("fij,fjk->fik",bary,original[parents]);reconstruction_error=float(abs(reconstruction-ref[f]).max());assert reconstruction_error<1e-8
    ref=ref.astype(np.float32);v=ref.copy()
    yy,zz=np.meshgrid(y0+np.arange(ny+1)*h,z0+np.arange(nz+1)*h,indexing='ij')
    tree=BVHTree.FromPolygons([Vector(x) for x in ref],f.tolist(),all_triangles=True)
    samples=[]
    for y,z in zip(yy.ravel(),zz.ravel()):
        hit,n,face,distance=tree.ray_cast(Vector((0,-y,z)),Vector((1,0,0)),65)
        assert hit is not None,(y,z)
        samples.append(tuple(hit))
    samples=np.array(samples,np.float32)
    field=runpy.run_path(str(H.with_name('cliff-cage-v058')/'layered-field.py'))['evaluator']()
    target=field(samples)
    fade=ramp(np.minimum.reduce([yy.ravel()-y0,y1-yy.ravel(),zz.ravel()-z0,z1-zz.ravel()])/2)
    grid=((target[:,0]-samples[:,0])*fade).reshape(ny+1,nz+1)
    grid[[0,-1],:]=0;grid[:,[0,-1]]=0
    def offset(points, values=None):
        values=grid if values is None else values
        y=-points[:,1].astype(float);z=points[:,2].astype(float);out=np.zeros(len(points))
        ids=np.flatnonzero((y>=y0)&(y<=y1)&(z>=z0)&(z<=z1))
        gy=np.clip((y[ids]-y0)/h,0,ny);gz=np.clip((z[ids]-z0)/h,0,nz)
        iy=np.minimum(np.floor(gy).astype(int),ny-1);iz=np.minimum(np.floor(gz).astype(int),nz-1);u=gy-iy;t=gz-iz
        a=values[iy,iz];b=values[iy+1,iz];c=values[iy,iz+1];e=values[iy+1,iz+1]
        out[ids]=np.where(u+t<=1,a+(b-a)*u+(c-a)*t,e+(c-e)*(1-u)+(b-e)*(1-t))
        return out
    delta=offset(ref);compression=.82*offset(ref,fade.reshape(ny+1,nz+1));surface=offset(ref,samples[:,0].reshape(ny+1,nz+1));delta-=compression*(ref[:,0]-surface);front=ref[:,0]<65;moving=delta!=0
    assert not (np.any((moving&front)[f],axis=1)&np.any((moving&~front)[f],axis=1)).any()
    delta[~front]=0;v[:,0]=(ref[:,0].astype(float)+delta).astype(np.float32)
    assert np.array_equal(v[:,1:],ref[:,1:]) and np.array_equal(v[ref[:,2]<=.837],ref[ref[:,2]<=.837])
    active=np.any((delta!=0)[f],axis=1);centres=ref[f[active]].astype(float).mean(1)
    analytic=offset(centres)-.82*offset(centres,fade.reshape(ny+1,nz+1))*(centres[:,0]-offset(centres,samples[:,0].reshape(ny+1,nz+1)));errors=abs(analytic-delta[f[active]].mean(1))
    np.savez_compressed(H/(prefix+'-union.npz'),vertices=v,reference_vertices=ref,triangles=f,source_faces=parents,source_barycentric=bary.astype(np.float32),grid=grid,grid_samples=samples)
    records=[];boundaries=[];start=0;closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
    for si,name in enumerate(['SM_Island02_Sector_04','SM_Island02_Sector_05']):
        old=np.load(S/(name+'.npz'));count=len(old['triangles']);selected=(parents>=start)&(parents<start+count);sf=f[selected];u,ii=np.unique(sf,return_inverse=True);sv=v[u];sr=ref[u];sf=ii.reshape(-1,3)
        ext=closure['masks'](name,old['before_triangles'])[si][old['parent_faces']][parents[selected]-start]
        assert np.array_equal(sv[np.unique(sf[ext])],sr[np.unique(sf[ext])])
        ring=closure['ring'](sf);boundaries.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))})
        areas=[]
        for coords in [sv,sv*np.array([100,-100,100],np.float32)]:
            p=coords[sf].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
        np.savez_compressed(H/(prefix+'-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=parents[selected]-start,source_barycentric=bary[selected].astype(np.float32),shared_boundary_vertex_ids=ring)
        records.append(dict(name=name,vertices=len(sv),triangles=len(sf),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),shared_boundary=len(ring),maximum_delta_xyz_m=np.max(abs(sv-sr),axis=0).tolist(),changed_vertices=int(np.any(sv!=sr,axis=1).sum())))
        start+=count
    assert boundaries[0]==boundaries[1]
    topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topo['not_two'] and not topo['bad_winding']
    write(prefix+'-progress.json',dict(pid=os.getpid(),stage='intersection_screen',records=records,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f)
    good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='FINE60_GEOMETRY_PASS' if good else 'FINE60_GEOMETRY_REJECTED',source_sha256=source_hash,records=records,grid=dict(y=[y0,y1],z=[z0,z1],step=h,fade_m=2),reconstruction_error_m=reconstruction_error,history=history,maximum_triangle_midpoint_field_error_m=float(errors.max()),field_error_over_half_mm=int((errors>.0005).sum()),proper_intersections=hits,nonadjacent_pairs_tested=tested,topology=topo,paired_boundary_edges=len(boundaries[0]),source59_clean=not bpy.data.is_dirty,external_cap_vertices_unchanged=True,all_yz_exact=True,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Refine each existing lower grid cell at0.25m with shared-edge propagation; current59 face/barycentric provenance. Continuous grid target plus82% compression of residual inherited front-surface facets in the core, faded2m at the perimeter. Constant core X scale remains positive0.18; boundary interpolation error explicitly measured. No independently frozen sliver vertices or YZ motion. Source57 conditioning departures measured, complete finite crossing/area gates unchanged. Roots and visual evidence pending.')
    write(prefix+'-geometry.json',result);return {k:v for k,v in result.items() if k not in ['proper_intersections','history']}|dict(proper_intersection_count=len(hits))
