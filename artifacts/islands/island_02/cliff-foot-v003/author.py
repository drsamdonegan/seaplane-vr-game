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
    field_path=ROOT/q['scan']['field'];assert sha(field_path)==q['scan']['sha256']
    scan=np.load(field_path);xs=scan['x_m'];zs=scan['z_m'];depth=scan['front_y_m'];assert scan['measured'].all()
    pad=np.pad(depth,((len(zs),len(zs)),(len(xs)//2,len(xs)//2)),mode='reflect')
    fx=np.fft.rfftfreq(pad.shape[1])[None,:];fy=np.fft.fftfreq(pad.shape[0])[:,None]
    kernel=np.exp(-2*np.pi**2*((fx*q['scan']['smooth_x_m']/(xs[1]-xs[0]))**2+(fy*q['scan']['smooth_z_m']/(zs[1]-zs[0]))**2))
    filtered=np.fft.irfft2(np.fft.rfft2(pad)*kernel,s=pad.shape)[len(zs):-len(zs),len(xs)//2:-len(xs)//2]
    relief=filtered-depth
    np.savez_compressed(OUT/'measured-field.npz',x_m=xs,z_m=zs,front_y_m=depth,relief_m=relief)
    def weather(u,z):
        x=np.clip(q['scan']['scan_x_start_m']+u-q['scan']['island_u_origin_m'],xs[0],xs[-1])
        y=np.clip(z+q['scan']['scan_z_offset_m'],zs[0],zs[-1])
        ix=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2);iy=np.clip(np.searchsorted(zs,y)-1,0,len(zs)-2)
        s=(x-xs[ix])/(xs[ix+1]-xs[ix]);t=(y-zs[iy])/(zs[iy+1]-zs[iy])
        value=(1-s)*((1-t)*relief[iy,ix]+t*relief[iy+1,ix])+s*((1-t)*relief[iy,ix+1]+t*relief[iy+1,ix+1])
        return -q['scan']['relief_gain']*value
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
