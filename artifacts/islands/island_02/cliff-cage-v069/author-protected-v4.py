"""Continuous radial volume translation to angular beds; no post-sculpt voxel rounding."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,time,os,hashlib,gc,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;O=H/'protected-v4'
def write(n,j):(O/n).write_text(json.dumps(j,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ramp(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def array(c,k,w,dtype):
    a=np.empty(len(c)*w,dtype);c.foreach_get(k,a);return a.reshape(-1,w) if w>1 else a
def sample(field,theta,z,heights):
    a=(theta%(2*np.pi))*len(field)/(2*np.pi);i=np.floor(a).astype(int)%len(field);u=a-np.floor(a)
    b=np.clip((z-heights[0])/(heights[1]-heights[0]),0,len(heights)-1);j=np.minimum(np.floor(b).astype(int),len(heights)-2);t=b-j
    return (1-u)*((1-t)*field[i,j]+t*field[i,j+1])+u*((1-t)*field[(i+1)%len(field),j]+t*field[(i+1)%len(field),j+1])
def hash2(a,b):return np.mod(np.sin(a*127.1+b*311.7+29.3)*43758.5453,1)
def run():
    q=json.loads((O/'config.json').read_text());source=H.parent/q['source']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['source_sha256']
    assert not (O/'candidate.npz').exists();start=time.monotonic();r=dict(pid=os.getpid(),source_saved=False,native_accepted=False,source_sha256=q['source_sha256'])
    def progress(stage,**kw):write('author-progress.json',dict(stage=stage,pid=os.getpid(),elapsed=time.monotonic()-start,**kw))
    try:
        obj=bpy.data.objects['SM_Island02_Continuous67'];mesh=obj.data;v=array(mesh.vertices,'co',3,np.float32);f=array(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
        r.update(input_vertices=len(v),input_triangles=len(f));progress('measure_saved67_inner_envelope')
        envelope=np.load(H/'source67-envelope.npz');heights=envelope['heights'];filled=envelope['filled'];raw=envelope['raw']
        base_path=H.with_name('cliff-cage-v064')/'radial-envelope.npz';base=dict(np.load(base_path));r['base_envelope_sha256']=sha(base_path)
        xy=v[:,:2].astype(float)*[1,-1]-q['center_native_m'];radius=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);z=v[:,2].astype(float)
        inner=sample(filled,theta,z,heights);base_r=sample(base['smoothed'],theta,z,base['heights']);s=theta*q['arc_radius_m']
        # Triangular interpolation makes continuous piecewise planar fields instead of
        # softened periodic pockets. Every field is deterministic and independently scaled.
        def planes(x,y,sx,sy,seed):
            xx=x/sx;yy=y/sy;i=np.floor(xx);j=np.floor(yy);u=xx-i;w=yy-j
            aa=hash2(i+seed,j);bb=hash2(i+1+seed,j);cc=hash2(i+seed,j+1);dd=hash2(i+1+seed,j+1)
            return np.where(u+w<=1,aa+(bb-aa)*u+(cc-aa)*w,dd+(cc-dd)*(1-u)+(bb-dd)*(1-w))*2-1
        zz=z+np.interp(s,q['bed_tilt_knots_arc_m'],q['bed_tilt_offsets_m'])+q['bed_warp_m']*planes(s,z,*q['bed_warp_scales_m'],41)
        beds=np.array(q['bed_heights_m']);k=np.clip(np.searchsorted(beds,zz,side='right')-1,0,len(beds)-2);thickness=beds[k+1]-beds[k];t=np.clip((zz-beds[k])/thickness,0,1)
        # Segment positions shift with each bed; fractures stop at bed boundaries.
        span=q['segment_span_m'];ss=s/span+hash2(k+61,8)*3;cell=np.floor(ss);u=ss-cell
        def boundary(bed):
            a=s/span+hash2(bed+29,3)*2;i=np.floor(a);h=a-i
            return .6*((1-h)*hash2(bed,i+51)+h*hash2(bed,i+52)-.5)
        boundary0=boundary(k);boundary1=boundary(k+1)
        shape=(1-u)*hash2(k+5,cell+11)+u*hash2(k+5,cell+12)
        # Sections of a bed pinch out. No single carved groove encircles the bowl.
        exposure=np.clip((shape-.27)/.38,0,1)
        project=q['segment_min_projection_m']+q['segment_max_projection_m']*exposure
        shoulder=np.minimum((q['shoulder_min_m']+(q['shoulder_max_m']-q['shoulder_min_m'])*((1-u)*hash2(k,cell)+u*hash2(k,cell+1)))/thickness,.35)
        # An asymmetric bed puts the main ledge on one side, with irregular face tilt.
        rise=np.clip(t/shoulder,0,1);fall=np.clip((1-t)/(shoulder*1.7),0,1)
        profile=boundary0*(1-t)+boundary1*t-project*np.minimum(rise,fall)
        profile+=q['macro_amplitude_m']*planes(s,z,*q['macro_scales_m'],13)
        profile+=q['medium_amplitude_m']*planes(s,z,*q['medium_scales_m'],97)
        profile+=q['chip_amplitude_m']*planes(s,z,*q['chip_scales_m'],173)
        distance=np.minimum(u,1-u)*span
        joint=np.clip(1-distance/q['fracture_width_m'],0,1)*q['fracture_depth_m']*np.minimum(1,4*t)*np.minimum(1,4*(1-t))
        target=base_r+profile+joint;translation=np.clip(target-inner,-q['maximum_radial_translation_m'],q['maximum_radial_translation_m'])
        arc=np.arctan2(np.sin(theta-np.pi/2),np.cos(theta-np.pi/2));lo,a,b,hi=q['height_limits_m']
        support=ramp((math.radians(q['support_halfwidth_degrees'])-abs(arc))/math.radians(q['support_edge_fade_degrees']))*ramp((z-lo)/(a-lo))*ramp((hi-z)/(hi-b))
        progress('protect_root_slices')
        # The guard depends on angle and height only, preserving monotonic radial mapping.
        ids=np.flatnonzero(support>0);g0,g1=q['root_guard_m'];guards=0
        for plant in bpy.data.objects:
            if not plant.name.startswith('Island02_Tree_'):continue
            px,py,pz=plant.location;py=-py-q['center_native_m'][1];pr=math.hypot(px,py);pa=math.atan2(py,px)
            if pr>float(sample(filled,np.array([pa]),np.array([pz]),heights)[0])+q['radial_fade_m'][1]+g1:continue
            near=ids[abs(z[ids]-pz)<g1];dz=z[near]-pz;da=(theta[near]-pa+np.pi)%(2*np.pi)-np.pi;dist=np.hypot(da*pr,dz)
            support[near]*=ramp((dist-g0)/(g1-g0));guards+=1
        a,b=q['radial_fade_m'];weight=support*ramp((inner+b-radius)/(b-a));delta=weight*translation
        new=v.copy();new[:,:2]=((xy*((radius+delta)/np.maximum(radius,1e-9))[:,None]+q['center_native_m'])*[1,-1]).astype(np.float32);new[weight==0]=v[weight==0]
        r.update(changed_vertices=int(np.any(new!=v,axis=1).sum()),maximum_translation_m=float(np.linalg.norm(new-v,axis=1).max()),root_slices_guarded=guards,z_exact=bool(np.array_equal(new[:,2],v[:,2])),analytic_radial_derivative_lower_bound=1-q['maximum_radial_translation_m']*1.5/(b-a))
        assert r['analytic_radial_derivative_lower_bound']>0
        progress('build_angular_mesh',changes=r)
        fresh=bpy.data.meshes.new('Protected69V4_PreReduction');fresh.vertices.add(len(new));fresh.vertices.foreach_set('co',new.ravel());fresh.loops.add(f.size);fresh.loops.foreach_set('vertex_index',f.ravel());fresh.polygons.add(len(f));fresh.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);fresh.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));fresh.update()
        for material in mesh.materials:fresh.materials.append(material)
        fresh.polygons.foreach_set('material_index',array(mesh.polygons,'material_index',1,np.int32));obj.data=fresh;bpy.data.meshes.remove(mesh)
        # Zero-weight exclusion regions retain original folded detail before reduction.
        frozen=np.zeros(len(new),bool)
        for region in q['reduction_exclusions_blender_m']:
            frozen|=np.linalg.norm(new-np.array(region['center'],np.float32),axis=1)<=region['radius']
        frozen_coordinates=new[frozen].copy();r['protected_reduction_vertices']=int(frozen.sum())
        np.savez_compressed(O/'pre-reduction.npz',vertices=new,triangles=f,material_indices=array(fresh.polygons,'material_index',1,np.int32),frozen_vertex_indices=np.flatnonzero(frozen))
        group=obj.vertex_groups.new(name='SafeReduction69V4');group.add(np.flatnonzero(~frozen).tolist(),1.0,'REPLACE')
        del frozen
        del v,f,new,raw,filled,xy,radius,theta,z,inner,base_r,s,zz,k,t,cell,u,profile,target,translation,support,weight,delta;gc.collect()
        progress('decimate_without_voxel_rounding')
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Broken ledge reduction','DECIMATE');mod.decimate_type='COLLAPSE';mod.ratio=q['decimate_ratio'];mod.use_collapse_triangulate=True;mod.vertex_group=group.name;mod.vertex_group_factor=q['decimate_vertex_group_factor'];bpy.ops.object.modifier_apply(modifier=mod.name)
        m=obj.data;assert np.all(array(m.polygons,'loop_total',1,np.int32)==3);verts=array(m.vertices,'co',3,np.float32);tri=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=array(m.polygons,'material_index',1,np.int32)
        # Verify protection on the installed Blender build, rather than assuming API semantics.
        def keys(values):return values.view(np.dtype((np.void,values.dtype.itemsize*3))).reshape(-1)
        retained=np.isin(keys(np.ascontiguousarray(frozen_coordinates)),keys(np.ascontiguousarray(verts)))
        r['protected_reduction_vertices_retained_exact']=int(retained.sum());assert retained.all()
        progress('assign_limited_smoothing',triangles=len(tri))
        # Existing prototype normals use a 14-degree clamp; this comparison uses the same
        # construction with an explicit 8-degree bound to retain angular plane changes.
        lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));code=Path(H.with_name('cliff-cage-v064')/'scan-beds-study.py').read_text();begin=code.index('def proto_normals');end=code.index('\ndef envelope',begin);fn=code[begin:end].replace('math.radians(14)',"math.radians(q['normal_clamp_degrees'])")
        space=dict(np=np,math=math,q=q,unit=lib['unit']);exec(fn,space);normals=space['proto_normals'](verts,tri)
        assert len(m.polygons)==len(tri)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.normals_split_custom_set(normals.reshape(-1,3));m.update()
        np.savez_compressed(O/'candidate.npz',vertices=verts,triangles=tri,material_indices=roles)
        r.update(result='PROTECTED69V4_REDUCED_VISUAL_PROTOTYPE',vertices=len(verts),triangles=len(tri),triangle_reduction=1-len(tri)/r['input_triangles'],geometry_qualified=False,uvs_present=len(m.uv_layers),elapsed=time.monotonic()-start)
        write('author-review.json',r)
    except Exception:r.update(result='PROTECTED69V4_AUTHOR_FAILED',error=traceback.format_exc());write('author-review.json',r);raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source67_restored_clean=True,elapsed=time.monotonic()-start);write('author-review.json',r)
    return r
