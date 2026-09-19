"""Inspect and author a source-derived bough occlusion atlas via Blender MCP."""
from pathlib import Path
import json,hashlib
import bpy
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/leaf-shade-v001');P=H.with_name('bough-atlas-v003')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def geometry(mesh):
 import numpy as np
 digest=hashlib.sha256()
 for collection,field,width,dtype in [(mesh.vertices,'co',3,np.float32),(mesh.loops,'vertex_index',1,np.int32),(mesh.corner_normals,'vector',3,np.float32),(mesh.uv_layers.active.data,'uv',2,np.float32)]:
  values=np.empty(len(collection)*width,dtype=dtype);collection.foreach_get(field,values);digest.update(values.tobytes())
 return digest.hexdigest()
def inspect():
 assert not bpy.data.is_dirty;source=P/'BoughAtlasSource.blend';expected=json.loads((P/'atlas-manifest.json').read_text())['atlas_source_sha256'];assert sha(source)==expected
 bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 scene=bpy.context.scene;objects=[dict(name=o.name,type=o.type,vertices=len(o.data.vertices),polygons=len(o.data.polygons),materials=[m.name for m in o.data.materials]) for o in scene.objects if o.type=='MESH'];materials={}
 for o in scene.objects:
  if o.type!='MESH':continue
  for m in o.data.materials:
   if m:materials[m.name]=dict(nodes=[dict(name=n.name,type=n.bl_idname,inputs=[dict(name=i.name,default=str(i.default_value) if hasattr(i,'default_value') else None) for i in n.inputs]) for n in m.node_tree.nodes],links=[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
 result=dict(result='LEAF_SHADE1_BOUGH_SOURCE_INSPECTED',source=str(source),source_sha256=expected,objects=objects,materials=materials,render=dict(engine=scene.render.engine,resolution=[scene.render.resolution_x,scene.render.resolution_y],samples=scene.eevee.taa_render_samples,camera=scene.camera.name,ortho_scale=scene.camera.data.ortho_scale),images=[dict(name=i.name,path=i.filepath,size=list(i.size),space=i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']);write(H/'source-inspection.json',result);return result
def author_ao(version='01',radius=.12):
 assert version in ('01','02');assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(P/'BoughAtlasSource.blend').resolve();out=H/('source-ao-'+version);out.mkdir(exist_ok=False);source=Path(bpy.data.filepath);source_hash=sha(source);obj=bpy.data.objects['SOURCE_ActualBoughAtlas'];before=geometry(obj.data);scene=bpy.context.scene
 mat=obj.data.materials[0].copy();mat.name='BAKE_ONLY_BOUGH_OCCLUSION'+version;obj.data.materials[0]=mat;nodes=mat.node_tree.nodes;links=mat.node_tree.links;emission=nodes['Emission'];ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=radius;ao.samples=16;ao.inside=False;ao.only_local=True
 for link in list(emission.inputs['Color'].links):links.remove(link)
 links.new(ao.outputs['AO'],emission.inputs['Color'])
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.06;scene.cycles.transparent_max_bounces=32;scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_x=scene.render.resolution_y=2048;scene.render.resolution_percentage=100;scene.view_settings.view_transform='Raw';scene.view_settings.exposure=0;scene.view_settings.gamma=1;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8';scene.render.film_transparent=True;scene.render.filepath=str(out/'BoughOcclusion01.png')
 for image in bpy.data.images:
  if image.source=='FILE' and image.filepath:image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve())
 assert geometry(obj.data)==before;blend=out/'BoughOcclusionSource01.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
 recipe=dict(result='AO_SOURCE_PREPARED_RENDERING',source=str(source),source_sha256=source_hash,blend=str(blend),blend_sha256=sha(blend),geometry_sha256=before,occlusion_distance=radius,ao_samples=16,render_samples=16,resolution=[2048,2048],device='CPU',minimum_xy_tile_gap=.09,radius_below_tile_gap=radius<.09,scope='Additional AO only. Source vertex positions/normals/UVs unchanged. Native albedo/alpha/normal textures not replaced. Author config uses .045 padding each side; .09 minimum separation. Version02 uses .075 radius to exclude adjacent tiles. Version01 radius .12 was too large for that guarantee.');write(out/'recipe.json',recipe)
 bpy.ops.render.render(write_still=True);assert geometry(obj.data)==before and sha(source)==source_hash
 image=bpy.data.images.load(str(out/'BoughOcclusion01.png'),check_existing=False);result=dict(recipe,result='AO_SOURCE_RENDER_COMPLETE',image=str(out/'BoughOcclusion01.png'),image_sha256=sha(out/'BoughOcclusion01.png'),size=list(image.size),original_source_exact=True,geometry_exact=True);write(out/'result.json',result);return result
def pad_ao(version='01'):
 import numpy as np
 out=H/('source-ao-'+version);proof=json.loads((out/'result.json').read_text());assert sha(out/'BoughOcclusion01.png')==proof['image_sha256'];img=bpy.data.images.load(str(out/'BoughOcclusion01.png'),check_existing=False);img.colorspace_settings.name='Non-Color';a=np.empty(len(img.pixels),np.float32);img.pixels.foreach_get(a);a=a.reshape(2048,2048,4);values=a[:,:,0].copy();alpha=a[:,:,3].copy();valid_original=alpha>=.9
 for y in range(16):
  for x in range(16):
   v=valid_original[y*128:(y+1)*128,x*128:(x+1)*128].copy();t=values[y*128:(y+1)*128,x*128:(x+1)*128];t[~v]=1
   for _ in range(8):
    oldv=v.copy();oldt=t.copy()
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
     ys=slice(max(0,dy),min(128,128+dy));xs=slice(max(0,dx),min(128,128+dx));sy=slice(max(0,-dy),min(128,128-dy));sx=slice(max(0,-dx),min(128,128-dx));take=(~v[ys,xs])&oldv[sy,sx];t[ys,xs][take]=oldt[sy,sx][take];v[ys,xs][take]=True
 a[:,:,:3]=values[:,:,None];a[:,:,3]=1;img.pixels.foreach_set(a.ravel());img.update();target=out/'BoughOcclusion01_Padded.png';img.save(filepath=str(target),save_copy=True)
 result=dict(result='AO_TILE_PADDING_COMPLETE',file=str(target),sha256=sha(target),size=list(img.size),padding_pixels=8,original_alpha_not_used_or_replaced=True,stats_opaque={k:float(v) for k,v in zip(['p05','p50','p95'],np.percentile(values[valid_original],[5,50,95]))},scope='Linear AO; eight-pixel independent padding in each 128px tile. Empty tiles white. Native original opacity remains authoritative. Only mature-tree bough materials sharing original 16x16 atlas may use this texture.');write(out/'padding.json',result);return result
