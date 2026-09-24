"""Exact conforming breakline splits for a bounded continuous X-displacement grid.

Numerical authoring runs through Blender MCP. The saved53 scene stays unchanged.
Splitting both chunks as one welded mesh avoids independent seam decisions.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,time
H=Path(__file__).parent; S=H.with_name('cliff-cage-v053'); OLD=H.with_name('cliff-cage-v054')
def write(name,x): (H/name).write_text(json.dumps(x,indent=2)+'\n')

def cut(v,f,parents,bary,n,offset,eligible=None):
    d=v@n-offset; d[np.abs(d)<1e-10]=0
    df=d[f]; selected=(df.max(axis=1)>0)&(df.min(axis=1)<0)
    if eligible is not None: selected &= eligible
    ids=np.flatnonzero(selected)
    if not len(ids):return v,f,parents,bary,0
    ff=f[ids]; bb=bary[ids]; ss=df[ids]; ii=np.where((ss>0).sum(axis=1)==1,(ss>0).argmax(axis=1),(ss<0).argmax(axis=1)); rr=np.arange(len(ids))
    jj=(ii+1)%3; kk=(ii+2)%3; a=ff[rr,ii]; b=ff[rr,jj]; c=ff[rr,kk]
    ba=bb[rr,ii]; bbb=bb[rr,jj]; bc=bb[rr,kk]
    aa=np.r_[a,a]; ee=np.r_[b,c]; strict=d[ee]!=0
    edge=np.sort(np.c_[aa[strict],ee[strict]],axis=1); unique,inv=np.unique(edge,axis=0,return_inverse=True)
    alpha=d[unique[:,0]]/(d[unique[:,0]]-d[unique[:,1]])
    new=v[unique[:,0]]+(v[unique[:,1]]-v[unique[:,0]])*alpha[:,None]
    axis=np.argmax(abs(n)); new[:,axis]-=(new@n-offset)/n[axis]
    cutids=ee.copy(); cutids[strict]=len(v)+inv; u=cutids[:len(a)]; w=cutids[len(a):]
    ab=d[a]/(d[a]-d[b]); ac=d[a]/(d[a]-d[c]); bu=ba+(bbb-ba)*ab[:,None]; bw=ba+(bc-ba)*ac[:,None]
    nf=np.concatenate([np.c_[a,u,w],np.c_[u,b,c],np.c_[u,c,w]])
    nb=np.concatenate([np.stack([ba,bu,bw],axis=1),np.stack([bu,bbb,bc],axis=1),np.stack([bu,bc,bw],axis=1)])
    pp=np.tile(parents[ids],3); keep=(nf[:,0]!=nf[:,1])&(nf[:,1]!=nf[:,2])&(nf[:,2]!=nf[:,0])
    return np.r_[v,new],np.r_[f[~selected],nf[keep]],np.r_[parents[~selected],pp[keep]],np.r_[bary[~selected],nb[keep]],len(new)

def topology(f):
    e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];ue,inv,c=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True);w=np.zeros(len(ue),np.int32);np.add.at(w,inv,np.where(e[:,0]<e[:,1],1,-1))
    return dict(edges=len(ue),not_two=int((c!=2).sum()),bad_winding=int((w!=0).sum()))

def run():
    started=time.monotonic();source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'];assert not (H/'grid-geometry.json').exists()
    vv=[];ff=[];offset=0;counts=[];names=['SM_Island02_Sector_04','SM_Island02_Sector_05']
    for name in names:
        d=np.load(S/(name+'.npz')); used,inv=np.unique(d['triangles'],return_inverse=True);vv.append(d['blender_vertices_m'][used]); ff.append(inv.reshape(-1,3)+offset);offset+=len(used);counts.append(len(d['triangles']))
    v,inv=np.unique(np.concatenate(vv),axis=0,return_inverse=True);v=v.astype(float);f=inv[np.concatenate(ff)].astype(np.int32);original_v=v.copy();original_f=f.copy();parents=np.arange(len(f),dtype=np.int32);bary=np.broadcast_to(np.eye(3),(len(f),3,3)).copy();assert topology(f)['not_two']==0
    y0,y1=q['grid']['y'];z0,z1=q['grid']['z'];h=q['grid']['step'];ny=round((y1-y0)/h);nz=round((z1-z0)/h);history=[]
    def inside():
        yz=v[f][:,:,1:]; y=-yz[:,:,0];z=yz[:,:,1];return (y.min(axis=1)>=y0-1e-9)&(y.max(axis=1)<=y1+1e-9)&(z.min(axis=1)>=z0-1e-9)&(z.max(axis=1)<=z1+1e-9)
    planes=[('boundary_y',np.array([0.,-1,0]),x,False) for x in [y0,y1]]+[('boundary_z',np.array([0.,0,1]),x,False) for x in [z0,z1]]
    planes += [('y',np.array([0.,-1,0]),y0+i*h,True) for i in range(1,ny)]
    planes += [('z',np.array([0.,0,1]),z0+i*h,True) for i in range(1,nz)]
    planes += [('diagonal',np.array([0.,-1,1]),y0+z0+i*h,True) for i in range(1,ny+nz)]
    for k,(label,n,o,bounded) in enumerate(planes):
        v,f,parents,bary,added=cut(v,f,parents,bary,n,o,inside() if bounded else None)
        history.append(dict(plane=k,kind=label,offset=o,added=added,triangles=len(f)))
        if k%8==0 or k==len(planes)-1:write('grid-progress.json',dict(pid=os.getpid(),elapsed=time.monotonic()-started,planes=len(planes),history=history))
    topo=topology(f); assert not topo['not_two'] and not topo['bad_winding'],topo
    # Sample a single continuous PL function; boundary samples are exactly zero.
    yy,zz=np.meshgrid(y0+np.arange(ny+1)*h,z0+np.arange(nz+1)*h,indexing='ij');pts=np.c_[np.zeros(yy.size),-yy.ravel(),zz.ravel()]
    newtarget=runpy.run_path(str(H/'geology-field.py'))['target'](q,pts);oldq=json.loads((OLD/'previous-field-config.json').read_text());oldtarget=runpy.run_path(str(OLD/'previous-target.py'))['field'](oldq,pts,'fractured')
    distance=np.minimum.reduce([yy.ravel()-y0,y1-yy.ravel(),zz.ravel()-z0,z1-zz.ravel()]);fade=np.clip(distance/q['fade_m'],0,1);grid=((newtarget-oldtarget)*fade*q['strength']).reshape(ny+1,nz+1);grid[[0,-1],:]=0;grid[:,[0,-1]]=0
    y=-v[:,1];z=v[:,2];support=(y>=y0-1e-9)&(y<=y1+1e-9)&(z>=z0-1e-9)&(z<=z1+1e-9);ids=np.flatnonzero(support);gx=np.clip((y[ids]-y0)/h,0,ny);gz=np.clip((z[ids]-z0)/h,0,nz);iy=np.minimum(np.floor(gx).astype(int),ny-1);iz=np.minimum(np.floor(gz).astype(int),nz-1);u=gx-iy;t=gz-iz
    a=grid[iy,iz];b=grid[iy+1,iz];c=grid[iy,iz+1];d=grid[iy+1,iz+1];delta=np.where(u+t<=1,a+(b-a)*u+(c-a)*t,d+(c-d)*(1-u)+(b-d)*(1-t));nv=v.copy();nv[ids,0]+=delta
    reference=v.astype(np.float32);nv=nv.astype(np.float32);assert np.array_equal(nv[:,1:],reference[:,1:]);assert np.array_equal(nv[nv[:,2]<=0],reference[nv[:,2]<=0])
    reconstruction=np.einsum('fij,fjk->fik',bary,original_v[original_f[parents]]);error=float(abs(reconstruction-v[f]).max());assert error<1e-8,error
    np.savez_compressed(H/'grid-union.npz',vertices=nv,reference_vertices=reference,triangles=f,source_faces=parents,source_barycentric=bary.astype(np.float32),grid=grid,original_vertices=original_v,original_triangles=original_f)
    records=[];start=0
    for name,count in zip(names,counts):
        selected=(parents>=start)&(parents<start+count);faces=f[selected];used,inv=np.unique(faces,return_inverse=True);fv=nv[used];fr=reference[used];faces=inv.reshape(-1,3);ring=runpy.run_path(str(S/'shared-closure.py'))['ring'](faces)
        np.savez_compressed(H/('grid-'+name+'.npz'),vertices=fv,reference_vertices=fr,triangles=faces,source_faces=parents[selected]-start,source_barycentric=bary[selected].astype(np.float32),shared_boundary_vertex_ids=ring)
        areas=[]
        for coords in [fv,fv*np.array([100,-100,100],np.float32)]:
            xyz=coords[faces].astype(float);areas.append(np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5)
        records.append(dict(name=name,vertices=len(fv),triangles=len(faces),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),shared_boundary=len(ring)));start+=count
    write('grid-progress.json',dict(pid=os.getpid(),stage='intersection-screen',elapsed=time.monotonic()-started,history=history,records=records))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](nv,f)
    good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='CONFORMING55_GRID_GEOMETRY_PASS' if good else 'CONFORMING55_GRID_GEOMETRY_REJECTED',source_sha256=q['source_sha256'],records=records,topology=topo,proper_intersections=hits,nonadjacent_pairs_tested=tested,reconstruction_error_m=error,maximum_delta_m=float(abs(nv[:,0]-reference[:,0]).max()),source53_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Finite source float32 proper crossing screen excludes shared-vertex and coplanar containment. Piecewise-affine displacement fully conformed in float64 before source float32 quantization; root and visual review remain required.')
    write('grid-geometry.json',result);return {k:v for k,v in result.items() if k!='proper_intersections'}|dict(proper_intersection_count=len(hits))
