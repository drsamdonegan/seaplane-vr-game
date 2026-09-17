"""Split current closed terrain surfaces to the shared volume's affine regions.

No internal closure is removed. Every new face retains source face and barycentric
lineage. This is a numerical study; it does not mutate or save the Blender scene.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,traceback,gc
H=Path(__file__).parent
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty
    assert not (H/'conformed-union.npz').exists()
    started=time.monotonic();field=np.load(H/'volume-grid.npz');lo=field['lo'];hi=field['hi'];step=field['step'];grid=field['grid'];counts=np.array(grid.shape)-1
    names=json.loads((H/'volume-field-review.json').read_text())['names'];vv=[];ff=[];records=[];offset=0;foffset=0
    for name in names:
        d=np.load(H/('base-'+name+'.npz'));f=d['triangles'];used,inv=np.unique(f,return_inverse=True);v=d['vertices'][used].astype(float)
        vv.append(v);ff.append(inv.reshape(-1,3)+offset);records.append(dict(name=name,source_face_start=foffset,source_face_count=len(f),source_vertices=len(d['vertices'])));offset+=len(v);foffset+=len(f)
    v,inv=np.unique(np.concatenate(vv),axis=0,return_inverse=True);f=inv[np.concatenate(ff)].astype(np.int32);del vv,ff,inv
    original_v=v.copy();original_f=f.copy();parents=np.arange(len(f),dtype=np.int32);bary=np.broadcast_to(np.eye(3),(len(f),3,3)).copy();initial_triangles=len(f)
    np.savez_compressed(H/'original-union.npz',vertices=original_v,triangles=original_f)
    write('source-face-ranges.json',dict(records=records,initial_triangles=initial_triangles,initial_union_vertices=len(v)))
    cut=runpy.run_path(str(H.with_name('cliff-cage-v055')/'conforming-grid.py'))['cut']
    planes=[]
    # First make the entire rectangular support boundary conforming.
    for axis in range(3):
        n=np.eye(3)[axis]
        for value in [lo[axis],hi[axis]]:planes.append(('boundary',n,value,False))
    for axis in range(3):
        n=np.eye(3)[axis]
        for k in range(1,counts[axis]):planes.append(('coordinate',n,lo[axis]+step[axis]*k,True))
    # Fractional-coordinate order selects the six tetrahedra in each grid cell.
    for a,b in [(0,1),(0,2),(1,2)]:
        n=np.eye(3)[a]/step[a]-np.eye(3)[b]/step[b]
        for k in range(-counts[b]+1,counts[a]):planes.append(('tetrahedral',n,float(lo@n+k),True))
    history=[]
    try:
        for k,(kind,n,value,bounded) in enumerate(planes):
            eligible=None
            if bounded:
                p=v[f];eligible=np.all((p.min(1)>=lo-1e-8)&(p.max(1)<=hi+1e-8),axis=1);del p
            v,f,parents,bary,added=cut(v,f,parents,bary,n,value,eligible)
            history.append(dict(plane=k,kind=kind,normal=n.tolist(),offset=value,added_vertices=added,triangles=len(f)))
            if k%4==0 or k==len(planes)-1:write('conform-progress.json',dict(result='VOLUME65_CONFORM_RUNNING',pid=os.getpid(),plane=k,planes=len(planes),triangles=len(f),vertices=len(v),elapsed=time.monotonic()-started,history=history))
        # Validate the map on edge midpoints and centroid of every triangle.
        lib=runpy.run_path(str(H/'volume-field.py'));evaluate=lib['evaluate'];delta=evaluate(v,grid,lo,step);maximum_affine_error=0.;maximum_parent_error=0.
        for start in range(0,len(f),100000):
            sl=slice(start,start+100000);p=v[f[sl]];vals=delta[f[sl]]
            samples=np.concatenate([(p[:,0]+p[:,1])*.5,(p[:,1]+p[:,2])*.5,(p[:,2]+p[:,0])*.5,p.mean(1)])
            expected=np.r_[(vals[:,0]+vals[:,1])*.5,(vals[:,1]+vals[:,2])*.5,(vals[:,2]+vals[:,0])*.5,vals.mean(1)]
            maximum_affine_error=max(maximum_affine_error,float(abs(evaluate(samples,grid,lo,step)-expected).max()))
            reproduction=np.einsum('fij,fjk->fik',bary[sl],original_v[original_f[parents[sl]]]);maximum_parent_error=max(maximum_parent_error,float(abs(reproduction-p).max()))
        assert maximum_affine_error<1e-7 and maximum_parent_error<1e-7,(maximum_affine_error,maximum_parent_error)
        new=v.copy();new[:,1]+=delta
        np.savez_compressed(H/'conformed-union.npz',reference_vertices=v,vertices=new,triangles=f,source_faces=parents,source_barycentric=bary)
        result=dict(result='VOLUME65_CONFORMED_NUMERICAL_STUDY',pid=os.getpid(),initial_triangles=initial_triangles,triangles=len(f),vertices=len(v),planes=len(planes),maximum_affine_error_m=maximum_affine_error,maximum_parent_reconstruction_error_m=maximum_parent_error,maximum_displacement_m=float(abs(delta).max()),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started)
        write('conform-review.json',result);return result
    except Exception:
        write('conform-failure.json',dict(error=traceback.format_exc(),history=history,elapsed=time.monotonic()-started));raise
