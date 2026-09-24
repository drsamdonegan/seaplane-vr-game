"""Source-derived contact occlusion, official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shore-contact-v002')/'DriftwoodCove_BeachStones01.blend';BASE='2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 stones=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_BeachScatter_')];assert len(stones)==1855
 terrain=bpy.data.objects['SM_Island02_Continuous69'];terrain.data.calc_loop_triangles();faces=[];bounds=[[-46,206],[44,252]]
 for tri in terrain.data.loop_triangles:
  pts=[terrain.matrix_world@terrain.data.vertices[i].co for i in tri.vertices];centre=sum(pts,Vector())/3
  if bounds[0][0]-2<centre.x<bounds[1][0]+2 and bounds[0][1]-2<-centre.y<bounds[1][1]+2 and -1<centre.z<5 and tri.normal.z>.5 and tri.material_index in (1,3,4):faces.append(list(tri.vertices))
 assert faces
 ids=sorted(set(i for f in faces for i in f));index={v:i for i,v in enumerate(ids)};vertices=np.array([(terrain.matrix_world@terrain.data.vertices[i].co)[:] for i in ids]);triangles=np.array([[index[i] for i in face] for face in faces]);np.savez_compressed(H/'receiver-source.npz',vertices=vertices,triangles=triangles)
 poses={o.name:dict(mesh=o.data.name,matrix=[list(row) for row in o.matrix_world]) for o in stones};write('stone-poses.json',poses)
 devices=[];prefs=bpy.context.preferences.addons['cycles'].preferences
 for backend in ('OPTIX','CUDA'):
  try:
   prefs.compute_device_type=backend;prefs.refresh_devices();devices.append(dict(backend=backend,devices=[dict(name=d.name,type=d.type,id=d.id) for d in prefs.devices]))
  except Exception as exc:devices.append(dict(backend=backend,error=str(exc)))
 report=dict(result='BEACH_CONTACT_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,stones=len(stones),stone_meshes=sorted(set(o.data.name for o in stones)),receiver_vertices=len(vertices),receiver_triangles=len(triangles),bounds_local_m=bounds,devices=devices,clean=not bpy.data.is_dirty);write('source-inspection.json',report);return report
def close():
 assert not bpy.data.is_dirty;r=dict(result='BEACH_CONTACT_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def diagnose_receiver():
 terrain=bpy.data.objects['SM_Island02_Continuous69'];data=np.load(H/'receiver-source.npz');full=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());clip=BVHTree.FromPolygons([Vector(p) for p in data['vertices']],data['triangles'],all_triangles=True);rows=[]
 for name in json.loads((H/'stone-poses.json').read_text()):
  o=bpy.data.objects[name];p=o.matrix_world.translation;a=full.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)),12);b=clip.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)),12)
  if a[0] is None or b[0] is None or (a[0]-b[0]).length>.0002:
   rows.append(dict(name=name,position=list(p),full=None if a[0] is None else list(a[0]),clipped=None if b[0] is None else list(b[0]),full_normal=None if a[1] is None else list(a[1]),full_face=a[2],full_material=None if a[2] is None else terrain.data.polygons[a[2]].material_index))
 report=dict(result='RECEIVER_DIAGNOSED',pid=os.getpid(),filepath=bpy.data.filepath,dirty=bpy.data.is_dirty,terrain_modifiers=[dict(name=m.name,type=m.type) for m in terrain.modifiers],terrain_matrix=[list(r) for r in terrain.matrix_world],mismatches=rows);write('receiver-diagnosis.json',report);return dict(result=report['result'],mismatches=len(rows),first=rows[:5],modifiers=report['terrain_modifiers'])

def bake(revision=1,backend='OPTIX'):
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 suffix=str(revision).zfill(2);target=H/('BeachContactOcclusion'+suffix+'.blend');png=H/('T_BeachContactOcclusion'+suffix+'.png');assert not target.exists() and not png.exists()
 data=np.load(H/'receiver-source.npz');verts=data['vertices'];triangles=data['triangles'];poses=json.loads((H/'stone-poses.json').read_text())
 scene=bpy.data.scenes.new('Beach contact occlusion bake');collection=scene.collection;mesh=bpy.data.meshes.new('Exact current beach receiver');mesh.from_pydata(verts,[],triangles);mesh.update();receiver=bpy.data.objects.new('BeachContactReceiver',mesh);collection.objects.link(receiver)
 for face in mesh.polygons:face.use_smooth=True
 uv=mesh.uv_layers.new(name='Beach world projection')
 for loop in mesh.loops:
  x,y,z=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((x+46)/90,(-y-206)/46)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];full_bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());clip_bv=BVHTree.FromPolygons([Vector(p) for p in verts],triangles,all_triangles=True);max_error=0
 for name,pose in poses.items():
  original=bpy.data.objects[name];assert original.data.name==pose['mesh'] and [list(row) for row in original.matrix_world]==pose['matrix']
  pos=original.matrix_world.translation;ray_z=max((original.matrix_world@v.co).z for v in original.data.vertices)+.01
  # Start at the actual stone top: a five-metre ray can hit an unrelated overhead
  # cliff lip. We need the real receiving ground directly beneath the dry stone.
  a=full_bv.ray_cast(Vector((pos.x,pos.y,ray_z)),Vector((0,0,-1)),12)[0];b=clip_bv.ray_cast(Vector((pos.x,pos.y,ray_z)),Vector((0,0,-1)),12)[0];assert a is not None and b is not None;max_error=max(max_error,(a-b).length)
  obj=bpy.data.objects.new(name+'_Bake',original.data);collection.objects.link(obj);obj.matrix_world=original.matrix_world.copy()
 assert max_error<.0002,max_error
 image=bpy.data.images.new('Beach contact occlusion '+suffix,width=4096,height=2048,alpha=False,float_buffer=True);image.generated_color=(1,1,1,1);image.colorspace_settings.name='Non-Color'
 material=bpy.data.materials.new('Actual stone contact AO bake');material.use_nodes=True;nodes=material.node_tree.nodes;nodes.clear();ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.30;ao.only_local=False;ao.inside=False;ao.samples=16;emit=nodes.new('ShaderNodeEmission');output=nodes.new('ShaderNodeOutputMaterial');texture=nodes.new('ShaderNodeTexImage');texture.image=image;nodes.active=texture;material.node_tree.links.new(ao.outputs['AO'],emit.inputs['Color']);material.node_tree.links.new(emit.outputs['Emission'],output.inputs['Surface']);mesh.materials.append(material)
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type=backend;prefs.refresh_devices()
 for device in prefs.devices:device.use=device.type==backend
 assert any(d.type==backend and d.use for d in prefs.devices)
 scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=32;scene.cycles.seed=4101;scene.cycles.use_denoising=False;scene.render.bake.use_clear=False;scene.render.bake.margin=4;scene.render.bake.use_selected_to_active=False;scene.render.bake.target='IMAGE_TEXTURES'
 bpy.context.window.scene=scene
 for obj in scene.objects:obj.select_set(False)
 receiver.select_set(True);bpy.context.view_layer.objects.active=receiver
 write('bake-started'+suffix+'.json',dict(pid=os.getpid(),source_sha256=BASE,stones=1855,receiver_triangles=len(triangles),receiver_contacts_verified=1855,maximum_receiver_height_error_m=max_error,width=4096,height=2048,distance_m=.30,samples=32,seed=4101,engine='CYCLES',device=backend,scope='Static diffuse contact occlusion from exact current dry stones; no directional light, grass, cliffs or reflected water baked.'))
 status=bpy.ops.object.bake(type='EMIT');assert status=={'FINISHED'},status
 pixels=np.empty(4096*2048*4,np.float32);image.pixels.foreach_get(pixels);pixels=pixels.reshape((2048,4096,4));values=pixels[:,:,0];assert np.isfinite(values).all() and values.min()<.5 and values.max()>.99
 intermediate=values[(values>.02)&(values<.98)];assert len(intermediate)>10000 and len(np.unique((intermediate*255).astype(np.uint8)))>32,'Reject empty/black renderer-error result; real occlusion needs graded values'
 image.filepath_raw=str(png);image.file_format='PNG';image.save();image.pack();bpy.data.libraries.write(str(target),{scene},path_remap='ABSOLUTE',fake_user=True,compress=True)
 report=dict(result='BEACH_CONTACT_OCCLUSION_BAKED',pid=os.getpid(),source=str(target),sha256=sha(target),parent=str(P),parent_sha256=BASE,texture=str(png),texture_sha256=sha(png),receiver_triangles=len(triangles),stones=1855,maximum_receiver_height_error_m=max_error,resolution=[4096,2048],uv_blender='u=(localX+46)/90; v=(localY-206)/46',uv_unreal='u=(localX+46)/90; v=(252-localY)/46',ao_distance_m=.30,seed=4101,samples=32,ao_statistics=dict(minimum=float(values.min()),mean=float(values.mean()),below_99=int((values<.99).sum()),below_50=int((values<.5).sum())),native_visual_acceptance=False)
 write('source-manifest.json',report);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert len(bpy.data.scenes)==1 and len(bpy.context.scene.objects)==1856
 baked=bpy.data.images['Beach contact occlusion '+suffix];assert baked.packed_file and list(baked.size)==[4096,2048];assert sha(P)==BASE and sha(target)==report['sha256'];assert not bpy.data.is_dirty;report.update(saved_reopened=True,objects=1856,clean=True,device=backend,intermediate_pixels=len(intermediate),quantized_intermediate_levels=len(np.unique((intermediate*255).astype(np.uint8))));write('source-manifest.json',report);return report

def bake_from_contact():
 assert sha(P)==BASE and Path(bpy.data.filepath).resolve()==P.resolve()
 diagnosis=json.loads((H/'receiver-diagnosis.json').read_text());assert len(diagnosis['mismatches'])==1 and diagnosis['mismatches'][0]['name']=='Island02_BeachScatter_00046'
 assert not (H/'bake-started.json').exists() and bpy.data.scenes.get('Beach contact occlusion bake') is not None
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 return bake()

def bake_cuda():
 assert not bpy.data.is_dirty and sha(P)==BASE
 old=json.loads((H/'source-manifest.json').read_text());assert old['texture_sha256']=='8124367de3562a9c8b3a9494c601d869b311ad6b75d8e7a81ba11ce4bed2c276'
 write('rejected-optix-manifest.json',dict(old,result='REJECTED_OPTIX_KERNEL_FAILURE',reason='Native render log reports OPTIX_ERROR_INTERNAL_COMPILER_ERROR and missing optix.ptx.copysign.f32 implementation. Nominal bake return and simple min/max checks were insufficient; atlas must not be imported.',native_visual_acceptance=False))
 write('source-manifest.json',dict(result='NO_VALID_BAKE_YET',rejected='rejected-optix-manifest.json',native_visual_acceptance=False))
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 return bake(revision=2,backend='CUDA')
