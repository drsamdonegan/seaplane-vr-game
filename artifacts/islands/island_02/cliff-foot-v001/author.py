"""Blender MCP: weather the lower cliff outline without altering shoreline or plants."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, runpy
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game'); OUT=Path(__file__).parent

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/'DriftwoodCove_CliffFoot.blend'
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
    assert sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']]
    old={o.name:np.array([tuple(v.co) for v in o.data.vertices],np.float32) for o in bpy.data.objects if o.name.startswith('SM_Island02_')}
    def chart(v):
        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];theta=np.arctan2(xy[:,1],xy[:,0])-np.pi/2
        return xy,np.linalg.norm(xy,axis=1),np.arctan2(np.sin(theta),np.cos(theta))*q['chart_radius_m']
    columns={}
    for name in names:
        v=old[name];canonical=np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(name+'.npz'))['blender_vertices_m']
        assert np.array_equal(v,canonical)
        _,r,u=chart(v);r=r[:33640].reshape(145,232);u=u[:33640].reshape(145,232)
        for i in range(145):
            key=round(float(u[i,3]),5);value=np.array([r[i,2],r[i,3]])
            if key in columns:assert np.max(abs(columns[key]-value))<1e-6
            else:columns[key]=value
    us=np.array(sorted(columns));profile=np.array([columns[u] for u in us])
    new={name:v.copy() for name,v in old.items()};records=[]
    for name in names:
        v=old[name];xy,r,u=chart(v);z=v[:,2].astype(float)
        shore=np.interp(u,us,profile[:,0]);foot=np.interp(u,us,profile[:,1])
        lateral=1-smooth(q['lateral_full_arc_m'],q['lateral_end_arc_m'],abs(u))
        jetty=smooth(q['protected_jetty_half_arc_m'],q['protected_jetty_fade_arc_m'],abs(u))
        outer=1-smooth(*q['outer_fade_m'],r-foot);weight=lateral*jetty*outer
        toe=np.interp(u,q['arc_knots_m'],q['toe_radius_change_m'])
        toe=np.maximum(toe,-q['maximum_beach_occupancy_fraction']*(foot-shore))
        dr=toe*np.interp(z,q['toe_height_profile_m'],q['toe_profile'])*weight
        height=np.maximum(np.interp(u,q['arc_knots_m'],q['foot_height_change_m']),q['minimum_foot_z_m']-q['old_foot_z_m'])
        dz=height*np.clip((z-q['shore_z_m'])/(q['old_foot_z_m']-q['shore_z_m']),0,1)*(1-smooth(q['height_fade_start_m'],q['height_fade_end_m'],z))*weight
        active=(z>q['shore_z_m'])&(z<q['height_fade_end_m'])&(weight>0)
        new[name][active,:2]=((xy[active]*(1+dr[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]).astype(np.float32)
        new[name][active,2]=(z[active]+dz[active]).astype(np.float32)
    # A nonlinear field must follow the same polyline at each coarse/dense boundary.
    seam_records=[]
    for sector,col,neighbour,other_col in ((6,0,5,144),(9,144,10,0)):
        name=f'SM_Island02_Sector_{sector:02d}';other=f'SM_Island02_Sector_{neighbour:02d}'
        v=old[name];ids=np.arange(col*232+2,col*232+133);other_ids=np.arange(other_col*232+2,other_col*232+133)
        assert np.array_equal(v[ids],old[other][other_ids])
        guides=new[other][other_ids];old_guides=v[ids];assert np.all(np.diff(old_guides[:,2])>0)
        _,r,u=chart(v);_,rg,_=chart(old_guides)
        mask=(np.arange(len(v))>=33640)&(abs(u-u[ids[0]])<1e-4)&(v[:,2]>q['shore_z_m'])&(v[:,2]<q['height_fade_end_m'])&(abs(r-np.interp(v[:,2],old_guides[:,2],rg))<1)
        prior=new[name][mask].copy()
        for axis in range(3):new[name][mask,axis]=np.interp(v[mask,2],old_guides[:,2],guides[:,axis]).astype(np.float32)
        seam_records.append(dict(name=name,column=col,samples=int(mask.sum()),maximum_correction_m=float(np.linalg.norm(new[name][mask]-prior,axis=1).max(initial=0))))
    for name in names:
        v=old[name];n=new[name];_,r,u=chart(v);changed=np.any(v!=n,axis=1)
        protected=(v[:,2]<=q['shore_z_m'])|(v[:,2]>=q['height_fade_end_m'])|(abs(u)<=q['protected_jetty_half_arc_m'])
        assert np.array_equal(v[protected],n[protected])
        assert np.all(np.diff(n[:33640].reshape(145,232,3)[:,2:133,2],axis=1)>0)
        closure=runpy.run_path(str(OUT/'rebuild-caps.py'))['rebuild'](bpy.data.objects[name],v,n,q['centre_xy_m'])
        records.append(dict(name=name,changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(n-v,axis=1).max()),foot_height_range_m=[float(n[:33640].reshape(145,232,3)[:,3,2].min()),float(n[:33640].reshape(145,232,3)[:,3,2].max())],protected_vertices_exact=True,**closure))
    unique={};shared=0
    for name,v in old.items():
        for a,b in zip(v,new[name]):
            key=a.tobytes()
            if key in unique:assert unique[key]==b.tobytes(),name;shared+=1
            unique[key]=b.tobytes()
    after=snapshot()
    assert all(after[name]==value for name,value in before.items() if name not in names)
    assert all(after[name]['matrix']==value['matrix'] for name,value in before.items())
    np.savez_compressed(OUT/'geometry.npz',**{name+'_before':old[name] for name in names},**{name+'_after':new[name] for name in names})
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='CLIFF_FOOT_SOURCE_SAVED_REOPENED',source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,seam_repairs=seam_records,unchanged_objects=830,all840_poses_exact=True,shared_comparisons=shared,all_underwater_and_high_vertices_exact=True,author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'config.json'),retained=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'source-readback.json').write_text(json.dumps(dict(source_sha256=sha(target),signatures=after),indent=2)+'\n')
    return report
