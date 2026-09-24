"""Retopologize the folded wall with a connected chart and measured sedimentary relief."""
from pathlib import Path
import json,runpy,bpy,numpy as np,time
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def h(a,b):return float(np.mod(np.sin(a*127.1+b*311.7+29.3)*43758.5453,1))
def clip(poly,n,c):
    out=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        da=float(a@n-c);db=float(b@n-c)
        if da<=1e-9:out.append(a)
        if (da<0)!=(db<0):out.append(a+(b-a)*(da/(da-db)))
    return np.array(out).reshape(-1,2)
def distances(points,poly):
    a=poly;b=np.roll(poly,-1,axis=0);ab=b-a;out=[]
    for off in range(0,len(points),1024):
        p=points[off:off+1024];t=np.clip(((p[:,None]-a)*ab).sum(2)/np.maximum((ab*ab).sum(1),1e-20),0,1);out.extend(np.linalg.norm(p[:,None]-(a+ab*t[:,:,None]),axis=2).min(1))
    return np.array(out)
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not (H/'candidate.npz').exists();start=time.monotonic()
    d=np.load(H/'inspection.npz');selected=np.load(H/'selected-patch.npz');v=d['vertices'];f=d['triangles'];roles=d['material_indices'];uv=d['corner_uv'];nn=d['normals'];remove=selected['selected'];ring=selected['boundary'];chart=d['chart'];boundary=chart[ring]
    assert not json.loads((H/'chart-inspection.json').read_text())['boundary_proper_crossings']
    inside=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['inside'];coords=boundary.tolist();sizes=selected['ring_sizes'];offsets=np.r_[0,np.cumsum(sizes)];loops=[np.arange(a,b) for a,b in zip(offsets[:-1],offsets[1:])]
    constraints=[(int(a),int(b)) for loop in loops for a,b in zip(loop,np.roll(loop,-1))]
    def domain_inside(p):
        mask=inside(p,boundary[loops[0]])
        for loop in loops[1:]:mask &= ~inside(p,boundary[loop])
        return mask
    def domain_distance(p):return np.minimum.reduce([distances(p,boundary[loop]) for loop in loops])
    def add(p):coords.append(np.array(p).tolist())
    step=q['point_spacing_m'];xx,zz=np.meshgrid(np.arange(boundary[:,0].min()+step/2,boundary[:,0].max(),step),np.arange(boundary[:,1].min()+step/2,boundary[:,1].max(),step));grid=np.c_[xx.ravel(),zz.ravel()];grid=grid[domain_inside(grid)];grid=grid[domain_distance(grid)>.05]
    for p in grid:add(p)
    points,_,tris,orig,_,_=geometry.delaunay_2d_cdt([Vector(p) for p in coords],list(set(tuple(sorted(e)) for e in constraints)),[loops[0].tolist()],1,1e-6,True)
    points=np.array([p[:] for p in points]);tris=np.array(tris,np.int32);tris=tris[domain_inside(points[tris].mean(1))];boundary_map={}
    for i,ids in enumerate(orig):
        matches=[j for j in ids if j<len(ring)];assert len(matches)<=1
        if matches:boundary_map[i]=int(ring[matches[0]])
    assert len(boundary_map)==len(ring),'Every original seam vertex must remain distinct'
    edge_set={tuple(sorted(e)) for e in np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])};reverse={v:k for k,v in boundary_map.items()};assert all(tuple(sorted([reverse[int(ring[a])],reverse[int(ring[b])]])) in edge_set for a,b in constraints)
    field=runpy.run_path(str(H.with_name('cliff-panel-v005')/'fracture-field.py'));env=np.load(H/'parent-envelope.npz');raw=env['raw'];filled=raw.copy();heights=env['heights'];angles=env['angles']
    for i in range(len(raw)):
        good=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[good],raw[i,good])
    base=field['blur'](field['blur'](filled,q['base_filter_m'][1]/(heights[1]-heights[0]),1),q['base_filter_m'][0]/(np.radians(angles[1]-angles[0])*66),0)
    angle=np.degrees(points[:,0]/66);target=field['sample'](base,angles,heights,angle,points[:,1]);tree=BVHTree.FromObject(bpy.data.objects[q['object']],bpy.context.evaluated_depsgraph_get());new=[];mapping=np.full(len(points),-1,np.int32);rays=[];weights=field['ramp'](domain_distance(points)/q['seam_blend_m'])
    import importlib.util
    spec=importlib.util.spec_from_file_location('_topology_scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q['scan']})
    # Higher scan heights project toward the lagoon. The rebuilt parameterization
    # avoids retaining the parent's folded and sliver triangles beneath the relief.
    keep=field['ramp']((angle-9)/8)*field['ramp']((60-angle)/8)*field['ramp']((points[:,1]-3)/4)*field['ramp']((33-points[:,1])/4)
    vary=1-keep;scan_u=points[:,0]+vary*(.65*np.sin(points[:,0]*.06)+.4*np.sin(points[:,1]*.17));scan_z=points[:,1]+vary*.5*np.sin(points[:,0]*.047+.8)
    sector=field['ramp']((angle-90)/18)
    scan_u+=sector*(5.7+.012*(points[:,0]-125)*(points[:,1]-25)/20+.8*np.sin(points[:,0]*.071+points[:,1]*.09))
    scan_z+=sector*(3.9+1.4*np.sin(points[:,0]*.052+.7)+.06*(points[:,0]-135))
    # Preserve the preceding sector at the join, then gradually rotate/shear the
    # direct scan coordinates across the new flank to avoid copied vertical columns.
    flank=field['ramp']((angle-172)/28)
    scan_u+=flank*(4.1+.06*(points[:,1]-25)+.7*np.sin(points[:,0]*.041))
    scan_z+=flank*(-2.6+.045*(points[:,0]-220)+1.1*np.sin(points[:,0]*.057+.4))
    tex=scan.FIELD;tx=(scan_u/q['scan']['scan_width_m']%1)*tex.shape[1];tz=(scan_z/q['scan']['scan_height_m']%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
    residual=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*q['scan']['scan_relief_m'];target-=residual
    guard=q['actual_root_clearance'];samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');foot=samples['points'][samples['plant_ids']==guard['plant']];footxy=foot[:,:2]*[1,-1]-q['center_native_m'];footangle=np.degrees(np.arctan2(footxy[:,1],footxy[:,0]))%360
    floor=float(np.linalg.norm(footxy,axis=1).max())+guard['radial_margin_m'];lo=float(footangle.min())-guard['angular_full_margin_degrees'];hi=float(footangle.max())+guard['angular_full_margin_degrees'];fade=guard['angular_falloff_degrees']
    guard_weights=field['ramp']((angle-lo+fade)/fade)*field['ramp']((hi+fade-angle)/fade)
    missing=[];newuv=[];maximum_shift=0;guarded_points=0;maximum_guard_shift=0

    for i,(u,z) in enumerate(points):
        if i in boundary_map:mapping[i]=boundary_map[i];continue
        a=u/66;direction=Vector((np.cos(a),-np.sin(a),0));hit,normal,index,radius=tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],z)),direction,150)
        if hit is None:missing.append(i);continue
        rr=radius+(target[i]-radius)*weights[i]
        if z>guard['above_height_m'] and guard_weights[i]>0:
            soft=guard['softness_m'];limited=floor+soft*np.logaddexp(0,(rr-floor)/soft);shift=(limited-rr)*guard_weights[i];rr+=shift;guarded_points+=1;maximum_guard_shift=max(maximum_guard_shift,float(shift))
        maximum_shift=max(maximum_shift,abs(rr-radius));mapping[i]=len(v)+len(new);new.append([rr*np.cos(a)+q['center_native_m'][0],-rr*np.sin(a)-q['center_native_m'][1],z]);newuv.append([u/q['uv_tile_m'],z/q['uv_tile_m']]);rays.append(radius)
    assert not missing,dict(missing=missing[:12],count=len(missing))
    vv=np.concatenate([v,np.array(new,np.float32)]);pf=mapping[tris];area=cross(points[tris[:,1]]-points[tris[:,0]],points[tris[:,2]]-points[tris[:,0]]);pf[area<0]=pf[area<0,::-1];assert np.all(abs(area)>1e-10)
    ff=np.concatenate([f[~remove],pf]);new_chart=np.zeros((len(vv),2),np.float32);new_chart[:len(v)]=chart/q['uv_tile_m'];new_chart[len(v):]=newuv;new_uv=new_chart[pf];new_nn=np.zeros((len(pf),3,3),np.float32)
    retained_ids=np.flatnonzero(~remove);used=np.unique(ff);remap=np.full(len(vv),-1,np.int32);remap[used]=np.arange(len(used));ff=remap[ff];vv=vv[used];affected=np.arange(len(ff))>=len(retained_ids)
    assert np.array_equal(vv[ff[~affected]],v[f[~remove]])
    assert min(x[2] for x in new)>=3, 'Do not rebuild submerged terrain or shore below3m'
    np.savez_compressed(H/'candidate.npz',vertices=vv,triangles=ff,material_indices=np.r_[roles[~remove],np.zeros(len(pf),np.int32)],corner_uv=np.concatenate([uv[~remove],new_uv]),normals=np.concatenate([nn[~remove],new_nn]),affected_faces=affected,parent_face_ids=np.r_[retained_ids,np.full(len(pf),-1,np.int32)],parent_vertex_ids=np.where(used<len(v),used,-1),seam_parent_vertex_ids=ring,parameter_points=points,parameter_triangles=tris)
    report=dict(result='COHERENT_PATCH_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False,removed_faces=int(remove.sum()),new_faces=len(pf),vertices=len(vv),triangles=len(ff),seam_vertices_exact=len(ring),outside_faces_positions_uv_normals_exact=len(retained_ids),relief_source=q['scan'],relief_range_m=[float(residual.min()),float(residual.max())],maximum_radial_change_from_first_hit_m=maximum_shift,minimum_projected_triangle_area_m2=float(abs(area).min()/2),cdt_vertices=len(points),elapsed=time.monotonic()-start)
    report['actual_root_clearance']=dict(plant=guard['plant'],floor_radius_m=floor,full_angle_degrees=[lo,hi],guarded_points=guarded_points,maximum_outward_guard_shift_m=maximum_guard_shift)
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
