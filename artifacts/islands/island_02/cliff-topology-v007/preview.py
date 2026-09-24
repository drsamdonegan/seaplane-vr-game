"""Actual matched source clays; provisional geometry is never saved to the parent."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,math,hashlib,traceback
from mathutils import Vector
H=Path(__file__).parent

def build(q):
    d=np.load(H/'candidate.npz');v=d['vertices'];f=d['triangles'];affected=d['affected_faces'];m=bpy.data.objects[q['object']].data
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];nn=d['normals'].copy()
    old=m;m=bpy.data.meshes.new('SM_Island02_CliffTopology07');m.vertices.add(len(v));m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);m.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));m.polygons.foreach_set('material_index',d['material_indices']);m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.uv_layers.new(name='UVMap').data.foreach_set('uv',d['corner_uv'].ravel());m.attributes.new('custom_normal','FLOAT_VECTOR','CORNER')
    for mat in old.materials:m.materials.append(mat)
    bpy.data.objects[q['object']].data=m;bpy.data.meshes.remove(old)
    accum=np.zeros((len(v),3))
    for off in range(0,len(f),160000):
        ids=f[off:off+160000];t=v[ids].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-15)
        for k in range(3):
            a=t[:,(k+1)%3]-t[:,k];b=t[:,(k+2)%3]-t[:,k];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),(a*b).sum(1));np.add.at(accum,ids[:,k],n*angle[:,None])
    accum/=np.maximum(np.linalg.norm(accum,axis=1)[:,None],1e-15)
    ix=f[affected];t=v[ix].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];cn=accum[ix];dot=(cn*n[:,None]).sum(2);tan=cn-dot[:,:,None]*n[:,None];length=np.linalg.norm(tan,axis=2);rad=np.radians(q['normal_clamp_degrees']);limited=n[:,None]*np.cos(rad)+tan/np.maximum(length[:,:,None],1e-15)*np.sin(rad);limited=np.where((length<1e-10)[:,:,None],n[:,None],limited);nn[affected]=np.where((dot<np.cos(rad))[:,:,None],limited,cn)
    m.vertices.foreach_set('co',v.ravel());m.attributes['custom_normal'].data.foreach_set('vector',nn.ravel());m.update()
    return nn

def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'preview-review.json').exists()
    result=dict(images=[],source_saved=False,native_accepted=False);started=time.monotonic()
    try:
        for label in ['before','after']:
            bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
            if label=='after':build(q)
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
            for o in bpy.data.objects:
                if o.name.startswith('Island02_Tree_'):o.hide_render=True
            mat=bpy.data.materials.new('PanelClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
            world=bpy.data.worlds.new('PanelWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
            data=bpy.data.lights.new('PanelSun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
            data=bpy.data.cameras.new('PanelCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000
            shots=[('detail',(-46,-160,24),(-75,-158,32),28),('context',(-10,-150,8),(-66,-146,25),24),('left_edge',(-20,-140,12),(-59,-181,32),28),('right_edge',(-10,-117,8),(-61,-128,22),28),('arch',(0,-71,2.6),(0,-185,12),24)]
            for name,pos,aim,lens in shots:
                p=H/(label+'-'+name+'.png');assert not p.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;scene.render.filepath=str(p);(H/'preview-progress.json').write_text(json.dumps(dict(stage=label+'_'+name,elapsed=time.monotonic()-started,images=result['images']),indent=2));bpy.ops.render.render(write_still=True)
                result['images'].append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),camera=pos,aim=aim,lens=lens,source_sha256=q['parent_sha256'],candidate=(label=='after')))
        result['result']='PANEL_MATCHED_SOURCE_CLAYS'
    except Exception:result.update(result='PANEL_PREVIEW_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;result.update(parent6_restored_clean=True,elapsed=time.monotonic()-started);(H/'preview-review.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
