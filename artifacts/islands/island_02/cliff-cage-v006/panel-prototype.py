"""Cheap full-context clay study before expensive crease cutting and closure rebuild."""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib,math,traceback
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')

def run(view,kind='base'):
    assert view in ('detail','wide') and kind in ('base','bedded','graded');prefix={'base':'prototype-','bedded':'bedded-prototype-','graded':'graded-prototype-'}[kind]
    q=json.loads((H/'config.json').read_text());source=R/q['source'];image=H/(prefix+view+'.png')
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not image.exists()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    names=('SM_Island02_Sector_04','SM_Island02_Sector_05');a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array']
    try:
        old={name:a(bpy.data.objects[name].data.vertices,'co',3,np.float32) for name in names};maker=runpy.run_path(str(H/('field.py' if kind=='base' else 'bedding-field.py')))['make'];deform,report=maker(old,q) if kind=='base' else maker(old,q,graded=kind=='graded')
        for name in names:
            o=bpy.data.objects[name];m=o.data;v=old[name];nv=deform(name,v);m.vertices.foreach_set('co',nv.ravel());m.update()
            f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);caps=runpy.run_path(str(H/'shared-closure.py'))['masks'](name,f);capmask=caps[0]|caps[1]
            flat=np.all(np.any(nv!=v,axis=1)[f],axis=1)&~capmask;smooth=a(m.polygons,'use_smooth',1,np.bool_);smooth[flat]=False;m.polygons.foreach_set('use_smooth',smooth);m.update()
            raw=np.zeros((len(f),3,3));xyz=nv.astype(float);gn=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);length=np.linalg.norm(gn,axis=1);assert np.all(capmask[length==0]) and np.all(length[flat]>0)
            report.setdefault('unreconstructed_cap_zero_faces',{})[name]=np.flatnonzero(length==0).tolist()
            raw[flat]=(gn[flat]/length[flat,None])[:,None,:];m.normals_split_custom_set(raw.reshape(-1,3).tolist());m.update()
        report.update(result='PLANAR_PANEL_COARSE_CONTEXT_PROTOTYPE',kind=kind,view=view,parent_sha256=q['source_sha256'],image=str(image),scope='Original dense walls deformed for a cheap visual proof only; exact crease cuts, conditioned topology and rebuilt shared caps are not applied. Not a qualified full source/native/gameplay result.')
        (H/(prefix+view+'-design.json')).write_text(json.dumps(report,indent=2)+'\n')
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8
        scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('PlanarPanelNeutral');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.32,.30,.27,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('PlanarPanelWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('PlanarPanelSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('PlanarPanelCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
        pos,aim=((30,-174,10),(55,-189,21)) if view=='detail' else ((0,-160,9),(49,-194,19));camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(image);bpy.ops.render.render(write_still=True)
    except Exception:
        (H/(prefix+view+'-failure.json')).write_text(json.dumps(dict(error=traceback.format_exc()),indent=2)+'\n');raise
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840 and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    return dict(result=report['result'],image=str(image),panels=report['panel_count'],maximum_internal_diagonal_degrees=report['maximum_internal_diagonal_degrees'],coarse_displacement_m=report['coarse_displacement_m'],source_reopened_clean=True)
