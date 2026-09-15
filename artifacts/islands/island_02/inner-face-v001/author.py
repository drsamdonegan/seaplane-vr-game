"""Run through Blender MCP on the pinned complete c23 source."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,math,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/q['candidate']
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
    assert sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v032/author-qualified-source.py'));a=G['array']
    blur=runpy.run_path(str(ROOT/'artifacts/islands/island_02/lagoon-wall-v002/author.py'))['blur']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']];originals={};columns=[];bounds=[]
    zs=np.arange(0,q['z_max_m']+.01,q['z_sample_m'])
    for name in names:
        v=a(bpy.data.objects[name].data.vertices,'co',3,np.float32);originals[name]=v
        base=np.load(ROOT/'artifacts/islands/island_02/massing-v032'/(name+'.npz'));assert np.array_equal(v,base['blender_vertices_m'])
        grid=v[:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=2)
        u=(np.arctan2(xy[:,5,1],xy[:,5,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];bounds.extend([u[0],u[-1]])
        for j in range(145):
            z=grid[j,3:132,2];assert np.all(np.diff(z)>0)
            columns.append((round(float(u[j]),5),np.interp(zs,z,r[j,3:132]),float(z[-1])))
    unique={}
    for u,r,top in sorted(columns,key=lambda x:x[0]):
        if u in unique:assert np.max(abs(unique[u][0]-r))<.001
        else:unique[u]=(r,top)
    us=np.array(sorted(unique));old=np.array([unique[u][0] for u in us]);tops=np.array([unique[u][1] for u in us])
    filtered=blur(blur(old,q['smoothing_sigma_z_m']/q['z_sample_m'],1),q['smoothing_sigma_u_m']/np.median(np.diff(us)),0)
    np.savez_compressed(OUT/'wall-field.npz',u_m=us,z_m=zs,retained_radius_m=old,filtered_radius_m=filtered,top_m=tops)
    def sample(table,u,z):
        i=np.clip(np.searchsorted(us,u)-1,0,len(us)-2);s=np.clip((u-us[i])/(us[i+1]-us[i]),0,1)
        j=np.clip(np.floor(z/q['z_sample_m']).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/q['z_sample_m'],0,1)
        return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
    def relief(u,z):
        value=np.zeros_like(u);edges=[]
        for k,h in enumerate(q['bed_heights_m']):
            phase=k*2.39996323
            edges.append(h+q['bed_dip_m_per_m']*u+q['edge_warp_amplitude_m']*(np.sin(u/q['edge_warp_scales_m'][0]+phase)+.3*np.sin(u/q['edge_warp_scales_m'][1]+phase*1.7)))
        for k,amplitude in enumerate(q['bed_amplitudes_m']):
            t=(z-edges[k])/(edges[k+1]-edges[k]);gain=np.interp(u,q['lateral_knots_m'],np.roll(q['lateral_gains'],k*3))
            value+=((t>=0)&(t<1))*amplitude*gain*np.interp(t,q['bed_profile_fraction'],q['bed_profile_radius'])
        for k,(c,w,d,drift) in enumerate(zip(q['mass_centres_m'],q['mass_widths_m'],q['mass_projection_m'],q['mass_drift_m'])):
            centre=c+drift*(z-20)/25+.22*np.sin(z/8+k)
            value-=d*np.interp((u-centre)/w,q['mass_profile_fraction'],q['mass_profile_projection'])
        for k,(c,w,d) in enumerate(zip(q['fracture_centres_m'],q['fracture_widths_m'],q['fracture_depths_m'])):
            centre=c+.32*np.sin(z/5+k)+.018*(z-20)
            value+=d*np.maximum(0,1-abs(u-centre)/w)*(.7+.3*np.sin(z/7+k)**2)
        return value
    records=[]
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=originals[name];n=v.copy();f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=1);angle=np.arctan2(xy[:,1],xy[:,0]);u=(angle-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        a0,a1,a2,a3=q['angular_fade_degrees'];ang=np.degrees(angle);top=np.interp(u,us,tops)
        w=smooth(a0,a1,ang)*(1-smooth(a2,a3,ang))*smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))*(1-smooth(*q['shell_distance_fade_m'],abs(r-sample(old,u,z))))
        w*=smooth(0,q['joint_fade_m'],np.min(abs(u[:,None]-np.array(bounds)),axis=1))
        # Every sector boundary and closure stays bit exact; the existing join becomes a cleft.
        locked=np.zeros(len(v),bool);locked[:232]=True;locked[144*232:]=True;w[locked]=0
        delta=((1-q['old_relief_fraction'])*(sample(filtered,u,z)-r)+relief(u,z))*w
        assert np.max(abs(delta))<q['maximum_displacement_m']
        active=w>1e-9;n[active,:2]=((xy[active]*(1+delta[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]).astype(np.float32)
        changed=np.any(n!=v,axis=1);assert np.array_equal(n[:,2],v[:,2]) and not np.any(changed&(locked|(z<=q['lower_fade_m'][0])))
        roles=a(m.polygons,'material_index',1,np.int32);uv=a(m.uv_layers.active.data,'uv',2,np.float32);edges=a(m.edges,'vertices',2,np.int32);sharp=a(m.edges,'use_edge_sharp',1,np.bool_)
        m.vertices.foreach_set('co',n.ravel());m.update()
        new_sharp=sharp.copy();new_sharp[np.all(changed[edges],axis=1)]=False;m.edges.foreach_set('use_edge_sharp',new_sharp);m.update()
        bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        volume=bm.calc_volume(signed=True);min_area=min(p.calc_area() for p in bm.faces);bm.free();assert volume>0 and min_area>1e-10
        assert np.array_equal(f,a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)) and np.array_equal(roles,a(m.polygons,'material_index',1,np.int32)) and np.array_equal(uv,a(m.uv_layers.active.data,'uv',2,np.float32))
        submerged=np.any(v[f,2]<=0,axis=1);assert np.array_equal(n[f[submerged]],v[f[submerged]])
        np.savez_compressed(OUT/(name+'.npz'),blender_vertices_m=n,triangles=f,before_vertices=v,before_roles=roles,after_roles=roles)
        records.append(dict(name=name,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(n-v,axis=1).max()),closed_manifold=True,positive_volume_m3=volume,minimum_triangle_area_m2=min_area,all_z_exact=True,all_boundaries_and_closures_exact=True,all_submerged_triangles_exact=True,topology_uv_material_roles_exact=True,obsolete_sharp_edges_removed=int(np.count_nonzero(sharp!=new_sharp))))
    shared={};count=0
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        n=a(o.data.vertices,'co',3,np.float32);v=originals.get(o.name,n)
        for p1,p2 in zip(v,n):
            key=p1.tobytes()
            if key in shared:assert shared[key]==p2.tobytes();count+=1
            else:shared[key]=p2.tobytes()
    after=snapshot();assert all(before[n]==after[n] for n in before if n not in names)
    assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='INNER_FACE_SOURCE_SAVED_REOPENED_PENDING_VISUAL_REVIEW',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,shared_control_comparisons=count,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,source_reopened_exact=True,retained=False,author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'config.json'))
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
    return report
