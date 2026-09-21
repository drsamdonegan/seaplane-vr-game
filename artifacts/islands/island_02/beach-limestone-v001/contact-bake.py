"""Rebake the existing dry-beach contact receiver for the scanned pebble shapes."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('beach-occlusion-v001');ORIGINAL=P/'BeachContactOcclusion02.blend';TARGET=H/'BeachContactScanned02.blend';PNG=H/'T_BeachContactScanned02.png'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
def inspect():
 assert sha(ORIGINAL)==read(P/'source-manifest.json')['sha256'];bpy.ops.wm.open_mainfile(filepath=str(ORIGINAL),use_scripts=False,load_ui=False);poses=read(H/'beach-before.json');casters=[]
 for name,pose in poses.items():
  o=bpy.data.objects[name+'_Bake'];assert o.data.name==pose['mesh'];assert np.max(np.abs(np.array(o.matrix_world)-np.array(pose['matrix'])))<1e-6 and np.array_equal(np.array(o.matrix_world)[:3,3],np.array(pose['matrix'])[:3,3]);casters.append(o)
 receiver=bpy.data.objects['BeachContactReceiver'];receiver.data.calc_loop_triangles();assert len(casters)==1855 and len(bpy.context.scene.objects)==1856
 material=receiver.data.materials[0];ao=next(n for n in material.node_tree.nodes if n.type=='AMBIENT_OCCLUSION');r=dict(result='BEACH_CONTACT_BAKE_INSPECTED',pid=os.getpid(),source=str(ORIGINAL),sha256=sha(ORIGINAL),casters=len(casters),receiver_triangles=len(receiver.data.loop_triangles),distance_m=ao.inputs['Distance'].default_value,scene_samples=bpy.context.scene.cycles.samples,seed=bpy.context.scene.cycles.seed,clean=not bpy.data.is_dirty);write('bake-inspection.json',r);return r
def diagnose_bake_poses():
 assert Path(bpy.data.filepath).resolve()==ORIGINAL.resolve() and not bpy.data.is_dirty
 poses=read(H/'beach-before.json');rows=[];maximum=0;translation=0
 for name,pose in poses.items():
  o=bpy.data.objects[name+'_Bake'];assert o.data.name==pose['mesh'];a=np.array(o.matrix_world);b=np.array(pose['matrix']);e=float(np.abs(a-b).max());maximum=max(maximum,e);translation=max(translation,float(np.abs(a[:3,3]-b[:3,3]).max()))
  if e:rows.append(dict(name=name,error=e))
 r=dict(result='BAKE_POSE_ROUNDTRIP_DIAGNOSIS',maximum_matrix_component_error=maximum,maximum_translation_error_m=translation,different=len(rows),examples=rows[:5]);write('bake-pose-diagnosis.json',r);return r
def bake():
 assert Path(bpy.data.filepath).resolve()==ORIGINAL.resolve() and not bpy.data.is_dirty and sha(ORIGINAL)==read(P/'source-manifest.json')['sha256'];assert not TARGET.exists() and not PNG.exists();shape=read(H/'source02-manifest.json');assert sha(Path(shape['source']))==shape['sha256'];poses=read(H/'beach-before.json')
 scene=bpy.context.scene;receiver=bpy.data.objects['BeachContactReceiver'];mesh=receiver.data;before_receiver=[tuple(v.co) for v in mesh.vertices];before_poses={o.name:[list(r) for r in o.matrix_world] for o in scene.objects};before_uv=[tuple(x.uv) for x in mesh.uv_layers.active.data]
 with bpy.data.libraries.load(shape['source'],link=False) as (a,b):b.meshes=['BeachLimestone02_'+str(i) for i in range(4)]
 meshes={str(i):m for i,m in enumerate(b.meshes)}
 for name,pose in poses.items():bpy.data.objects[name+'_Bake'].data=meshes[pose['mesh'][-1]]
 image=bpy.data.images.new('Scanned beach stone contact 02',width=4096,height=2048,alpha=False,float_buffer=True);image.generated_color=(1,1,1,1);image.colorspace_settings.name='Non-Color';material=mesh.materials[0];texture=next(n for n in material.node_tree.nodes if n.type=='TEX_IMAGE');texture.image=image;material.node_tree.nodes.active=texture
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='CUDA'
 assert any(d.type=='CUDA' and d.use for d in prefs.devices);scene.render.engine='CYCLES';scene.cycles.device='GPU';assert scene.cycles.samples==32 and scene.cycles.seed==4101
 for o in scene.objects:o.select_set(False)
 receiver.select_set(True);bpy.context.view_layer.objects.active=receiver
 write('bake02-started.json',dict(result='BAKE_RUNNING',pid=os.getpid(),shape_sha256=shape['sha256'],receiver_unchanged=True,poses_unchanged=True,device='CUDA',samples=32,seed=4101,ao_distance_m=.30,resolution=[4096,2048]))
 status=bpy.ops.object.bake(type='EMIT');assert status=={'FINISHED'},status
 pixels=np.empty(4096*2048*4,np.float32);image.pixels.foreach_get(pixels);values=pixels.reshape(2048,4096,4)[:,:,0];assert np.isfinite(values).all() and values.min()<.5 and values.max()>.99;intermediate=values[(values>.02)&(values<.98)];levels=len(np.unique((intermediate*255).astype(np.uint8)));assert len(intermediate)>10000 and levels>32
 assert before_receiver==[tuple(v.co) for v in mesh.vertices] and before_uv==[tuple(x.uv) for x in mesh.uv_layers.active.data]
 assert before_poses=={o.name:[list(r) for r in o.matrix_world] for o in scene.objects}
 image.filepath_raw=str(PNG);image.file_format='PNG';image.save();image.pack();bpy.data.libraries.write(str(TARGET),{scene},path_remap='ABSOLUTE',fake_user=True,compress=True)
 r=dict(result='SCANNED_STONE_CONTACT_BAKED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),texture=str(PNG),texture_sha256=sha(PNG),parent=str(ORIGINAL),parent_sha256=sha(ORIGINAL),geometry_source=shape['source'],geometry_sha256=shape['sha256'],casters=1855,receiver_triangles=5890,receiver_geometry_uv_exact=True,bake_caster_poses_exact=True,device='CUDA',samples=32,seed=4101,ao_distance_m=.30,resolution=[4096,2048],intermediate_pixels=len(intermediate),quantized_intermediate_levels=levels,ao_statistics=dict(minimum=float(values.min()),mean=float(values.mean()),below_99=int((values<.99).sum()),below_50=int((values<.5).sum())),native_visual_acceptance=False)
 bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);assert len(bpy.context.scene.objects)==1856 and not bpy.data.is_dirty;assert bpy.data.images['Scanned beach stone contact 02'].packed_file;assert sha(ORIGINAL)==read(P/'source-manifest.json')['sha256'];r['saved_reopened']=True;write('contact02-manifest.json',r);return r

def close():
 assert not bpy.data.is_dirty;r=dict(result='SCANNED_CONTACT_BAKE_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('contact02-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
