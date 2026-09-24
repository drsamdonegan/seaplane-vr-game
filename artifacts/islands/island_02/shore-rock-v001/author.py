"""Through Blender MCP, extend a connected existing cliff face through the waterline."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/q['candidate']
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
    assert sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v031/author-qualified-source.py'));arr=G['array']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']]
    originals={};all_new={};records=[];grids=[]
    for name in names:
        m=bpy.data.objects[name].data;v=arr(m.vertices,'co',3,np.float32)
        original=np.load(ROOT/'artifacts/islands/island_02/massing-v031'/(name+'.npz'))
        assert np.array_equal(v,original['blender_vertices_m'])
        originals[name]=v;g=v[:33640].reshape(145,232,3);grids.append(g)
    grid=np.concatenate(grids);xy=grid[:,3,:2].astype(float)-q['centre_xy_blender_m']
    angles=np.degrees(np.arctan2(-xy[:,1],xy[:,0]));radius=np.linalg.norm(xy,axis=1)
    order=np.argsort(angles);angles=angles[order];radius=radius[order]
    unique=np.r_[True,np.diff(angles)>1e-8];angles=angles[unique];radius=radius[unique]
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=originals[name];n=v.copy();f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        xy=v[:,:2].astype(float)-q['centre_xy_blender_m'];a=np.degrees(np.arctan2(-xy[:,1],xy[:,0]));r=np.linalg.norm(xy,axis=1);z=v[:,2].astype(float)
        a0,a1,a2,a3=q['angular_fade_degrees'];w=smooth(a0,a1,a)*(1-smooth(a2,a3,a))
        foot=np.interp(a,angles,radius);w*=1-smooth(*q['inner_rock_radius_fade_m'],r-foot)
        foot_z=np.interp(a,q['foot_angle_knots_degrees'],q['foot_height_m'])
        low=q['lower_fade_height_m'];target_z=z.copy()
        for i in range(3):
            t=np.clip((z-low[i])/(low[i+1]-low[i]),0,1)
            lo=np.full(len(v),q['lower_target_height_m'][i]);hi=np.full(len(v),q['lower_target_height_m'][i+1]) if i<2 else foot_z
            selected=(z>=low[i])&(z<=low[i+1]);target_z[selected]=((1-t)*lo+t*hi)[selected]
        upper=(z>q['old_foot_height_m'])&(z<q['upper_unchanged_height_m'])
        target_z[upper]=z[upper]+(foot_z[upper]-q['old_foot_height_m'])*(1-smooth(q['old_foot_height_m'],q['upper_unchanged_height_m'],z[upper]))
        n[:,2]=(z+(target_z-z)*w).astype(np.float32);changed=np.any(n!=v,axis=1)
        assert np.array_equal(n[:,:2],v[:,:2]) and float(np.linalg.norm(n-v,axis=1).max())<q['maximum_displacement_m']
        protected=(z<=low[0])|(z>=q['upper_unchanged_height_m'])|(w==0)
        assert np.array_equal(n[protected],v[protected])
        assert np.all(np.diff(n[:33640].reshape(145,232,3)[:,:133,2],axis=1)>0)
        m.vertices.foreach_set('co',n.ravel());m.update()
        bm=bmesh.new();bm.from_mesh(m)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert bm.calc_volume(signed=True)>0 and min(p.calc_area() for p in bm.faces)>1e-10
        volume=bm.calc_volume(signed=True);bm.free()
        roles=arr(m.polygons,'material_index',1,np.int32);slots=[x.name for x in m.materials]
        # Source slot names are inspected before this operation and pinned in config.
        rock=slots.index(q['source_rock_material']);normals=arr(m.polygons,'normal',3,np.float32)
        bank=(v[f,2].min(1)>=.3499)&(v[f,2].max(1)<=2.4001)&(w[f].min(1)>.12)&(normals[:,2]>0)
        changed_roles=roles.copy();changed_roles[bank]=rock;m.polygons.foreach_set('material_index',changed_roles);m.update()
        assert np.array_equal(f,arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3))
        all_new[name]=n
        np.savez_compressed(OUT/(name+'.npz'),blender_vertices_m=n,triangles=f,before_vertices=v,before_roles=roles,after_roles=changed_roles)
        records.append(dict(name=name,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),maximum_displacement_m=float(abs(n[:,2]-v[:,2]).max()),bank_rock_faces=int(np.count_nonzero(changed_roles!=roles)),positive_volume_m3=volume,closed_manifold=True,triangle_connectivity_exact=True,xy_exact=True))
    # Includes shared original controls between changed and unchanged sectors.
    shared={};comparisons=0
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        new=arr(o.data.vertices,'co',3,np.float32);old=originals.get(o.name,new)
        for a,b in zip(old,new):
            key=a.tobytes()
            if key in shared:assert shared[key]==b.tobytes(),o.name;comparisons+=1
            else:shared[key]=b.tobytes()
    after=snapshot()
    assert all(before[n]==after[n] for n in before if n not in names)
    assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='CONNECTED_ROCK_WATERLINE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,shared_control_comparisons=comparisons,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,source_reopened_exact=True,retained=False,author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'config.json'))
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
    return report
