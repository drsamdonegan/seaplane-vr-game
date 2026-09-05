"""Fixed-light CPU grid of actual saved LOD meshes; no placement or source changes."""
from pathlib import Path
import hashlib,json,math
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;OUT=HERE/'cycle-2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def review(angle='0'):
    angle=int(angle);assert angle in (0,45);label='grid-'+str(angle);saved=json.loads((OUT/'saved-readback.json').read_text());source=OUT/saved['blend'];assert sha(source)==saved['blend_sha256']
    path=OUT/(label+'.png');scene_path=OUT/(label+'.blend');assert not path.exists() and not scene_path.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
    for obj in scene.objects:obj.hide_render=True;obj.hide_set(True)
    materials={}
    for name,color,rough in (('Leaf',(.0675,.1385,.048,1),.76),('Bark',(.30,.235,.175,1),.88)):
        m=bpy.data.materials.new('REVIEW_ONLY_'+name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=rough;materials[name]=m
    textmat=bpy.data.materials.new('ReviewLabel');textmat.use_nodes=True;textmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.01,.01,.01,1)
    selected=[]
    def text(body,x,z,size=.5):
        curve=bpy.data.curves.new('Label','FONT');curve.body=body;curve.size=size;obj=bpy.data.objects.new('Label',curve);scene.collection.objects.link(obj);obj.location=(x,-1,z);obj.rotation_euler=(math.pi/2,0,0);curve.materials.append(textmat)
    families=('broadleaf_a','broadleaf_b','broadleaf_rim','small_tree')
    for row,family in enumerate(families):
        base='SM_Veg_'+family+'_00';z=(3-row)*8
        for level in range(4):
            name=base+('_LOD'+str(level) if level else '');obj=bpy.data.objects[name];obj.hide_render=False;obj.hide_set(False);obj.location=(level*9,0,z);obj.rotation_euler.z=math.radians(angle)
            for i,m in enumerate(obj.data.materials):obj.data.materials[i]=materials['Bark' if m.name=='MAT_Bark' else 'Leaf']
            obj.data.calc_loop_triangles();triangles=len(obj.data.loop_triangles);text(f'{family}  L{level}  {triangles}t',level*9-3.8,z-1.1,.36)
            selected.append({'prototype':base,'lod':level,'triangles':triangles,'scale':list(obj.scale)})
    text('SAVED PROTOTYPE LOD COMPARISON / '+str(angle)+'deg',-3.8,32,.55)
    world=bpy.data.worlds.new('LODReviewWorld');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.65,.70,.76,1);world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.8;scene.world=world
    light=bpy.data.lights.new('LODReviewSun','SUN');light.energy=2.5;light.angle=.08;obj=bpy.data.objects.new('LODReviewSun',light);scene.collection.objects.link(obj);obj.rotation_euler=tuple(math.radians(x) for x in (25,-30,-30))
    camera=bpy.data.cameras.new('LODReviewCamera');obj=bpy.data.objects.new('LODReviewCamera',camera);scene.collection.objects.link(obj);obj.location=(13.5,-60,15.5);obj.rotation_euler=(Vector((13.5,0,15.5))-obj.location).to_track_quat('-Z','Y').to_euler();camera.type='ORTHO';camera.ortho_scale=40;scene.camera=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.resolution_x=1440;scene.render.resolution_y=1280;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.render.filepath=str(path)
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path));bpy.ops.wm.open_mainfile(filepath=str(scene_path));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(source));assert sha(source)==saved['blend_sha256']
    record={'image':path.name,'image_sha256':sha(path),'review_blend':scene_path.name,'review_blend_sha256':sha(scene_path),'source_blend_sha256':sha(source),'builder_sha256':sha(__file__),
        'yaw_deg':angle,'meshes':selected,'renderer':'Cycles CPU,4threads,12samples','leaf_mean_recipe_linear':[.0675,.1385,.048],'bark_recipe_linear':[.30,.235,.175],
        'limits':'Shape comparison at enlarged orthographic size. Common mean recipe colors remove random color bias; not native material, switching, stereo or distance acceptance.'}
    (OUT/(label+'.json')).write_text(json.dumps(record,indent=2)+'\n');return {k:record[k] for k in ('image','image_sha256','source_blend_sha256','yaw_deg')}
