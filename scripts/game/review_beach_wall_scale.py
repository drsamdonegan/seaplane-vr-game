"""Blender MCP: isolate the saved wall's geometry at native player cameras."""
from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def main(part='02a'):
 assert part in ['02a','02b','candidate60','candidate61']
 candidate=part.startswith('candidate');revision=int(part[9:]) if candidate else 60
 source=ROOT/(f'artifacts/environment/continuation/cliff-mass-v{revision}/CliffMass.blend' if candidate else 'artifacts/environment/continuation/cliff-mass-v59/CliffMass.blend' if part=='02a' else 'artifacts/environment/continuous-cliff-v10/ContinuousCliff.blend')
 assert not bpy.data.is_dirty
 bpy.ops.wm.open_mainfile(filepath=str(source))
 wall=bpy.data.objects['SM_PierLimestone_02B' if candidate else 'SM_CliffMass_Beach02A' if part=='02a' else 'SM_ContinuousCliff_02B']
 assert len(wall.data.polygons)==(json.loads((source.parent/'manifest.json').read_text())['triangles'] if candidate else 405094 if part=='02a' else 97039)
 out=ROOT/(f'gates/environment-art-next/cliff{revision}-geometry-review'+('' if part=='02a' else '-'+part));assert not out.exists();out.mkdir()
 for o in bpy.data.objects:o.hide_render=o!=wall
 wall.scale=(.7,.7,1);wall.location=(0,57,0)
 mat=bpy.data.materials.new('GeometryReviewClay');mat.diffuse_color=(.55,.51,.44,1);mat.use_nodes=True
 node=mat.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(.55,.51,.44,1);node.inputs['Roughness'].default_value=.8
 wall.data.materials.clear();wall.data.materials.append(mat)
 for p in wall.data.polygons:p.material_index=0
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True
 scene.render.threads_mode='FIXED';scene.render.threads=12
 scene.render.resolution_x=1600;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
 scene.world=bpy.data.worlds.new('GeometryReviewSky');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.75,1,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
 sun=bpy.data.objects.new('GeometryReviewSun',bpy.data.lights.new('GeometryReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=(.6,-.5,-.7)
 cam=bpy.data.objects.new('GeometryReviewCamera',bpy.data.cameras.new('GeometryReviewCamera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.angle=math.radians(90);cam.data.clip_end=1000
 views=[('beach',[55.755,190,2.95],[-3,78]),('beach-back',[55.755,190,2.95],[16,-135])]
 if revision==61:views=[views[0],('cliff-front',[55.755,190,2.95],[18,35]),('cliff-close',[78,174,2.95],[25,0])]
 for name,eye,(pitch,yaw) in views:
  a,b=map(math.radians,[pitch,yaw]);direction=Vector((math.cos(a)*math.cos(b),-math.cos(a)*math.sin(b),math.sin(a)))
  cam.location=eye;cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 result=dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),vertices=len(wall.data.vertices),triangles=len(wall.data.polygons),views=views,scope='Geometry diagnostic only; no native scene acceptance')
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'GeometryReview.blend'));return result
