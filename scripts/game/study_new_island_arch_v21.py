"""Temporary neutral source studies; restore original source without saving previews."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-arch-v21/study-2')

def main():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v21.json').read_text())
    source=ROOT/p['cliff_revision']['source_blend']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==p['cliff_revision']['source_sha256']
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    spec=importlib.util.spec_from_file_location('arch_shape_study',ROOT/'scripts/game/new_island_massing_geometry_v21.py')
    M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    OUT.mkdir(parents=True,exist_ok=False);records=[]
    try:
        scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
        scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
        shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.background_type='WORLD'
        if scene.world is None:scene.world=bpy.data.worlds.new('REVIEW_WORLD')
        scene.world.color=(.12,.2,.27)
        data=bpy.data.cameras.new('REVIEW_CAMERA');camera=bpy.data.objects.new('REVIEW_CAMERA',data);scene.collection.objects.link(camera);scene.camera=camera
        data.lens=22;data.sensor_width=36;data.clip_end=10000
        bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.02));water=bpy.context.object;water.name='REVIEW_WATER'
        material=bpy.data.materials.new('REVIEW_WATER');material.diffuse_color=(.025,.28,.34,1);water.data.materials.append(material)
        mesh=bpy.data.objects[p['arch']['name']].data
        original=np.array([(v.co.x,-v.co.y,v.co.z) for v in mesh.vertices])
        for i in (0,15):
            obj=bpy.data.objects[f'SM_Island02_Sector_{i:02d}']
            M.G.CACHE[obj.name]=(np.array([(v.co.x,-v.co.y,v.co.z) for v in obj.data.vertices]),None,None)
        views={'front':([0,-6,7],[0,63,20]),'oblique':([70,0,45],[0,64,20])}
        for name,strength in [('baseline',0),('gentle',.22),('medium',.35),('steep',.48)]:
            p['cliff_revision']['arch_profile']['advance_per_height']=strength
            changed=original if strength==0 else M.reshape(p,original)
            for v,co in zip(mesh.vertices,changed):v.co=(co[0],-co[1],co[2])
            mesh.update();bpy.context.view_layer.update()
            for view,(position,target) in views.items():
                camera.location=(position[0],-position[1],position[2]);target=Vector((target[0],-target[1],target[2]))
                camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
                path=OUT/(name+'-'+view+'.png');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
                records.append(dict(name=name,advance_per_height=strength,view=view,image=str(path),maximum_change_m=float(np.linalg.norm(changed-original,axis=1).max())))
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    result=dict(result='ARCH_SHAPE_STUDIES',images=records,restored_source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
