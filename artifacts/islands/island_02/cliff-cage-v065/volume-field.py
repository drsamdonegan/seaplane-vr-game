"""Shared compact PL volume map; only Y moves and every tetrahedron stays monotone.

The same Freudenthal grid is used for every terrain section, including its closing
faces. Conforming the triangles to this grid makes the deformation affine on each
piece. This avoids the unmatched curved images of coarse internal closing faces.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,itertools,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def arr(c,k,w,d):
    a=np.empty(len(c)*w,d);c.foreach_get(k,a);return a.reshape(-1,w)
def ramp(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)
def evaluate(points,grid,lo,step):
    count=np.array(grid.shape)-1;s=(points-lo)/step;inside=np.all((s>=-1e-9)&(s<=count+1e-9),axis=1)
    q=np.clip(s,0,count);cell=np.minimum(np.floor(q).astype(np.int32),count-1);t=q-cell
    order=np.argsort(-t,axis=1,kind='stable');rank=np.take_along_axis(t,order,axis=1)
    weights=np.c_[1-rank[:,0],rank[:,0]-rank[:,1],rank[:,1]-rank[:,2],rank[:,2]]
    corner=cell.copy();values=grid[tuple(corner.T)]*weights[:,0];rows=np.arange(len(points))
    for k in range(3):
        corner[rows,order[:,k]]+=1;values+=grid[tuple(corner.T)]*weights[:,k+1]
    values[~inside]=0;return values
def run():
    started=time.monotonic();q=json.loads((H/'config.json').read_text());source=Path(q['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    with source.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['source_sha256']
    lo,hi=np.array(q['bounds'],float);step=np.array(q['step'],float);count=np.rint((hi-lo)/step).astype(int);assert np.allclose(count*step,hi-lo)
    names=[];rows=[];trees=[]
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        assert np.array_equal(np.asarray(o.matrix_world),np.eye(4)) and not o.modifiers
        v=arr(o.data.vertices,'co',3,np.float32);f=arr(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3)
        names.append(o.name);rows.append((v,f));trees.append(BVHTree.FromPolygons([Vector(p) for p in v],f.tolist(),all_triangles=True))
        np.savez_compressed(H/('base-'+o.name+'.npz'),vertices=v,triangles=f,uv=arr(o.data.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),roles=arr(o.data.polygons,'material_index',1,np.int32).ravel())
    x,z=np.meshgrid(lo[0]+np.arange(count[0]+1)*step[0],lo[2]+np.arange(count[2]+1)*step[2],indexing='ij')
    surface=np.c_[x.ravel(),np.full(x.size,lo[1]),z.ravel()];valid=np.zeros(x.size,bool)
    for i,(xx,_,zz) in enumerate(surface):
        hits=[]
        for tree in trees:
            p,n,f,d=tree.ray_cast(Vector((xx,hi[1],zz)),Vector((0,-1,0)),hi[1]-lo[1])
            if p is not None:hits.append((d,tuple(p)))
        if hits:surface[i]=min(hits)[1];valid[i]=True
    # Reuse the prior art target, but apply it through a shared volume function.
    lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'))
    lib['deform'].__globals__['H']=H
    env=dict(np.load(H.with_name('cliff-cage-v064')/'radial-envelope.npz'))
    changed,weights=lib['deform'](surface.astype(np.float32),env,'scan-beds',[])
    dy=(changed[:,1]-surface[:,1]).reshape(x.shape);dy.ravel()[~valid]=0
    grid=np.repeat(dy[:,None,:],count[1]+1,axis=1)
    # Boundary grid nodes are identity, so outside is exactly the original world.
    xx,yy,zz=np.meshgrid(*(lo[k]+np.arange(count[k]+1)*step[k] for k in range(3)),indexing='ij')
    fade=ramp((xx-lo[0])/12)*ramp((hi[0]-xx)/12)*ramp((yy-lo[1])/24)*ramp((hi[1]-yy)/24)*ramp((zz-lo[2])/6)*ramp((hi[2]-zz)/6)
    grid*=fade;blocked=np.zeros(grid.shape,bool);support=json.loads((H.with_name('cliff-cage-v064')/'root-support-faces.json').read_text());face_count=0
    # Freeze every grid cell intersecting each full supporting triangle's AABB.
    # This conservatively preserves the whole triangle, not just its sampled point.
    for record in support['records']:
        v,f=rows[names.index(record['name'])]
        for tri in v[f[record['faces']]].astype(float):
            a=(tri.min(0)-lo)/step;b=(tri.max(0)-lo)/step
            if np.any(b<0) or np.any(a>count):continue
            lower=np.maximum(0,np.floor(a-1e-9).astype(int));upper=np.minimum(count,np.floor(b+1e-9).astype(int)+1)
            blocked[tuple(slice(int(u),int(w)+1) for u,w in zip(lower,upper))]=True;face_count+=1
    guard=np.ones(grid.shape,float);grown=blocked.copy()
    for level,value in enumerate(q['root_neighbour_fade'][:-1]):
        guard[grown]=np.minimum(guard[grown],value)
        pad=np.pad(grown,1);grown=pad[1:-1,1:-1,1:-1].copy()
        for axis in range(3):
            for offset in [0,2]:
                sl=[slice(1,-1)]*3;sl[axis]=slice(offset,offset+grid.shape[axis]);grown|=pad[tuple(sl)]
    grid*=guard
    for axis in range(3):
        assert not np.take(grid,[0,grid.shape[axis]-1],axis=axis).any()
    jac=1+np.diff(grid,axis=1)/step[1];assert jac.min()>q['minimum_jacobian']
    # Freudenthal tetrahedra have one axis-aligned Y edge; its difference is dF/dY.
    corners=np.stack([xx,yy,zz],axis=-1).reshape(-1,3)
    assert np.max(abs(evaluate(corners,grid,lo,step)-grid.ravel()))<1e-12
    np.savez_compressed(H/'volume-grid.npz',grid=grid,lo=lo,hi=hi,step=step,surface_samples=surface,surface_valid=valid,blocked=blocked,guard=guard)
    result=dict(result='VOLUME65_FIELD_PREPARED',pid=os.getpid(),names=names,grid_shape=list(grid.shape),maximum_y_displacement_m=float(abs(grid).max()),minimum_jacobian=float(jac.min()),maximum_jacobian=float(jac.max()),root_support_triangles_in_domain=face_count,blocked_nodes=int(blocked.sum()),nonzero_nodes=int((grid!=0).sum()),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Positive Y derivative of every volume tetrahedron; requires exact surface conformity and float32 geometry/contact verification before qualification.')
    write('volume-field-review.json',result);return result
