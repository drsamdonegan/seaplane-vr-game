"""Temporary broad limestone studies through Blender MCP; saved63 is restored.

These are visual prototypes, not qualified geometry or native assets. A common polar
field crosses terrain sections; full contacts/intersections remain required later.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,os,time,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n')
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def readarray(c,key,width,dtype):
    a=np.empty(len(c)*width,dtype);c.foreach_get(key,a);return a.reshape(-1,width) if width>1 else a
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-30)
def proto_normals(v,f):
    p=v[f].astype(float);gn=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]));acc=np.zeros((len(v),3))
    for j in range(3):
        a=unit(p[:,(j+1)%3]-p[:,j]);b=unit(p[:,(j+2)%3]-p[:,j]);angle=np.arccos(np.clip((a*b).sum(1),-1,1));np.add.at(acc,f[:,j],gn*angle[:,None])
    target=unit(acc[f]);dot=np.clip((target*gn[:,None]).sum(2),-1,1);tangent=unit(target-dot[:,:,None]*gn[:,None]);angle=np.minimum(np.arccos(dot),math.radians(14))
    result=unit(np.cos(angle)[:,:,None]*gn[:,None]+np.sin(angle)[:,:,None]*tangent)
    return result.astype(np.float32)
def envelope():
    path=H/'radial-envelope.npz'
    if path.exists():return dict(np.load(path))
    deps=bpy.context.evaluated_depsgraph_get();trees=[BVHTree.FromObject(o,deps) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    angles=np.arange(128)*2*np.pi/128;heights=np.arange(1.,86.);raw=np.full((128,len(heights)),np.nan)
    for i,a in enumerate(angles):
        ray=Vector((math.cos(a),-math.sin(a),0))
        for j,z in enumerate(heights):
            found=[]
            for tree in trees:
                p,n,f,d=tree.ray_cast(Vector((0,-161.16,z)),ray,180)
                if p is not None and d>8:found.append(d)
            if found:raw[i,j]=min(found)
    filled=raw.copy()
    for i in range(len(angles)):
        valid=np.isfinite(raw[i]);assert valid.sum()>5
        filled[i]=np.interp(heights,heights[valid],raw[i,valid])
    smooth=filled.copy();weights=np.array([1,4,6,4,1])/16
    for _ in range(4):
        pad=np.pad(smooth,((0,0),(2,2)),mode='edge');smooth=sum(w*pad[:,k:k+len(heights)] for k,w in enumerate(weights))
    smooth=sum(w*np.roll(smooth,k-2,axis=0) for k,w in enumerate(weights))
    np.savez_compressed(path,angles=angles,heights=heights,raw=raw,smoothed=smooth)
    return dict(angles=angles,heights=heights,raw=raw,smoothed=smooth)
def sample(field,theta,z):
    a=(theta%(2*np.pi))/(2*np.pi)*128;i=np.floor(a).astype(int)%128;u=a-np.floor(a);b=np.clip(z-1,0,84);j=np.minimum(np.floor(b).astype(int),83);t=b-j
    return (1-u)*((1-t)*field[i,j]+t*field[i,j+1])+u*((1-t)*field[(i+1)%128,j]+t*field[(i+1)%128,j+1])
def deform(ref,env,variant,plants):
    xy=ref[:,:2].astype(float)*[1,-1]-[0,161.16];radius=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);z=ref[:,2].astype(float)
    base=sample(env['smoothed'],theta,z);original=sample(np.where(np.isfinite(env['raw']),env['raw'],env['smoothed']),theta,z)
    arc=np.arctan2(np.sin(theta-np.pi/2),np.cos(theta-np.pi/2));weight=ramp((math.radians(103)-abs(arc))/math.radians(18))*ramp((z-1.4)/3)*ramp((78-z)/8)
    weight*=ramp((original+11-radius)/7);weight[radius>original+11]=0
    # Keep the qualified lower04/05 patch, blending out over upper/sides.
    local=ramp((theta-math.radians(4))/math.radians(5))*ramp((math.radians(46)-theta)/math.radians(5))*ramp((20-z)/5)
    weight*=1-local
    active=np.flatnonzero(weight>0)
    if len(active):
        points=ref[active].astype(float);lo=points.min(0)-5.7;hi=points.max(0)+5.7
        for p in plants:
            p=np.asarray(p,dtype=float)
            if np.any(p<lo) or np.any(p>hi):continue
            distance=np.linalg.norm(points-p,axis=1);weight[active]*=ramp((distance-2.7)/3.0)
    if 'rock_scan' not in env:
        path=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/environment/limestone-material-source/cliff_side/cliff_side_disp_4k.exr')
        provenance=json.loads((path.parent/'displacement-provenance.json').read_text());assert sha(path)==provenance['sha256']
        image=bpy.data.images.load(str(path),check_existing=False);image.colorspace_settings.name='Non-Color';pixels=np.empty(len(image.pixels),np.float32);image.pixels.foreach_get(pixels)
        raw=pixels.reshape(image.size[1],image.size[0],4)[:,:,0].astype(float);del pixels
        fy=np.fft.fftfreq(raw.shape[0])[:,None];fx=np.fft.rfftfreq(raw.shape[1])[None,:]
        filtered=np.fft.irfft2(np.fft.rfft2(raw)*np.exp(-2*np.pi**2*((fx*(.10/21*raw.shape[1]))**2+(fy*(.10/13*raw.shape[0]))**2)),s=raw.shape)
        env['rock_scan']=filtered;env['rock_center']=float(np.median(filtered));write('scan-provenance.json',dict(original=provenance,filter_m=.10,primary_period_m=[21,13],secondary_period_m=[33.7,19.3],role='Existing CC0 displacement asset used as geometry; not a reference-image texture.'))
    field=env['rock_scan'];s=theta*66
    sy=s+.75*np.sin(z*.21)+.35*np.sin(s*.055+z*.12)
    sz=z+.5*np.sin(s*.11)+.22*np.sin(s*.29)
    def rock_sample(u,v):
        px=(u%1)*field.shape[1];py=(v%1)*field.shape[0];ix=np.floor(px).astype(int);iy=np.floor(py).astype(int);a=px-ix;b=py-iy
        return (1-a)*(1-b)*field[iy,ix]+a*(1-b)*field[iy,(ix+1)%field.shape[1]]+(1-a)*b*field[(iy+1)%field.shape[0],ix]+a*b*field[(iy+1)%field.shape[0],(ix+1)%field.shape[1]]
    first=rock_sample(sy/21,sz/13);second=rock_sample((sy+7.1)/33.7,(sz+4.3)/19.3)
    blend=.22+.12*np.sin(s*.038+z*.067)
    relief=-4.1*((1-blend)*first+blend*second-env['rock_center'])
    knots=np.array([-40,-26,-13,0,8,19,33,45,62,78,90,109,126,137,155,174,192,210,229,250])
    plane=np.interp(s+.6*np.sin(z*.25),knots,[0,.3,-.5,.2,-.6,.4,-.9,.1,.6,-.3,.5,-.8,.25,-.1,.7,-.4,.3,-.2,.1,0])
    target=base+relief+plane
    change=2.0*np.tanh(.68*(target-radius)/2.0)
    newr=radius+weight*change
    v=ref.copy();v[:,:2]=((xy*(newr/np.maximum(radius,1e-9))[:,None]+[0,161.16])*[1,-1]).astype(np.float32)
    v[weight==0]=ref[weight==0];return v,weight
def run(variant):
    assert variant=='scan-beds'
    q=json.loads((H/'config.json').read_text());assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256']
    assert not (H/(variant+'-review.json')).exists();started=time.monotonic()
    result=dict(result='WHOLE_WALL64_PREVIEW_RUNNING',pid=os.getpid(),variant=variant,source_sha256=q['source_sha256'],author_sha256=sha(Path(__file__)),records=[],images=[],source_saved=False,native_accepted=False,geometry_qualified=False)
    try:
        env=envelope();plants=[list(o.location) for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]
        for o in list(bpy.data.objects):
            if not o.name.startswith('SM_Island02_Sector_'):continue
            mesh=o.data;ref=readarray(mesh.vertices,'co',3,np.float32);f=readarray(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
            v,weight=(ref.copy(),np.zeros(len(ref))) if variant=='baseline63' else deform(ref,env,variant,plants)
            used=np.unique(f);unused=np.ones(len(ref),bool);unused[used]=False;v[unused]=ref[unused]
            changed=np.any(v!=ref,axis=1);p=v[f].astype(float);area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
            assert np.isfinite(v).all() and area.min()>0
            if variant!='baseline63' and changed.any():
                np.savez_compressed(H/(variant+'-'+o.name+'.npz'),vertices=v,reference_vertices=ref,triangles=f,weight=weight)
            mesh.vertices.foreach_set('co',v.ravel());mesh.update()
            normals=proto_normals(v,f);attr=mesh.attributes.get('custom_normal') or mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',normals.ravel());mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.update()
            result['records'].append(dict(name=o.name,changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(v-ref,axis=1).max()),triangles=len(f),minimum_area_m2=float(area.min())))
            write(variant+'-progress.json',dict(stage='geometry',records=result['records'],elapsed=time.monotonic()-started))
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('WholeWallStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('WholeWallStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('WholeWallStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('WholeWallStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=24;data.clip_end=3000
        for label,pos,aim in [('context',(0,-160,9),(49,-194,19)),('wide',(0,-113,3.2),(0,-232,27)),('right',(28,-195,12),(46,-211,21))]:
            target=H/(variant+'-'+label+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);result['images'].append(dict(path=str(target),sha256=sha(target)));write(variant+'-progress.json',dict(stage='render',images=result['images'],elapsed=time.monotonic()-started))
        result['result']='WHOLE_WALL64_VISUAL_PROTOTYPE_ONLY';result['prototype_normals']='Same angle-weighted vertex average clamped14degrees per corner for baseline and variants; no final normal-fan/native proof.'
    except Exception:result['result']='WHOLE_WALL64_PREVIEW_ERROR';result['error']=traceback.format_exc();raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256'];result['source63_restored_clean']=True;result['elapsed']=time.monotonic()-started;write(variant+'-review.json',result)
    return result
