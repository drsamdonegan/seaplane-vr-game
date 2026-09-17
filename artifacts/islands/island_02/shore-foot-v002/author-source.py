"""Author a versioned underwater foot from inspected source70 through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,time,os,math,traceback
from mathutils.kdtree import KDTree
H=Path(__file__).parent;q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];T=H/q['source_name']
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty and sha(S)==q['parent_sha256'];assert not T.exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];readback=json.loads((S.parent/'source-readback.json').read_text());obj=bpy.data.objects[q['object']];m=obj.data
    assert json.loads(json.dumps(sig(obj)))==readback['terrain_signature'];assert snapshot(sig)==readback['plant_signatures'];assert len(bpy.data.objects)==823
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32);oldnorm=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);slots=[a.name for a in m.materials];start=time.monotonic();r=dict(pid=os.getpid(),source_saved=False,parent_sha256=q['parent_sha256'],native_accepted=False)
    try:
        original_faces=f.copy();original_uv=uv.copy();edge_vertices=arr(m.edges,'vertices',2,np.int32);sharp=arr(m.attributes['sharp_edge'].data,'value',1,bool).ravel();edge_vertices.sort(axis=1);sharp_keys=(edge_vertices[:,0].astype(np.int64)*len(v)+edge_vertices[:,1])[sharp]
        f,uv,topology=runpy.run_path(str(H/'band-topology.py'))['prepare'](m,v,f,roles,uv,[q['height_support_m'][0],q['height_support_m'][-1]]);write('applied-topology.json',topology);topology_changed=np.any(f!=original_faces,axis=1);assert np.array_equal(uv.reshape(-1,3,2)[~topology_changed],original_uv.reshape(-1,3,2)[~topology_changed]);assert np.all(roles[topology_changed]==0)
        p=v.astype(float)*[1,-1,1];z=p[:,2];xy=p[:,:2]-q['center_native_m'];rho=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,0],xy[:,1]);lo,full,fall,hi=q['height_support_m'];eligible=(z>lo)&(z<hi)
        nonrock=np.unique(f[roles!=0]);eligible[nonrock]=False;protected_faces=np.any(v[original_faces,2]>=q["preserve_surface_above_m"],axis=1);protected_vertices=np.unique(original_faces[protected_faces]);eligible[protected_vertices]=False
        boundary=np.intersect1d(np.unique(f[roles==0]),nonrock);tree=KDTree(len(boundary))
        for i,index in enumerate(boundary):tree.insert(v[index],i)
        tree.balance();indices=np.flatnonzero(eligible);distance=np.zeros(len(v))
        for i in indices:distance[i]=tree.find(v[i])[2]
        material_mask=smooth(*q['material_boundary_fade_m'],distance)
        protected_tree=KDTree(len(protected_vertices))
        for i,index in enumerate(protected_vertices):protected_tree.insert(v[index],i)
        protected_tree.balance();protected_distance=np.zeros(len(v))
        for i in indices:protected_distance[i]=protected_tree.find(v[i])[2]
        protection_mask=smooth(0,q['protected_boundary_fade_m'],protected_distance)
        height_mask=smooth(lo,full,z)*(1-smooth(fall,hi,z));taxi_mask=1-(1-smooth(*q['taxi_axis_protection_m'],np.abs(p[:,0])))*(1-smooth(*q['taxi_axis_end_fade_native_y_m'],p[:,1]))
        turn_delta=np.abs(p[:,:2]-q['turning_center_native_m']);turn_mask=smooth(*q['turning_square_guard_half_extent_m'],turn_delta.max(1))
        warp=q['bed_warp_m']*(.55*np.sin(theta*5+.8)+.3*np.sin(theta*11-1.4)+.15*np.sin(theta*19+.2));level=z+warp
        knots=np.array(q['profile_z_m']);values=np.array(q['profile_projection_m']);k=np.clip(np.searchsorted(knots,level,side='right')-1,0,len(knots)-2);profile=values[k]+(values[k+1]-values[k])*smooth(knots[k],knots[k+1],level)
        variation=.77+.16*np.sin(theta*7+1.1)+.07*np.sin(theta*17-.9);pockets=.13*np.sin(theta*23+z*1.1)*np.sin(theta*13-z*.7)
        displacement=(profile*variation+pockets)*height_mask*material_mask*taxi_mask*turn_mask*protection_mask;displacement[~eligible]=0;assert np.max(abs(displacement))<=q['maximum_projection_m']
        side=2*smooth(*q['inner_outer_transition_radius_m'],rho)-1;new=p.copy();new[:,:2]+=(xy/np.maximum(rho[:,None],1))*side[:,None]*displacement[:,None];new=(new*[1,-1,1]).astype(np.float32);new[~eligible]=v[~eligible];assert np.array_equal(new[:,2],v[:,2])
        moved=np.any(new!=v,axis=1);affected=moved[f].any(1)|topology_changed;assert np.any(moved) and not np.any(moved[nonrock]);assert not np.any(moved[z>=hi])
        # Keep every unchanged corner normal exact. Reorient affected corners only,
        # clamping their deviation from the new geometric face to the existing8deg cap.
        newnorm=oldnorm.copy();maximum_rotation=0.;min_area=float('inf');min_area_ratio=float('inf');maximum_projection=float(np.linalg.norm(new-v,axis=1).max());clamped=0
        for offset in range(0,len(f),160000):
            ids=np.arange(offset,min(offset+160000,len(f)));ids=ids[affected[ids]]
            if not len(ids):continue
            a=v[f[ids]].astype(float);b=new[f[ids]].astype(float);an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);aa=np.linalg.norm(an,axis=1);ba=np.linalg.norm(bn,axis=1);assert np.all(ba>1e-12) and np.isfinite(ba).all();gn=bn/ba[:,None];cos=np.clip((an/aa[:,None]*gn).sum(1),-1,1);rotation=np.degrees(np.arccos(cos));maximum_rotation=max(maximum_rotation,float(rotation.max()));min_area=min(min_area,float((ba*.5).min()));min_area_ratio=min(min_area_ratio,float((ba/aa).min()))
            assert (cos>0).all(),'Affected face inverted relative to its original orientation'
            n=oldnorm[ids].astype(float);n/=np.linalg.norm(n,axis=2)[:,:,None];dot=(n*gn[:,None]).sum(2);limit=math.radians(q['normal_clamp_degrees']);mask=dot<math.cos(limit);tangent=n-dot[:,:,None]*gn[:,None];length=np.linalg.norm(tangent,axis=2);tangent/=np.maximum(length[:,:,None],1e-15);bounded=gn[:,None]*math.cos(limit)+tangent*math.sin(limit);bounded=np.where((length<1e-10)[:,:,None],gn[:,None],bounded);n=np.where(mask[:,:,None],bounded,n);newnorm[ids]=n.astype(np.float32);clamped+=int(mask.sum())
        assert np.array_equal(new[protected_vertices],v[protected_vertices]) and np.array_equal(f[protected_faces],original_faces[protected_faces]) and np.array_equal(newnorm[protected_faces],oldnorm[protected_faces]) and np.array_equal(uv.reshape(-1,3,2)[protected_faces],original_uv.reshape(-1,3,2)[protected_faces]);r['all_faces_touching_top_minus1m_exact']=True
        write('author-progress.json',dict(stage='candidate_geometry_checked',moved_vertices=int(moved.sum()),affected_triangles=int(affected.sum()),max_projection_m=maximum_projection,max_face_rotation_deg=maximum_rotation,min_area_ratio=min_area_ratio,elapsed=time.monotonic()-start))
        # Rebuild the same-size mesh with the bounded new diagonals and their UVs.
        # Preserve sharp flags by endpoint identity on every retained original edge.
        old=m;m=bpy.data.meshes.new('SM_Island02_ShoreFoot02');m.vertices.add(len(new));m.vertices.foreach_set('co',new.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);m.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update(calc_edges=True)
        for material in old.materials:m.materials.append(material)
        m.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());newedges=arr(m.edges,'vertices',2,np.int32);newedges.sort(axis=1);keys=newedges[:,0].astype(np.int64)*len(v)+newedges[:,1];newsharp=np.isin(keys,sharp_keys);attribute=m.attributes.get('sharp_edge') or m.attributes.new('sharp_edge','BOOLEAN','EDGE');attribute.data.foreach_set('value',newsharp)
        m.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',newnorm.ravel());m.update();obj.data=m;bpy.data.meshes.remove(old);assert m.attributes['custom_normal'].data_type=='FLOAT_VECTOR'
        actual=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.max(abs(actual-newnorm))<1e-6
        expected=json.loads(json.dumps(sig(obj)));assert snapshot(sig)==readback['plant_signatures'];assert np.array_equal(arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f) and np.array_equal(arr(m.polygons,'material_index',1,np.int32),roles) and np.array_equal(arr(m.uv_layers.active.data,'uv',2,np.float32),uv)
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);obj=bpy.data.objects[q['object']];m=obj.data
        assert not bpy.data.is_dirty and json.loads(json.dumps(sig(obj)))==expected and snapshot(sig)==readback['plant_signatures'];assert np.array_equal(arr(m.vertices,'co',3,np.float32),new) and [a.name for a in m.materials]==slots
        np.savez_compressed(H/'candidate.npz',vertices=new,triangles=f,material_indices=roles,corner_uv=uv.reshape(-1,3,2),normals=newnorm,moved_vertices=moved,affected_faces=affected)
        write('source-readback.json',dict(terrain_signature=expected,plant_signatures=readback['plant_signatures']))
        r.update(result='SHORE_FOOT_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,candidate_sha256=sha(H/'candidate.npz'),vertices=len(v),triangles=len(f),moved_vertices=int(moved.sum()),affected_triangles=int(affected.sum()),retriangulated_faces=int(topology_changed.sum()),maximum_projection_m=maximum_projection,maximum_face_rotation_deg=maximum_rotation,minimum_affected_area_m2=min_area,minimum_affected_area_ratio=min_area_ratio,clamped_corner_normals=clamped,all822_plants_exact=True,all_elevations_exact=True,unchanged_band_exterior_topology_uv_exact=True,material_roles_exact=True,upper_cliffs_exact=True,beach_seabed_vertices_exact=True,scope='Revision2 protects every face touching the top metre; all its vertices/topology/UV/corner normals exact. One bounded underwater edge-rotation pass, no triangle increase. Versioned source candidate only. Actual clays/native art, affected geometry/contact and bathymetry checks remain; no final AAA acceptance.')
    except Exception:r.update(result='SHORE_FOOT_SOURCE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['parent_sha256'];r.update(parent70_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return {k:v for k,v in r.items() if k!='error'}
