"""Temporary full-context source geometry study; canonical source always reopened."""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib,math,traceback
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run(view,representation='coarse'):
    assert view in ('detail','wide') and representation in ('coarse','control');q=json.loads((H/'config.json').read_text());source=R/q['source'];label=view if representation=='coarse' else 'control-'+view;image=H/(label+'.png')
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not image.exists()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array'];names=('SM_Island02_Sector_04','SM_Island02_Sector_05');reports=[]
    try:
        evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q)
        if representation=='control':
            d=np.load(H/'face-cage.npz');new=bpy.data.meshes.new('IrregularBedControl');new.from_pydata(d['control_vertices_m'].tolist(),[],d['control_triangles'].tolist());new.update();obj=bpy.data.objects.new(new.name,new);bpy.context.scene.collection.objects.link(obj)
            for name in names:bpy.data.objects[name].hide_render=True
            prototype=H/'IrregularBedControl.blend'
            if not prototype.exists():bpy.data.libraries.write(str(prototype),{obj},fake_user=True,compress=True)
            reports.append(dict(control_only=True,prototype=str(prototype),triangles=len(new.polygons),limitation='Open rectangular control surface with the two original sections hidden; not a fitted closed wall or perimeter proof.'))
        for i,name in enumerate(names if representation=='coarse' else ()):
            o=bpy.data.objects[name];m=o.data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);n=v.copy()
            ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();top=np.repeat(v[:33640].reshape(145,232,3)[:,131,2],129);chart=runpy.run_path(str(H/'stable-chart.py'))['make'](name,q)
            n[ids]=evaluate(chart[ids],v[ids].astype(float),top).astype(np.float32)
            caps=runpy.run_path(str(H/'shared-closure.py'))['masks'](name,f);external=caps[i];internal=caps[1-i]
            n[np.unique(f[external])]=v[np.unique(f[external])]
            displacement=float(np.linalg.norm(n-v,axis=1).max());assert displacement<q['maximum_displacement_m']
            assert np.array_equal(n[:,2],v[:,2]) and np.array_equal(n[v[:,2]<=3],v[v[:,2]<=3])
            # Remove only the temporary interior cap, which would fold after a
            # coarse deformation. This preview is deliberately not a closed solid.
            keep=~internal;ff=f[keep];xyz=n.astype(float);gn=np.cross(xyz[ff[:,1]]-xyz[ff[:,0]],xyz[ff[:,2]]-xyz[ff[:,0]]);length=np.linalg.norm(gn,axis=1)
            assert np.all(length>0)
            new=bpy.data.meshes.new(name+'_Prototype');new.from_pydata(n.tolist(),[],ff.tolist());new.update();o.data=new
            new.polygons.foreach_set('use_smooth',np.zeros(len(ff),np.bool_));new.normals_split_custom_set(np.repeat(gn/length[:,None],3,axis=0).tolist());new.update()
            reports.append(dict(name=name,maximum_displacement_m=displacement,temporary_internal_cap_faces_removed=int(internal.sum()),z_low_shore_external_caps_exact=True))
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8
        scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('CageReviewNeutral');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('CageReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('CageReviewSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('CageReviewCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
        pos,aim=((30,-174,10),(55,-189,21)) if view=='detail' else ((0,-160,9),(49,-194,19));camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(image);bpy.ops.render.render(write_still=True)
    except Exception:
        (H/(label+'-failure.json')).write_text(json.dumps(dict(error=traceback.format_exc()),indent=2)+'\n');raise
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==840 and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    report=dict(result='IRREGULAR_BED_SOURCE_PROTOTYPE_RENDERED',image=str(image),view=view,representation=representation,source_sha256=q['source_sha256'],source_reopened_clean=True,mesh_records=reports,scope='Source prototype only: coarse deformed wall or unfitted open control surface. No exact crease clipping or closed collision/native source; perimeter integration remains provisional.')
    (H/(label+'-review.json')).write_text(json.dumps(report,indent=2)+'\n');return report
