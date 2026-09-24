"""Temporary source comparison with complete natural-tree context and exact restoration."""
from pathlib import Path
import hashlib,json,runpy
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v023'
P=json.loads((OUT/'config.json').read_text())
SOURCE=ROOT/'artifacts/islands/island_02/canopy-v020/DriftwoodCove_Canopy.blend'

def run(mode,view='close',context=True):
    assert mode in ('before','after') and view in P['views'] and not bpy.data.is_dirty
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==P['baseline_sha256']
    name=f'{mode}-{view}'+('-context' if context else '')
    assert not (OUT/(name+'.png')).exists()
    result=dict(result='TEMPORARY_OUTER_SHOULDER_PREVIEW',mode=mode,view=view,context=context,
                plants_moved=[],placement_qualified=False,baseline_sha256=P['baseline_sha256'])
    try:
        if mode=='after':
            G=runpy.run_path(str(OUT/'geometry.py'))
            result['geometry']=[G['modify'](bpy.data.objects[n].data,n) for n in P['targets']]
        scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
        scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
        shade=scene.display.shading;shade.light='STUDIO';shade.color_type='OBJECT'
        shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
        visible=[]; low,high=P['context_bounds_blender_m']
        for o in bpy.data.objects:
            o.color=(.59,.56,.47,1)
            if o.name.startswith('Island02_Tree_'):
                o.hide_render=not(context and (view=='aerial' or (low[0]<o.location.x<high[0] and low[1]<o.location.y<high[1])))
                o.color=(.12,.20,.05,1)
                if not o.hide_render:visible.append(o.name)
        if context and mode=='after':
            deps=bpy.context.evaluated_depsgraph_get()
            terrains=[(o,BVHTree.FromObject(o,deps)) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
            for n in visible:
                o=bpy.data.objects[n];pos=Vector((o.location.x,o.location.y,200));hits=[]
                for terrain,bvh in terrains:
                    hit=bvh.ray_cast(terrain.matrix_world.inverted()@pos,Vector((0,0,-1)),300)
                    if hit[0] is not None:hits.append((terrain.matrix_world@hit[0]).z)
                assert hits;z=max(hits)-.12
                if abs(z-o.location.z)>.001:
                    result['plants_moved'].append(dict(name=o.name,before_z=o.location.z,after_z=z));o.location.z=z
        data=bpy.data.cameras.new('OuterShoulder_Diagnostic');cam=bpy.data.objects.new(data.name,data)
        scene.collection.objects.link(cam);scene.camera=cam
        data.lens=18;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_end=3000
        definition=P['views'][view]
        cam.location=(definition['position'][0],-definition['position'][1],definition['position'][2])
        target=Vector((definition['target'][0],-definition['target'][1],definition['target'][2]))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(OUT/(name+'.png'));bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
        result.update(visible_plants=len(visible),camera=definition,horizontal_fov_deg=90,image=scene.render.filepath)
    finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    result.update(baseline_reopened_clean=not bpy.data.is_dirty,objects=len(bpy.data.objects))
    (OUT/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    return result
