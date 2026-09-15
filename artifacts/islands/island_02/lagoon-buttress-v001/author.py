"""Run through Blender MCP on the pinned complete c24 source."""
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
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v033/author-qualified-source.py'));a=G['array']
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
        base=np.load(ROOT/'artifacts/islands/island_02/massing-v033'/(name+'.npz'));assert np.array_equal(v,base['blender_vertices_m'])
        grid=v[:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=2)
        angles=np.arctan2(xy[:,5,1],xy[:,5,0]);angles=np.where(angles<math.radians(q['chart_angle_deg']-1),angles+2*math.pi,angles);u=(angles-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];bounds.extend([u[0],u[-1]])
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
    relief,cells=runpy.run_path(str(OUT/'composition-field.py'))['make'](q)
    (OUT/'composition-layout.json').write_text(json.dumps(cells,indent=2)+'\n')
    rebuild=runpy.run_path(str(OUT/'rebuild-caps.py'))['rebuild']
    records=[];pending={}
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=originals[name];n=v.copy();f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];r=np.linalg.norm(xy,axis=1);angle=np.arctan2(xy[:,1],xy[:,0]);angle=np.where(angle<math.radians(q['chart_angle_deg']-1),angle+2*math.pi,angle);u=(angle-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];z=v[:,2].astype(float)
        a0,a1,a2,a3=q['angular_fade_degrees'];ang=np.degrees(angle);top=np.interp(u,us,tops)
        w=smooth(a0,a1,ang)*(1-smooth(a2,a3,ang))*smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))*(1-smooth(*q['shell_distance_fade_m'],abs(r-sample(old,u,z))))
        for root in q['protected_roots']:
            point=np.array(root['location_m'])*[1,-1,1]
            distance=np.linalg.norm((v.astype(float)-point)*[1,1,root['vertical_scale']],axis=1)
            w*=smooth(root['core_radius_m'],root['outer_radius_m'],distance)
        locked=np.zeros(len(v),bool)
        if name.endswith('_02'):locked[:232]=True
        if name.endswith('_13'):locked[144*232:145*232]=True
        w[locked]=0
        delta=((1-q['old_relief_fraction'])*(sample(filtered,u,z)-r)+relief(u,z))*w
        assert np.max(abs(delta))<q['maximum_displacement_m']
        active=w>1e-9;n[active,:2]=((xy[active]*(1+delta[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]).astype(np.float32)
        pending[name]=n
    # Match refined closure vertices to the original piecewise-linear coarse edge.
    alignments=[]
    for name in names:
        v=originals[name];n=pending[name]
        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];theta=np.arctan2(xy[:,1],xy[:,0])
        for col in (0,144):
            if (name,col) not in [('SM_Island02_Sector_06',0),('SM_Island02_Sector_09',144)]:continue
            at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6
            coarse=np.arange(col*232,(col+1)*232);coarse=coarse[3:132]
            extra=np.flatnonzero(at & (np.arange(len(v))>=33640) & (v[:,2]>v[coarse[0],2]) & (v[:,2]<v[coarse[-1],2]))
            for index in extra:
                j=int(np.clip(np.searchsorted(v[coarse,2],v[index,2])-1,0,len(coarse)-2));a0,b0=coarse[j:j+2]
                t=float((v[index,2]-v[a0,2])/(v[b0,2]-v[a0,2]));expected=v[a0]*(1-t)+v[b0]*t
                assert np.linalg.norm(expected-v[index])<.001,(name,int(index),'Boundary refinement must lie on coarse edge')
                if v[index,2]>q['lower_fade_m'][0]:
                    shift=(n[a0,:2].astype(float)-v[a0,:2])*(1-t)+(n[b0,:2].astype(float)-v[b0,:2])*t
                    n[index,:2]=(v[index,:2].astype(float)+shift).astype(np.float32)
            alignments.append(dict(name=name,column=col,refined_vertices_aligned=len(extra)))
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=originals[name];n=pending[name];z=v[:,2];locked=np.zeros(len(v),bool)
        if name.endswith('_02'):locked[:232]=True
        if name.endswith('_13'):locked[144*232:145*232]=True
        f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        changed=np.any(n!=v,axis=1);assert np.array_equal(n[:,2],v[:,2]) and not np.any(changed&(locked|(z<=q['lower_fade_m'][0])))
        roles=a(m.polygons,'material_index',1,np.int32);uv=a(m.uv_layers.active.data,'uv',2,np.float32);edges=a(m.edges,'vertices',2,np.int32);sharp=a(m.edges,'use_edge_sharp',1,np.bool_)
        closure,capmask=rebuild(o,v,n,q['centre_xy_m'],q['new_fracture_sharp_angle_deg']);m=o.data
        actual_f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        assert np.array_equal(roles,a(m.polygons,'material_index',1,np.int32))
        submerged=np.any(v[f,2]<=0,axis=1)&~capmask;assert np.array_equal(n[f[submerged]],v[f[submerged]])
        assert np.array_equal(actual_f[submerged],f[submerged])
        np.savez_compressed(OUT/(name+'.npz'),blender_vertices_m=n,triangles=actual_f,before_vertices=v,before_triangles=f,before_roles=roles,after_roles=roles,changed_cap_mask=capmask)
        records.append(dict(name=name,vertices=len(v),triangles=len(actual_f),changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(n-v,axis=1).max()),all_z_exact=True,outer_study_boundaries_exact=True,submerged_exterior_positions_topology_exact=True,**closure))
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
    report=dict(result='LAGOON_BUTTRESS_SOURCE_SAVED_REOPENED_PENDING_VISUAL_REVIEW',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,shared_control_comparisons=count,boundary_refinement_alignment=alignments,unchanged_objects=840-len(names),all822_plants_exact=True,all840_poses_exact=True,source_reopened_exact=True,retained=False,author_sha256=sha(Path(__file__)),field_sha256=sha(OUT/'composition-field.py'),closure_sha256=sha(OUT/'rebuild-caps.py'),config_sha256=sha(OUT/'config.json'))
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
    return report
