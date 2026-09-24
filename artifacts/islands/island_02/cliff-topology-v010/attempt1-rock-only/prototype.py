"""Rebuild the inspected upper shoulder with measured bedding on a clean radial chart."""
from pathlib import Path
import json,runpy,importlib.util,bpy,numpy as np,time
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not (H/'candidate.npz').exists();started=time.monotonic()
    d=np.load(H/'crest-inspection.npz');sel=np.load(H/'selected-crest.npz');review=json.loads((H/'crest-domain.json').read_text());assert not review['proper_boundary_crossings'] and len(review['boundary_loops'])==1 and not review['root_support_faces_affected']
    v=d['vertices'];f=d['triangles'];uv=d['corner_uv'];nn=d['normals'];roles=d['material_indices'];remove=sel['selected'];ring=sel['boundary'];chart=sel['chart'];boundary=chart[ring];nb=len(ring)
    helpers=runpy.run_path(str(H.with_name('cliff-topology-v008')/'prototype.py'));distances=helpers['distances'];cross=helpers['cross'];inside=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['inside'];field=runpy.run_path(str(H.with_name('cliff-panel-v005')/'fracture-field.py'));ramp=field['ramp']
    step=.07;xx,zz=np.meshgrid(np.arange(boundary[:,0].min()+step/2,boundary[:,0].max(),step),np.arange(boundary[:,1].min()+step/2,boundary[:,1].max(),step));grid=np.c_[xx.ravel(),zz.ravel()];grid=grid[inside(grid,boundary)];grid=grid[distances(grid,boundary)>.025];coords=np.r_[boundary,grid];constraints=[(i,(i+1)%nb) for i in range(nb)]
    pp,_,tt,orig,_,_=geometry.delaunay_2d_cdt([Vector(p) for p in coords],constraints,[list(range(nb))],1,1e-6,True);p=np.array([x[:] for x in pp]);tri=np.array(tt,np.int32);tri=tri[inside(p[tri].mean(1),boundary)];boundary_map={i:int(ring[j]) for i,ids in enumerate(orig) for j in ids if j<nb};assert len(boundary_map)==nb
    edge_set={tuple(sorted(e)) for e in np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])};reverse={v:k for k,v in boundary_map.items()};assert all(tuple(sorted([reverse[int(ring[a])],reverse[int(ring[b])]])) in edge_set for a,b in constraints)
    tree=BVHTree.FromObject(bpy.data.objects[q['object']],bpy.context.evaluated_depsgraph_get())
    def hit_radius(u,z):
        a=u/66;hit,_,_,r=tree.ray_cast(Vector((0,-161.16,z)),Vector((np.cos(a),-np.sin(a),0)),150);return r if hit is not None else np.nan
    # Measure the retained macro shoulder, then suppress only its existing small
    # relief in the evaluator so the direct scan is not added a second time.
    us=np.arange(boundary[:,0].min()-4,boundary[:,0].max()+4,.12);zs=np.arange(boundary[:,1].min()-4,boundary[:,1].max()+4,.12);raw=np.array([[hit_radius(u,z) for z in zs] for u in us]);filled=raw.copy()
    for i,row in enumerate(raw):
        good=np.isfinite(row);assert good.any();filled[i]=np.interp(zs,zs[good],row[good])
    base=field['blur'](field['blur'](filled,1.2/.12,1),1.3/.12,0);np.savez_compressed(H/'crest-envelope.npz',u=us,height=zs,raw=raw,base=base)
    target=field['sample'](base,np.degrees(us/66),zs,np.degrees(p[:,0]/66),p[:,1]);angle=np.degrees(p[:,0]/66);z=p[:,1]
    spec=importlib.util.spec_from_file_location('_crest_scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q['scan']});tex=scan.FIELD
    su=p[:,0]+.65*np.sin(p[:,0]*.06)+.4*np.sin(z*.17);sz=z+.5*np.sin(p[:,0]*.047+.8);sector=ramp((angle-90)/18);su+=sector*(5.7+.012*(p[:,0]-125)*(z-25)/20+.8*np.sin(p[:,0]*.071+z*.09));sz+=sector*(3.9+1.4*np.sin(p[:,0]*.052+.7)+.06*(p[:,0]-135));flank=ramp((angle-172)/28);su+=flank*(4.1+.06*(z-25)+.7*np.sin(p[:,0]*.041));sz+=flank*(-2.6+.045*(p[:,0]-220)+1.1*np.sin(p[:,0]*.057+.4))
    tx=(su/18.3%1)*tex.shape[1];tz=(sz/18.3%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0];residual=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*4;target-=residual
    weights=ramp(distances(p,boundary)/1.1);new=[];mapping=np.full(len(p),-1,np.int32);maximum_shift=0
    # Inherited ledge-tree456 stays below this patch; preserve its whole vertical
    # footprint clearance as well as the inspected support faces themselves.
    samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');foot=samples['points'][samples['plant_ids']==456];xy=foot[:,:2]*[1,-1]-q['center_native_m'];fa=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360;floor=np.linalg.norm(xy,axis=1).max()+.18;gw=ramp((angle-fa.min()+.55)/.4)*ramp((fa.max()+.55-angle)/.4)
    for i,(u,zz) in enumerate(p):
        if i in boundary_map:mapping[i]=boundary_map[i];continue
        radius=hit_radius(u,zz);assert np.isfinite(radius);rr=radius+np.clip(target[i]-radius,-1.6,1.6)*weights[i];limited=floor+.3*np.logaddexp(0,(rr-floor)/.3);rr+=(limited-rr)*gw[i]*weights[i];a=u/66;maximum_shift=max(maximum_shift,abs(rr-radius));mapping[i]=len(v)+len(new);new.append((rr*np.cos(a),-rr*np.sin(a)-161.16,zz))
    vv=np.r_[v,np.array(new,np.float32)];pf=mapping[tri];signed=cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]);pf[signed<0]=pf[signed<0,::-1];tri[signed<0]=tri[signed<0,::-1];assert abs(signed).min()>1e-10
    ff=np.r_[f[~remove],pf];retained=np.flatnonzero(~remove);used=np.unique(ff);remap=np.full(len(vv),-1,np.int32);remap[used]=np.arange(len(used));ff=remap[ff];vv=vv[used];affected=np.arange(len(ff))>=len(retained);assert np.array_equal(vv[ff[~affected]],v[f[~remove]])
    np.savez_compressed(H/'candidate.npz',vertices=vv,triangles=ff,material_indices=np.r_[roles[~remove],np.zeros(len(pf),np.int32)],corner_uv=np.r_[uv[~remove],(p[tri]/4).astype(np.float32)],normals=np.r_[nn[~remove],np.zeros((len(pf),3,3),np.float32)],affected_faces=affected,parent_face_ids=np.r_[retained,np.full(len(pf),-1,np.int32)],parent_vertex_ids=np.where(used<len(v),used,-1),seam_parent_vertex_ids=ring,parameter_points=p,parameter_triangles=tri,parameter_vertex_ids=remap[mapping],parameter_face_ids=np.arange(len(retained),len(ff)))
    out=dict(result='CREST_CONNECTED_CANDIDATE',source_saved=False,native_accepted=False,removed_faces=int(remove.sum()),new_faces=len(pf),vertices=len(vv),triangles=len(ff),seam_vertices_exact=nb,outside_faces_positions_uv_normals_exact=len(retained),relief_source=q['scan'],maximum_radial_change_m=maximum_shift,minimum_projected_triangle_area_m2=float(abs(signed).min()/2),chart_step_m=step,seam_blend_m=1.1,macro_filter_m=[1.3,1.2],scope='Only inspected connected upper-rock patch is rebuilt. Direct archived measured bedding uses the retained lower wall mapping. No blanket smoothing, new random displacement, normal relaxation, soil or plant changes.',elapsed=time.monotonic()-started);(H/'geometry-review.json').write_text(json.dumps(out,indent=2)+'\n');return out
