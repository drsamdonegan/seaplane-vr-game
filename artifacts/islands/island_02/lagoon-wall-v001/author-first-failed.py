"""Blender MCP: continuously reshape the actual rear wall with unequal limestone shelves."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(a,sigma,axis):
    radius=int(math.ceil(3*sigma));x=np.arange(-radius,radius+1);w=np.exp(-.5*(x/sigma)**2);w/=w.sum()
    pads=[(0,0)]*2;pads[axis]=(radius,radius);p=np.pad(a,pads,mode='edge');result=np.zeros_like(a)
    for i,weight in enumerate(w):
        slices=[slice(None),slice(None)];slices[axis]=slice(i,i+a.shape[axis]);result+=weight*p[tuple(slices)]
    return result
def run():
    q=json.loads((OUT/'authoring-config.json').read_text());source=ROOT/q['source'];target=OUT/'DriftwoodCove_LagoonWall.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['source_sha256'] and not target.exists()
    assert len(bpy.data.objects)==840
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']];base=np.load(OUT/'retained-arrays.npz')
    poses={o.name:[list(row) for row in o.matrix_world] for o in bpy.data.objects}
    untouched={o.name:G['signature'](o) for o in bpy.data.objects if o.name.startswith('SM_Island02_') and o.name not in names}
    columns=[];zs=np.arange(0,q['z_max_m']+q['z_sample_m']*.5,q['z_sample_m'])
    for name in names:
        v=base[name+'_vertices'];actual=np.array([tuple(x.co) for x in bpy.data.objects[name].data.vertices],np.float32);assert np.array_equal(v,actual)
        grid=v[:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=2)
        u=(np.arctan2(xy[:,5,1],xy[:,5,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        for j in range(145):
            z=grid[j,5:133,2];assert np.all(np.diff(z)>0)
            columns.append((round(float(u[j]),5),np.interp(zs,z,r[j,5:133]),float(z[-1])))
    columns.sort(key=lambda x:x[0]);unique={}
    for u,r,top in columns:
        if u in unique:assert np.max(np.abs(unique[u][0]-r))<.001 and abs(unique[u][1]-top)<.001
        else:unique[u]=(r,top)
    us=np.array(sorted(unique));old=np.array([unique[u][0] for u in us]);tops=np.array([unique[u][1] for u in us])
    filtered=blur(blur(old,q['smoothing_sigma_z_m']/q['z_sample_m'],1),q['smoothing_sigma_u_m']/np.median(np.diff(us)),0)
    np.savez_compressed(OUT/'wall-field.npz',u_m=us,z_m=zs,retained_radius_m=old,filtered_radius_m=filtered,top_m=tops)
    def sample(table,u,z):
        i=np.clip(np.searchsorted(us,u)-1,0,len(us)-2);s=np.clip((u-us[i])/(us[i+1]-us[i]),0,1)
        j=np.clip(np.floor(z/q['z_sample_m']).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/q['z_sample_m'],0,1)
        return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
    def relief(u,z):
        strat=z-q['bed_dip_m_per_m']*u-q['bedding_warp_amplitude_m']*np.sin(u/q['bedding_warp_scale_m']);value=np.zeros_like(u)
        heights=q['bed_heights_m'];gains=np.array(q['lateral_gains']);knots=q['lateral_knots_m']
        for k,(lo,hi,amplitude) in enumerate(zip(heights[:-1],heights[1:],q['bed_amplitudes_m'])):
            t=(strat-lo)/(hi-lo);valid=(t>=0)&(t<1)
            gain=np.interp(u,knots,np.roll(gains,k*3%len(gains)))
            value+=valid*amplitude*gain*np.interp(t,q['bed_profile_fraction'],q['bed_profile_radius'])
        for f in q['fractures']:
            lo,hi=f['z'];t=np.clip((z-lo)/(hi-lo),0,1);centre=f['u']+f['drift']*(t-.5)
            value+=f['depth']*np.maximum(0,1-np.abs(u-centre)/f['width'])*smooth(lo,lo+2,z)*(1-smooth(hi-2,hi,z))
        return value
    records=[];old_all=[];new_all=[]
    for o in sorted(bpy.data.objects,key=lambda x:x.name):
        if not o.name.startswith('SM_Island02_'):continue
        mesh=o.data;v=np.array([tuple(x.co) for x in mesh.vertices],np.float32);new=v.copy();old_all.append(v)
        if o.name in names:
            f=np.array([tuple(x.vertices) for x in mesh.polygons],np.int32);assert np.array_equal(f,base[o.name+'_faces'])
            xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=1);u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
            shell=sample(old,u,z);top=np.interp(u,us,tops)
            w=(1-smooth(q['lateral_extent_m']-q['lateral_fade_m'],q['lateral_extent_m'],np.abs(u)))*smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))*(1-smooth(*q['shell_distance_fade_m'],np.abs(r-shell)))
            delta=((1-q['old_relief_fraction'])*(sample(filtered,u,z)-r)+relief(u,z))*w
            active=w>1e-9;assert np.max(np.abs(delta))<q['maximum_displacement_m']
            new[active,:2]=((xy[active]*(1+delta[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]).astype(np.float32)
            changed=np.any(v!=new,axis=1);assert np.array_equal(v[:,2],new[:,2]) and not np.any(changed & (z<=q['lower_fade_m'][0]))
            uv=G['array'](mesh.uv_layers.active.data,'uv',2,np.float32);mi=G['array'](mesh.polygons,'material_index',1,np.int32)
            mesh.vertices.foreach_set('co',new.ravel());mesh.update()
            assert np.array_equal(uv,G['array'](mesh.uv_layers.active.data,'uv',2,np.float32)) and np.array_equal(mi,G['array'](mesh.polygons,'material_index',1,np.int32))
            bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update();area=min(face.calc_area() for face in bm.faces);volume=bm.calc_volume(signed=True)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and area>1e-10 and volume>0;bm.free()
            records.append(dict(name=o.name,changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.max(np.linalg.norm(new-v,axis=1))),vertices=len(v),triangles=len(f),minimum_area_m2=area,volume_m3=volume,uv_and_materials_exact=True,topology_exact=True,all_z_exact=True))
        new_all.append(new)
    old_flat=np.concatenate(old_all);new_flat=np.concatenate(new_all);_,inverse,count=np.unique(old_flat.view('V12').ravel(),return_inverse=True,return_counts=True)
    lo=np.full((len(count),3),np.inf);hi=np.full((len(count),3),-np.inf);np.minimum.at(lo,inverse,new_flat);np.maximum.at(hi,inverse,new_flat)
    assert np.max(hi[count>1]-lo[count>1])==0
    assert all(G['signature'](bpy.data.objects[name])==signature for name,signature in untouched.items())
    assert poses=={o.name:[list(row) for row in o.matrix_world] for o in bpy.data.objects}
    saved_signatures={o.name:G['signature'](o) for o in bpy.data.objects if o.name.startswith('SM_Island02_')}
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840 and poses=={o.name:[list(row) for row in o.matrix_world] for o in bpy.data.objects}
    assert saved_signatures=={o.name:G['signature'](o) for o in bpy.data.objects if o.name.startswith('SM_Island02_')}
    (OUT/'source-readback.json').write_text(json.dumps(dict(result='ALL18_TERRAIN_SAVE_REOPEN_EXACT',source_sha256=sha(target),signatures=saved_signatures,all840_object_poses_exact=True),indent=2)+'\n')
    trees=[BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    plant_rows=json.loads((ROOT/'artifacts/islands/island_02/canopy-v021/manifest.json').read_text())['placements'];roots=[]
    for row in plant_rows:
        x,y,z=row['location_m'];hits=[]
        for tree in trees:
            hit,n,face,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
            if hit is not None:hits.append(hit.z)
        assert hits;roots.append(dict(id=row['id'],height_error_m=max(hits)-row['ground_z_m']))
    result=dict(result='LAGOON_WALL_SOURCE_SAVED_PENDING_VISUAL_REVIEW',source_sha256=sha(target),source=str(target),parent_sha256=q['source_sha256'],author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'authoring-config.json'),records=records,all_z_exact=True,all840_object_poses_exact=True,untouched_terrain_count=len(untouched),shared_controls=int(np.sum(count[count>1]-1)),maximum_shared_error_m=0,root_maximum_height_error_m=max(abs(r['height_error_m']) for r in roots),roots=roots,retained=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    assert sha(source)==q['source_sha256']
    return {k:v for k,v in result.items() if k!='roots'}
