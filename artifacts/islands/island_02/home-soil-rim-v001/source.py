"""Source inspection and coherent local rim repair through Blender MCP."""
from pathlib import Path
import bpy,json,hashlib,os,numpy as np
H=Path(__file__).absolute().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def owned():assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
def fingerprint(o):
 r=dict(type=o.type,matrix=[list(row) for row in o.matrix_world],parent=o.parent.name if o.parent else None)
 if o.type=='MESH':
  m=o.data;r['mesh']=hashlib.sha256(arr(m.vertices,'co',3).tobytes()+arr(m.loops,'vertex_index',dtype=np.int32).tobytes()+arr(m.polygons,'material_index',dtype=np.int32).tobytes()).hexdigest()
 return r
def inspect():
 owned();p=read(H/'before.json');source=Path(p['source']);assert sha(source)==p['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);o=bpy.data.objects['SM_HomeUpperJoin02'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(H.with_name('home-cliff-join-v001')/'wall-upper.npz');assert np.array_equal(v,d['vertices']) and np.array_equal(f,d['triangles']);assert np.array_equal(np.array(o.matrix_world),np.eye(4))
 r=dict(result='H231_UPPER_RIM_SOURCE_INSPECTED',source=str(source),sha256=sha(source),objects={o.name:fingerprint(o) for o in bpy.data.objects},mesh=dict(vertices=len(v),triangles=len(f),materials=[m.name for m in o.data.materials]));(H/'source-inspection.json').write_text(json.dumps(r,indent=2));return dict(result=r['result'],objects=len(r['objects']),mesh=r['mesh'])
def clay_render(candidate=False):
 owned()
 from mathutils import Vector
 source=Path(read(H/'before.json')['source']);assert Path(bpy.data.filepath).resolve()==source.resolve();scene=bpy.context.scene
 if candidate:
  d=np.load(H/'geometry01.npz');m=bpy.data.objects['SM_HomeUpperJoin02'].data;m.vertices.foreach_set('co',d['vertices'].ravel());m.update();m.normals_split_custom_set_from_vertices(d['normals'].tolist());m.update()
 for o in bpy.data.objects:o.hide_render=o.name!='SM_HomeUpperJoin02'
 camera=bpy.data.objects.new('H232_DiagnosticCamera',bpy.data.cameras.new('H232_DiagnosticCamera'));scene.collection.objects.link(camera);view=read(H/'views.json')['forest_edge_south'];eye=Vector((view['position_cm'][0]/100,-view['position_cm'][1]/100,view['position_cm'][2]/100));target=Vector((view['target_cm'][0]/100,-view['target_cm'][1]/100,view['target_cm'][2]/100));camera.location=eye;camera.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();camera.data.lens=18;camera.data.sensor_width=36;camera.data.clip_end=2000;camera.hide_render=False;scene.camera=camera;scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='SINGLE';scene.display.shading.single_color=(.6,.55,.45);scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.render.resolution_x=2038;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(H/('study-clay.png' if candidate else 'source-clay.png'));bpy.ops.render.render(write_still=True);bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty;return dict(result='READONLY_SOURCE_CLAY_RENDERED',file=scene.render.filepath if False else str(H/('study-clay.png' if candidate else 'source-clay.png')))
def study_render():return clay_render(True)
def close_readonly():
 owned();source=Path(read(H/'before.json')['source']);assert Path(bpy.data.filepath).resolve()==source.resolve();r=dict(pid=os.getpid(),source=str(source),sha256=sha(source),dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(r,indent=2));return r
def author_mask():
 owned();before=read(H/'source-inspection.json');assert Path(bpy.data.filepath).resolve()==Path(before['source']).resolve();assert {o.name:fingerprint(o) for o in bpy.data.objects}==before['objects'];out=H/'HomeSoilRim01.blend';assert not out.exists();R=H.parents[3];assets=read(H/'root-mask-assets.json')
 for p,digest in assets.items():assert sha(R/p)==digest
 layer=dict(proposal=read(H/'root-mask-proposal.json'),bindings=read(H/'root-mask-bindings.json'),native_assets=assets,graph_verification=read(H/'root-mask-verification.json'),geometry_unchanged=True,reference_role='Native material layer on the accepted H231 source; terrain, tree geometry, placement, root fit and foliage motion retained.');text=bpy.data.texts.new('H232_RootSoilMask.json');text.write(json.dumps(layer,sort_keys=True));bpy.context.scene['H232_root_soil_mask']=sha(H/'root-mask-proposal.json');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and json.loads(bpy.data.texts['H232_RootSoilMask.json'].as_string())==layer;assert {o.name:fingerprint(o) for o in bpy.data.objects}==before['objects'];r=dict(result='ROOT_MASK_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,parent_source=before['source'],parent_sha256=before['sha256'],original_objects_exact=len(before['objects']),native_assets=assets,bindings=21,materials=5,geometry_unchanged=True);(H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close_saved():
 owned();r=read(H/'source-manifest.json');assert Path(bpy.data.filepath).resolve()==Path(r['source']).resolve() and sha(Path(r['source']))==r['sha256'];out=dict(pid=os.getpid(),source=r['source'],sha256=r['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(out,indent=2));return out
