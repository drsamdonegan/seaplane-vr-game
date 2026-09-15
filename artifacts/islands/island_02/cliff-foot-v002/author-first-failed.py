"""Blender MCP: replace a bounded basal collar with a tessellated fractured rock foot."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/'DriftwoodCove_CliffFoot.blend'
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and sha(parent)==q['parent_sha256'] and not target.exists()
    A=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))['signature']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=A(o)
            result[o.name]=dict(cache[key],matrix=[list(row) for row in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    o=bpy.data.objects[q['mesh']];old=o.data.copy();v0=np.array([tuple(v.co) for v in o.data.vertices],np.float32)
    assert np.array_equal(v0,np.load(OUT/'inspected-mesh.npz')['vertices'])
    G=runpy.run_path(str(OUT/'topology.py'));scope=G['modify'].__globals__;smooth=G['smooth'];proof={}
    def guides(v):
        grid=v[:33640].reshape(145,232,3).astype(float)
        theta=np.unwrap(np.arctan2(-grid[:,3,1]-161.16,grid[:,3,0]));angles=np.arctan2(-v[:,1]-161.16,v[:,0]);angles+=2*np.pi*np.round((np.mean(theta)-angles)/(2*np.pi))
        c=np.interp(angles,theta,np.arange(145));ci=np.clip(np.floor(c).astype(int),0,143);t=c-ci
        heights=(1-t[:,None])*grid[ci,2:41,2]+t[:,None]*grid[ci+1,2:41,2]
        radii=np.linalg.norm(grid[:,:,:2]-q['centre_xy_blender_m'],axis=2)
        rg=(1-t[:,None])*radii[ci,2:41]+t[:,None]*radii[ci+1,2:41];r=np.full(len(v),-1.);actual=np.linalg.norm(v[:,:2]-q['centre_xy_blender_m'],axis=1)
        for row in range(2,40):
            lo=heights[:,row-2];hi=heights[:,row-1];s=np.clip((v[:,2]-lo)/(hi-lo),0,1)
            inside=(v[:,2]>=lo-1e-6)&(v[:,2]<=hi+1e-6)&(abs(actual-((1-s)*rg[:,row-2]+s*rg[:,row-1]))<3)
            r[inside]=row+s[inside]
        c[:33640]=np.repeat(np.arange(145),232);r[:33640]=np.tile(np.arange(232),145)
        return c,r
    def noise(u,z,scale):
        x=u/scale;y=z/scale;ix=np.floor(x);iy=np.floor(y);s=x-ix;t=y-iy;a,b,k=q['noise_seed_coefficients']
        def value(dx,dy):
            raw=np.sin((ix+dx)*a+(iy+dy)*b)*k;return (raw-np.floor(raw))*2-1
        lo=value(0,0);right=value(1,0);top=value(0,1);hi=value(1,1)
        return np.where(s+t<=1,lo+(right-lo)*s+(top-lo)*t,hi+(top-hi)*(1-s)+(right-hi)*(1-t))
    def weather(u,z):
        value=np.zeros_like(u);edges=[h+np.interp(u,q['arc_knots_m'],warp) for h,warp in zip(q['bed_heights_m'],q['bed_warp_m'])]
        for i,amount in enumerate(q['bed_projection_m']):
            t=(z-edges[i])/(edges[i+1]-edges[i]);inside=(t>=0)&(t<1)
            value-=inside*amount*np.interp(t,q['bed_profile_t'],q['bed_profile'])
        for f in q['fractures']:
            t=np.clip((z-f['z'][0])/(f['z'][1]-f['z'][0]),0,1);centre=f['u']+f['drift']*(t-.5)
            value+=f['depth']*np.maximum(0,1-abs(u-centre)/f['width'])*np.sin(np.pi*t)
        for scale,amp in zip(q['noise_scales_m'],q['noise_amplitudes_m']):value+=amp*noise(u,z,scale)
        return value
    def form(coords,c,r,grid,sample):
        xy=coords[:,:2]-q['centre_xy_blender_m'];radius=np.linalg.norm(xy,axis=1);angle=np.arctan2(-xy[:,1],xy[:,0])-np.pi/2;u=np.arctan2(np.sin(angle),np.cos(angle))*85;z=coords[:,2]
        ci=np.clip(np.floor(c).astype(int),0,143);t=c-ci;foot_xy=(1-t[:,None])*grid[ci,3,:2]+t[:,None]*grid[ci+1,3,:2];foot=np.linalg.norm(foot_xy-q['centre_xy_blender_m'],axis=1)
        projection=np.interp(u,q['arc_knots_m'],q['foot_projection_m']);foot_z=np.interp(u,q['arc_knots_m'],q['foot_z_m'])
        across=np.clip((z-q['shore_z_m'])/(q['old_foot_z_m']-q['shore_z_m']),0,1)
        dr_foot=-projection+weather(u,np.full(len(u),q['old_foot_z_m']))
        target=foot-projection*np.interp(z,q['wedge_z_m'],q['wedge_fraction'])+weather(u,z)
        dr=np.where(r>=3,target-radius,dr_foot*across);fade=1-smooth(*q['upper_fade_m'],z)
        result=np.zeros_like(coords);result[:,:2]=xy/np.maximum(radius[:,None],1e-8)*(dr*fade)[:,None]
        result[:,2]=(foot_z-q['old_foot_z_m'])*across*fade
        proof.update(c=c.copy(),r=r.copy(),before=coords.copy())
        return result
    scope['guides']=guides;scope['shoulder_adjustment']=form
    record=G['modify'](o.data,q['subdivision_cuts']);assert record['closed'] and record['normals_pass'],record
    v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in o.data.polygons],np.int32)
    delta=np.linalg.norm(v[:len(v0)]-v0,axis=1);assert delta.max()<q['maximum_displacement_m']
    protected=(v0[:,2]<=q['shore_z_m'])|(v0[:,2]>=q['upper_fade_m'][1])|(v0[:,0]>=-5)
    assert np.array_equal(v[:len(v0)][protected],v0[protected])
    after=snapshot();assert all(after[n]==item for n,item in before.items() if n!=q['mesh'])
    assert all(after[n]['matrix']==item['matrix'] for n,item in before.items())
    np.savez_compressed(OUT/'geometry.npz',before_vertices=v0,after_vertices=v,after_triangles=f,parameter_columns=proof['c'],parameter_rows=proof['r'])
    bpy.data.meshes.remove(old)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='LOCAL_FRACTURED_FOOT_SAVED_REOPENED',source_sha256=sha(target),parent_sha256=q['parent_sha256'],changed_mesh=q['mesh'],records=[record],objects=840,unchanged_objects=839,all840_poses_exact=True,added_vertices=len(v)-len(v0),maximum_original_vertex_displacement_m=float(delta.max()),protected_low_high_vertices_exact=True,config_sha256=sha(OUT/'config.json'),author_sha256=sha(Path(__file__)),retained=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(dict(source_sha256=sha(target),signatures=after),indent=2)+'\n')
    return report
