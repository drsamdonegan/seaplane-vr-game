"""Replace the affine lower relief interpolation, without increasing mesh density.

The relief and X-compression coefficients use common functions of Y/Z.
Source61's accepted waterline collar and the support perimeter receive a smooth fade.
Finite geometry/precision checks remain mandatory; this map alone is not a proof.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,time
H=Path(__file__).parent;S=H.with_name('cliff-cage-v061');P=H.with_name('cliff-cage-v060')
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def cubic_weight(t):
    return np.stack([-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3],axis=1)
def evaluate(grid,y,z,kind):
    gy=np.clip((y-178.137)/.25,0,104);gz=np.clip((z-.837)/.25,0,64)
    iy=np.minimum(np.floor(gy).astype(int),103);iz=np.minimum(np.floor(gz).astype(int),63);u=gy-iy;t=gz-iz
    if kind=='affine':
        a=grid[iy,iz];b=grid[iy+1,iz];c=grid[iy,iz+1];e=grid[iy+1,iz+1]
        return np.where(u+t<=1,a+(b-a)*u+(c-a)*t,e+(c-e)*(1-u)+(b-e)*(1-t))
    wy=cubic_weight(u);wz=cubic_weight(t);out=np.zeros(len(y))
    for a in range(4):
        for b in range(4):out+=wy[:,a]*wz[:,b]*grid[np.clip(iy+a-1,0,104),np.clip(iz+b-1,0,64)]
    return out
def edge_report(v,f):
    p=v[f].astype(float);cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);gn=cross/np.linalg.norm(cross,axis=1)[:,None];c=p.mean(1)
    core=(c[:,0]<65)&(-c[:,1]>180.137)&(-c[:,1]<202.137)&(c[:,2]>3)&(c[:,2]<14.837)
    ids=np.flatnonzero(core);sf=f[ids];edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);owners=np.tile(ids,3)
    e=np.sort(edges,axis=1);order=np.lexsort((e[:,1],e[:,0]));se=e[order];same=np.all(se[1:]==se[:-1],axis=1);k=np.flatnonzero(same);left=owners[order[k]];right=owners[order[k+1]]
    angles=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',gn[left],gn[right]),-1,1)))
    ev=v[se[k]];gy=(-ev[:,:,1]-178.137)/.25;gz=(ev[:,:,2]-.837)/.25
    on_y=(abs(gy-np.round(gy)).max(1)<.003)&(abs(gy[:,1]-gy[:,0])<.003)
    on_z=(abs(gz-np.round(gz)).max(1)<.003)&(abs(gz[:,1]-gz[:,0])<.003)
    diagonal=gy+gz;on_d=(abs(diagonal-np.round(diagonal)).max(1)<.004)&(abs(diagonal[:,1]-diagonal[:,0])<.004)
    cell=on_y|on_z|on_d
    def stats(a):return dict(count=len(a),median=float(np.median(a)) if len(a) else None,p90=float(np.percentile(a,90)) if len(a) else None,over26=int((a>26).sum()),over14=int((a>14).sum()))
    return dict(core_faces=len(ids),cell_edges=stats(angles[cell]),other_edges=stats(angles[~cell]))
def run(prefix='cubic',folds=None):
    started=time.monotonic();q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend'
    assert not (H/(prefix+'-geometry.json')).exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    grids=np.load(P/'fine-union.npz');delta_grid=grids['grid'];sample_grid=grids['grid_samples'][:,0].reshape(105,65).astype(float)
    yy,zz=np.meshgrid(178.137+np.arange(105)*.25,.837+np.arange(65)*.25,indexing='ij')
    fade=ramp(np.minimum.reduce([yy-178.137,204.137-yy,zz-.837,16.837-zz])/2)
    records=[];arrays=[];faces=[];rings=[];offset=0
    closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
    for sector in ['04','05']:
        name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));ref=d['blender_vertices_m'];prior=d['refined61_reference_vertices'];f=d['triangles'];v=ref.copy();used=np.unique(f);y=-prior[used,1].astype(float);z=prior[used,2].astype(float)
        mask=(prior[used,0]<65)&(y>178.137)&(y<204.137)&(z>.837)&(z<16.837);ids=used[mask];y=y[mask];z=z[mask];x=prior[ids,0].astype(float)
        # Reproduce the prior equation's independent interpolation terms, then
        # replace those terms with bicubic values on the same quarter-metre samples.
        def field(kind):return evaluate(delta_grid,y,z,kind)-.82*evaluate(fade,y,z,kind)*(x-evaluate(sample_grid,y,z,kind))
        delta=field('cubic')-field('affine')
        w=ramp(np.minimum.reduce([y-178.137,204.137-y,z-.837,16.837-z])/.5)
        radius=np.hypot(y-200.025,z-2.03);w*=ramp((radius-1.5)/.75)
        for fold in folds or []:
            lo=np.array(fold['inner_min_yz']);hi=np.array(fold['inner_max_yz'])
            distance=np.maximum.reduce([lo[0]-y,y-hi[0],lo[1]-z,z-hi[1],np.zeros(len(y))])
            w*=ramp(distance/fold['fade_m'])
        scale_before=1-.82*evaluate(fade,y,z,'affine');scale_after=1-.82*evaluate(fade,y,z,'cubic')
        relative_scale=1+w*(scale_after-scale_before)/scale_before
        assert relative_scale.min()>0
        v[ids,0]=(v[ids,0].astype(float)+delta*w).astype(np.float32)
        assert np.array_equal(v[:,1:],ref[:,1:])
        unused=np.ones(len(v),bool);unused[used]=False;assert np.array_equal(v[unused],ref[unused])
        external=closure['masks'](name,d['before_triangles'])[int(sector)-4][d['parent_faces']]
        assert np.array_equal(v[np.unique(f[external])],ref[np.unique(f[external])])
        ring=d['shared_boundary_vertex_ids'];rings.append({tuple(sorted((v[a].tobytes(),v[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))})
        areas=[]
        for coords in [v,v*np.array([100,-100,100],np.float32)]:
            p=coords[f].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
        records.append(dict(name=name,vertices=len(v),used_vertices=len(used),triangles=len(f),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),changed_vertices=int(np.any(v!=ref,axis=1).sum()),maximum_additional_x_m=float(abs(v[:,0]-ref[:,0]).max()),minimum_relative_x_scale=float(relative_scale.min()),before_edges=edge_report(ref,f),after_edges=edge_report(v,f)))
        np.savez_compressed(H/(prefix+'-'+name+'.npz'),vertices=v,reference_vertices=ref,triangles=f)
        compact=v[used];lookup=np.full(len(v),-1,np.int32);lookup[used]=np.arange(len(used));arrays.append(compact);faces.append(lookup[f]+offset);offset+=len(compact)
        write(prefix+'-progress.json',dict(pid=os.getpid(),stage='geometry_and_dihedral',records=records,elapsed=time.monotonic()-started))
    assert rings[0]==rings[1]
    v=np.concatenate(arrays);f=np.concatenate(faces);u,inv=np.unique(v,axis=0,return_inverse=True);f=inv[f]
    topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topology['not_two'] and not topology['bad_winding']
    write(prefix+'-progress.json',dict(pid=os.getpid(),stage='intersection_screen',records=records,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](u,f)
    good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='CONTINUOUS62_GEOMETRY_PASS' if good else 'CONTINUOUS62_GEOMETRY_REJECTED',source_sha256=q['source_sha256'],records=records,triangles=len(f),welded_vertices=len(u),topology=topology,paired_boundary_edges=len(rings[0]),proper_intersections=hits,nonadjacent_pairs_tested=tested,source61_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Catmull-Rom bicubic replacement of existing0.25m affine relief terms; same source61 topology/UV/lineage, only used X coordinates change. Accepted1.5m waterline collar and support perimeter faded. Complete finite crossing screen excludes shared-vertex neighbours/coplanar containment. No gate changes; shading, roots and visual judgement pending.')
    write(prefix+'-geometry.json',result);return result
