"""Retopologize a continuous inner-wall patch around irregular fracture faces."""
from pathlib import Path
import json,runpy,bpy,numpy as np,time
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def h(a,b):return float(np.mod(np.sin(a*127.1+b*311.7+29.3)*43758.5453,1))
def noise(x,y,seed):
    ix=np.floor(x);iy=np.floor(y);tx=x-ix;ty=y-iy;tx=tx*tx*(3-2*tx);ty=ty*ty*(3-2*ty)
    def hv(a,b):return np.mod(np.sin(a*127.1+b*311.7+seed*73.23)*43758.5453,1)
    return (1-tx)*((1-ty)*hv(ix,iy)+ty*hv(ix,iy+1))+tx*((1-ty)*hv(ix+1,iy)+ty*hv(ix+1,iy+1))-.5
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
    lo=boundary.min(0)+q['core_inset_m'];hi=boundary.max(0)-q['core_inset_m'];rect=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]]);inside=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['inside'];assert inside(rect,boundary).all()
    seeds=[]
    for row,z in enumerate(q['bed_centres_m']):
        x=lo[0]-10+7*h(row,13);col=0
        while x<hi[0]+10:
            seeds.append([x,z+q['bed_jitter_m']*(h(row,col+15)-.5),row,col]);x+=q['seed_width_m'][0]+np.ptp(q['seed_width_m'])*h(row+3,col+19);col+=1
    seeds=np.array(seeds);metric=np.array([q['metric_x'],1]);scaled=seeds[:,:2]*metric;cells=[]
    for i,a in enumerate(scaled):
        poly=rect*metric
        for j,b in enumerate(scaled):
            if i!=j:
                poly=clip(poly,b-a,(b@b-a@a)/2)
                if len(poly)<3:break
        if len(poly)<3:continue
        poly/=metric;cells.append((i,poly))
    coords=boundary.tolist();constraints=[];lookup={};vertex_cells={}
    def key(p):return tuple(np.round(p,6))
    def plane(i,p):
        s=seeds[i];offset=q['face_relief_m']*(h(s[2]+5,s[3]+8)-.5);slope=(p-s[:2])*np.array(q['face_slopes'])*np.array([h(s[2]+23,s[3]+6)-.5,h(s[2]+33,s[3]+26)-.5]);return offset+slope.sum(-1)
    for i,poly in cells:
        for p in poly:vertex_cells.setdefault(key(p),[]).append(i)
    shared={k:np.mean([plane(i,np.array(k)) for i in ids]) for k,ids in vertex_cells.items()}
    def edge_props(a,b):
        mid=(a+b)/2;horizontal=abs(a[0]-b[0])>1.5*abs(a[1]-b[1]);fraction=q['horizontal_joint_fraction'] if horizontal else q['vertical_joint_fraction'];hv=h(round(mid[0],4),round(mid[1],4));width=q['joint_width_m']*(.7+hv);depth=q['joint_depth_m']*(.5+hv) if hv<fraction else 0.;return width,depth
    def add(p):
        k=tuple(np.round(p,6))
        if k not in lookup:lookup[k]=len(coords);coords.append(np.array(p).tolist())
        return lookup[k]
    for i,poly in cells:
        for outline in [poly]:
            ids=[add(p) for p in outline];constraints.extend(zip(ids,np.roll(ids,-1)))
        inset=poly.copy()
        for a,b in zip(poly,np.roll(poly,-1,axis=0)):
            ab=b-a;n=np.array([ab[1],-ab[0]])/np.linalg.norm(ab);inset=clip(inset,n,a@n-edge_props(a,b)[0])
            if len(inset)<3:break
        if len(inset)>=3:
            ids=[add(p) for p in inset];constraints.extend(zip(ids,np.roll(ids,-1)))
    step=q['point_spacing_m'];xx,zz=np.meshgrid(np.arange(boundary[:,0].min()+step/2,boundary[:,0].max(),step),np.arange(boundary[:,1].min()+step/2,boundary[:,1].max(),step));grid=np.c_[xx.ravel(),zz.ravel()];grid=grid[inside(grid,boundary)];grid=grid[distances(grid,boundary)>.16]
    for p in grid:add(p)
    points,_,tris,orig,_,_=geometry.delaunay_2d_cdt([Vector(p) for p in coords],list(set(tuple(sorted(e)) for e in constraints)),[list(range(len(ring)))],1,1e-6,True)
    points=np.array([p[:] for p in points]);tris=np.array(tris,np.int32);boundary_map={}
    for i,ids in enumerate(orig):
        matches=[j for j in ids if j<len(ring)];assert len(matches)<=1
        if matches:boundary_map[i]=int(ring[matches[0]])
    assert len(boundary_map)==len(ring),'Every original seam vertex must remain distinct'
    edge_set={tuple(sorted(e)) for e in np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])};reverse={v:k for k,v in boundary_map.items()};assert all(tuple(sorted([reverse[int(a)],reverse[int(b)]])) in edge_set for a,b in zip(ring,np.roll(ring,-1)))
    field=runpy.run_path(str(H.with_name('cliff-panel-v005')/'fracture-field.py'));env=np.load(H.with_name('cliff-panel-v001')/'parent-envelope.npz');raw=env['raw'];filled=raw.copy();heights=env['heights'];angles=env['angles']
    for i in range(len(raw)):
        good=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[good],raw[i,good])
    base=field['blur'](field['blur'](filled,q['base_filter_m'][1]/(heights[1]-heights[0]),1),q['base_filter_m'][0]/(np.radians(angles[1]-angles[0])*66),0)
    angle=np.degrees(points[:,0]/66);target=field['sample'](base,angles,heights,angle,points[:,1]);tree=BVHTree.FromObject(bpy.data.objects[q['object']],bpy.context.evaluated_depsgraph_get());new=[];mapping=np.full(len(points),-1,np.int32);rays=[];weights=field['ramp'](distances(points,boundary)/q['seam_blend_m']);core=np.clip(np.min(np.c_[points-lo,hi-points],axis=1)/.7,0,1)
    for i,poly in cells:
        ids=np.flatnonzero(inside(points,poly));a=poly;b=np.roll(poly,-1,axis=0);ab=b-a;inward=np.c_[-ab[:,1],ab[:,0]]/np.linalg.norm(ab,axis=1)[:,None];margin=((points[ids,None]-a)*inward).sum(2);props=np.array([edge_props(x,y) for x,y in zip(a,b)]);t=field['ramp'](margin/props[:,0]);w=t.prod(1);edge_weights=1-t;den=np.maximum(edge_weights.sum(1),1e-10);u=np.clip(((points[ids,None]-a)*ab).sum(2)/(ab*ab).sum(1),0,1);va=np.array([shared[key(p)] for p in a]);vb=np.array([shared[key(p)] for p in b]);edge=(1-u)*va+u*vb+props[:,1]*np.sin(np.pi*u)**2;edge_value=(edge*edge_weights).sum(1)/den
        target[ids]+=(edge_value*(1-w)+plane(i,points[ids])*w)*core[ids]
    for layer,(amplitude,length) in enumerate(zip(q['weathering_amplitudes_m'],q['weathering_lengths_m'])):
        target+=amplitude*noise(points[:,0]/(length*1.8),points[:,1]/length,layer+71)*core
    missing=[];newuv=[];maximum_shift=0
    for i,(u,z) in enumerate(points):
        if i in boundary_map:mapping[i]=boundary_map[i];continue
        a=u/66;direction=Vector((np.cos(a),-np.sin(a),0));hit,normal,index,radius=tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],z)),direction,100)
        if hit is None:missing.append(i);continue
        rr=radius+(target[i]-radius)*weights[i];maximum_shift=max(maximum_shift,abs(rr-radius));mapping[i]=len(v)+len(new);new.append([rr*np.cos(a)+q['center_native_m'][0],-rr*np.sin(a)-q['center_native_m'][1],z]);newuv.append([u/q['uv_tile_m'],z/q['uv_tile_m']]);rays.append(radius)
    assert not missing,dict(missing=missing[:12],count=len(missing))
    vv=np.concatenate([v,np.array(new,np.float32)]);pf=mapping[tris];area=cross(points[tris[:,1]]-points[tris[:,0]],points[tris[:,2]]-points[tris[:,0]]);pf[area<0]=pf[area<0,::-1];assert np.all(abs(area)>1e-10)
    ff=np.concatenate([f[~remove],pf]);new_chart=np.zeros((len(vv),2),np.float32);new_chart[:len(v)]=chart/q['uv_tile_m'];new_chart[len(v):]=newuv;new_uv=new_chart[pf];new_nn=np.zeros((len(pf),3,3),np.float32)
    retained_ids=np.flatnonzero(~remove);used=np.unique(ff);remap=np.full(len(vv),-1,np.int32);remap[used]=np.arange(len(used));ff=remap[ff];vv=vv[used];affected=np.arange(len(ff))>=len(retained_ids)
    assert np.array_equal(vv[ff[~affected]],v[f[~remove]])
    np.savez_compressed(H/'candidate.npz',vertices=vv,triangles=ff,material_indices=np.r_[roles[~remove],np.zeros(len(pf),np.int32)],corner_uv=np.concatenate([uv[~remove],new_uv]),normals=np.concatenate([nn[~remove],new_nn]),affected_faces=affected,parent_face_ids=np.r_[retained_ids,np.full(len(pf),-1,np.int32)],parent_vertex_ids=np.where(used<len(v),used,-1),seam_parent_vertex_ids=ring,parameter_points=points,parameter_triangles=tris)
    report=dict(result='COHERENT_PATCH_TEMPORARY_CANDIDATE',source_saved=False,native_accepted=False,removed_faces=int(remove.sum()),new_faces=len(pf),vertices=len(vv),triangles=len(ff),seam_vertices_exact=len(ring),outside_faces_positions_uv_normals_exact=len(retained_ids),fracture_cells=len(cells),maximum_radial_change_from_first_hit_m=maximum_shift,minimum_projected_triangle_area_m2=float(abs(area).min()/2),cdt_vertices=len(points),elapsed=time.monotonic()-start)
    (H/'geometry-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
