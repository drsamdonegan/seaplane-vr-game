"""Continuous radial volume translation to angular beds; no post-sculpt voxel rounding."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,time,os,hashlib,gc,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def write(n,j):(H/n).write_text(json.dumps(j,indent=2)+'\n')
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
    q=json.loads((H/'config.json').read_text());source=H.parent/q['source']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['source_sha256']
    assert not (H/'candidate.npz').exists();start=time.monotonic();r=dict(pid=os.getpid(),source_saved=False,native_accepted=False,source_sha256=q['source_sha256'])
    def progress(stage,**kw):write('author-progress.json',dict(stage=stage,pid=os.getpid(),elapsed=time.monotonic()-start,**kw))
    try:
        obj=bpy.data.objects['SM_Island02_Continuous67'];mesh=obj.data;v=array(mesh.vertices,'co',3,np.float32);f=array(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
        r.update(input_vertices=len(v),input_triangles=len(f));progress('measure_saved67_inner_envelope')
        heights=np.arange(1,85.0001,q['envelope_height_step_m']);angles=np.arange(q['envelope_angles'])*2*np.pi/q['envelope_angles'];raw=np.full((len(angles),len(heights)),np.nan)
        tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
        for i,a in enumerate(angles):
            ray=Vector((math.cos(a),-math.sin(a),0))
            for j,z in enumerate(heights):
                p,n,index,dist=tree.ray_cast(Vector((0,-161.16,z)),ray,190)
                if p is not None and dist>8:raw[i,j]=dist
            if i%32==0:progress('measure_saved67_inner_envelope',angles_completed=i)
        del tree;gc.collect();filled=raw.copy()
        for i in range(len(angles)):
            good=np.isfinite(raw[i]);assert good.sum()>5;filled[i]=np.interp(heights,heights[good],raw[i,good])
        np.savez_compressed(H/'source67-envelope.npz',angles=angles,heights=heights,raw=raw,filled=filled)
        base_path=H.with_name('cliff-cage-v064')/'radial-envelope.npz';base=dict(np.load(base_path));r['base_envelope_sha256']=sha(base_path)
        xy=v[:,:2].astype(float)*[1,-1]-q['center_native_m'];radius=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);z=v[:,2].astype(float)
        inner=sample(filled,theta,z,heights);base_r=sample(base['smoothed'],theta,z,base['heights']);s=theta*q['arc_radius_m'];zz=z+np.interp(s,q['bed_tilt_knots_arc_m'],q['bed_tilt_offsets_m'])
        beds=np.array(q['bed_heights_m']);k=np.clip(np.searchsorted(beds,zz,side='right')-1,0,len(beds)-2);thickness=beds[k+1]-beds[k];t=np.clip((zz-beds[k])/thickness,0,1)
        knots=np.array(q['joint_knots_arc_m']);cell=np.clip(np.searchsorted(knots,s,side='right')-1,0,len(knots)-2);u=np.clip((s-knots[cell])/(knots[cell+1]-knots[cell]),0,1)
        offsets=np.array(q['bed_boundary_offsets_m']);boundary0=offsets[k]+.25*((1-u)*hash2(k,cell)+u*hash2(k,cell+1)-.5);boundary1=offsets[k+1]+.25*((1-u)*hash2(k+1,cell)+u*hash2(k+1,cell+1)-.5)
        low,high=q['bed_face_projection_m'];project=low+(high-low)*((1-u)*hash2(k+5,cell+11)+u*hash2(k+5,cell+12))
        face0=boundary0-project;face1=face0+.35*((1-u)*hash2(k+17,cell+7)+u*hash2(k+17,cell+8)-.5)
        shoulder=np.minimum(q['bed_joint_width_m']/thickness,.2);profile=np.where(t<shoulder,boundary0+(face0-boundary0)*t/shoulder,np.where(t>1-shoulder,face1+(boundary1-face1)*(t-(1-shoulder))/shoulder,face0+(face1-face0)*(t-shoulder)/(1-2*shoulder)))
        # Continuous triangular fractures have an independent metre width; not a tiled brick grid.
        left=s-knots[cell];right=knots[cell+1]-s;distance=np.minimum(left,right);boundary_id=cell+(right<left)
        joint=np.clip(1-distance/q['vertical_joint_width_m'],0,1)*q['vertical_joint_depth_m']*(.45+.55*((1-t)*hash2(k,boundary_id)+t*hash2(k+1,boundary_id)))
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
        fresh=bpy.data.meshes.new('Angular69_PreReduction');fresh.vertices.add(len(new));fresh.vertices.foreach_set('co',new.ravel());fresh.loops.add(f.size);fresh.loops.foreach_set('vertex_index',f.ravel());fresh.polygons.add(len(f));fresh.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);fresh.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));fresh.update()
        for material in mesh.materials:fresh.materials.append(material)
        fresh.polygons.foreach_set('material_index',array(mesh.polygons,'material_index',1,np.int32));obj.data=fresh;bpy.data.meshes.remove(mesh)
        del v,f,new,raw,filled,xy,radius,theta,z,inner,base_r,s,zz,k,t,cell,u,profile,target,translation,support,weight,delta;gc.collect()
        progress('decimate_without_voxel_rounding')
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Angular bed reduction','DECIMATE');mod.decimate_type='COLLAPSE';mod.ratio=q['decimate_ratio'];mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
        m=obj.data;assert np.all(array(m.polygons,'loop_total',1,np.int32)==3);verts=array(m.vertices,'co',3,np.float32);tri=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=array(m.polygons,'material_index',1,np.int32)
        progress('assign_limited_smoothing',triangles=len(tri))
        # Existing prototype normals use a 14-degree clamp; this comparison uses the same
        # construction with an explicit 8-degree bound to retain angular plane changes.
        lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));code=Path(H.with_name('cliff-cage-v064')/'scan-beds-study.py').read_text();begin=code.index('def proto_normals');end=code.index('\ndef envelope',begin);fn=code[begin:end].replace('math.radians(14)',"math.radians(q['normal_clamp_degrees'])")
        space=dict(np=np,math=math,q=q,unit=lib['unit']);exec(fn,space);normals=space['proto_normals'](verts,tri)
        assert len(m.polygons)==len(tri)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.normals_split_custom_set(normals.reshape(-1,3));m.update()
        np.savez_compressed(H/'candidate.npz',vertices=verts,triangles=tri,material_indices=roles)
        r.update(result='ANGULAR69_REDUCED_VISUAL_PROTOTYPE',vertices=len(verts),triangles=len(tri),triangle_reduction=1-len(tri)/r['input_triangles'],geometry_qualified=False,uvs_present=len(m.uv_layers),elapsed=time.monotonic()-start)
        write('author-review.json',r)
    except Exception:r.update(result='ANGULAR69_AUTHOR_FAILED',error=traceback.format_exc());write('author-review.json',r);raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source67_restored_clean=True,elapsed=time.monotonic()-start);write('author-review.json',r)
    return r
