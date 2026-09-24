"""Blender MCP: source sprig and bough atlas for efficient small plants."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[2];CONFIG=ROOT/'scripts/game/new_island_small_plants_v1.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def module(name):
 spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def groups(points,count,iterations):
 selected=[int(np.argmax(np.sum((points-points.mean(0))**2,axis=1)))];d=np.sum((points-points[selected[0]])**2,axis=1)
 while len(selected)<count:
  i=int(np.argmax(d));selected.append(i);d=np.minimum(d,np.sum((points-points[i])**2,axis=1))
 centres=points[selected]
 for _ in range(iterations):
  ids=np.argmin(np.sum((points[:,None]-centres[None])**2,axis=2),axis=1)
  assert len(set(ids))==count;centres=np.asarray([points[ids==i].mean(0) for i in range(count)])
 return ids
def pad_image(image,cfg):
 size=cfg['size'];grid=cfg['grid'];step=size//grid;a=np.empty(size*size*4,np.float32);image.pixels.foreach_get(a);a=a.reshape(size,size,4)
 alpha=a[:,:,3].copy();original=a.copy();changed=0
 for y in range(grid):
  for x in range(grid):
   t=a[y*step:(y+1)*step,x*step:(x+1)*step];valid=t[:,:,3]>=.9
   if not valid.any():continue
   rgb=t[:,:,:3].copy()
   for _ in range(cfg['rgb_padding_pixels']):
    v=valid.copy();r=rgb.copy()
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
     ys=slice(max(0,dy),min(step,step+dy));xs=slice(max(0,dx),min(step,step+dx));sy=slice(max(0,-dy),min(step,step-dy));sx=slice(max(0,-dx),min(step,step-dx))
     take=(~valid[ys,xs])&v[sy,sx];rgb[ys,xs][take]=r[sy,sx][take];valid[ys,xs][take]=True
   fill=(t[:,:,3]==0)&valid;t[:,:,:3][fill]=rgb[fill];changed+=int(fill.sum())
 assert np.array_equal(a[:,:,3],alpha) and np.array_equal(a[:,:,:3][alpha>0],original[:,:,:3][alpha>0])
 image.pixels.foreach_set(a.ravel());image.update();return changed
def main():
 cfg=read(CONFIG);source=ROOT/cfg['source_blend'];out=ROOT/cfg['source_directory'];raw=Path(cfg['inspection_directory'])
 assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==cfg['source_sha256']
 assert out.resolve()==Path(cfg['source_storage_directory']).resolve() and not any(out.iterdir())
 inspected=read(raw/'inspection.json');plan=read(raw/'sprig-transforms.json');assert plan['result']=='SMALL_SPRIG_TRANSFORMS_RECOVERED' and plan['source_inspection_sha256']==sha(raw/'inspection.json')
 arrays={}
 for row in inspected['rows']:
  assert sha(row['arrays'])==row['sha256'];arrays[row['name']]=np.load(row['arrays'])
 A=module('author_new_island_leaf_clusters');boughs=groups(np.asarray([r['centroid'] for r in plan['records']]),cfg['atlas']['bough_count'],cfg['atlas']['lloyd_iterations'])
 xyz_parts=[];normal_parts=[];uv_parts=[];length_parts=[];cards=[];tile=0;atlas=cfg['atlas'];grid=atlas['grid'];padding=atlas['tile_padding']
 def projection(xyz,normals,uv,lengths,identity):
  nonlocal tile
  centre=xyz.mean(0);eigen,basis=np.linalg.eigh(np.cov((xyz-centre).T));basis=basis[:,np.argsort(eigen)[::-1]]
  for axis in range(3):
   pivot=np.argmax(abs(basis[:,axis]))
   if basis[pivot,axis]<0:basis[:,axis]*=-1
  for axis in atlas['projection_axes']:
   u=basis[:,(axis+1)%3];v=basis[:,(axis+2)%3];n=np.cross(u,v);frame=np.array([u,v,n]);q=(xyz-centre)@frame.T
   lo=q[:,:2].min(0);hi=q[:,:2].max(0);extent=hi-lo;mid=(hi+lo)*.5;z=float(np.median(q[:,2]));cell=np.array([tile%grid,tile//grid]);offset=cell+.5-grid*.5
   assert extent.min()>.002 and tile<grid*grid
   xyz_parts.append(np.c_[(q[:,:2]-mid)/extent*(1-2*padding)+offset,(q[:,2]-z)/max(extent)].astype(np.float32))
   normal_parts.append((normals@frame.T).astype(np.float32));uv_parts.append(uv);length_parts.append(lengths)
   ring=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]]);points=centre+ring[:,0,None]*u+ring[:,1,None]*v+z*n
   coords=(cell+padding+(ring-lo)/extent*(1-2*padding))/grid
   cards.append(dict(**identity,axis=axis,tile=tile,xyz=points.tolist(),uv=coords.tolist(),normal=n.tolist()));tile+=1
 for kind in 'abcd':
  a=arrays['tree_small_02_leaves_'+kind+'_LOD1'];projection(a['vertices'][a['loops']],a['normals'],a['uv'],a['lengths'],dict(kind=kind))
 full=arrays[cfg['source_object']];faces=np.flatnonzero(full['material']==1)
 loops=np.concatenate([np.arange(s,s+n) for s,n in zip(full['starts'][faces],full['lengths'][faces])]);xyz=full['vertices'][full['loops'][loops]];normals=full['normals'][loops];uv=full['uv'][loops]
 sprig_ids=np.repeat(np.arange(plan['sprigs']),[r['loops'] for r in plan['records']]);loop_groups=boughs[sprig_ids];lengths=full['lengths'][faces];starts=np.r_[0,np.cumsum(lengths)[:-1]]
 for group in range(atlas['bough_count']):
  chosen=loop_groups==group;selected_faces=loop_groups[starts]==group
  assert int(chosen.sum())==int(lengths[selected_faces].sum())
  projection(xyz[chosen],normals[chosen],uv[chosen],lengths[selected_faces],dict(bough=group))
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
 colour=bpy.data.images['tree_small_02_leaves_diff.png'];alpha=bpy.data.images['tree_small_02_leaves_alpha.png'];assert colour.colorspace_settings.name=='sRGB'
 materials=[A.bake_material(mode,colour,alpha) for mode in ('ALBEDO','NORMAL')]
 for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
 points=np.concatenate(xyz_parts);normal=np.concatenate(normal_parts);uv=np.concatenate(uv_parts);lengths=np.concatenate(length_parts);starts=np.r_[0,np.cumsum(lengths)[:-1]]
 mesh=bpy.data.meshes.new('SOURCE_SmallPlantAtlas');mesh.from_pydata(points.tolist(),[],[tuple(range(int(s),int(s+n))) for s,n in zip(starts,lengths)])
 mesh.materials.append(materials[0]);mesh.polygons.foreach_set('use_smooth',np.ones(len(lengths),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
 mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normal.ravel());mesh.update()
 obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.scene.collection.objects.link(obj)
 scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.eevee.taa_render_samples=atlas['samples'];scene.render.resolution_x=scene.render.resolution_y=atlas['size'];scene.render.resolution_percentage=100
 scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
 camera=bpy.data.objects.new('SOURCE_AtlasCamera',bpy.data.cameras.new('SOURCE_AtlasCamera'));scene.collection.objects.link(camera);camera.location=(0,0,20);camera.data.type='ORTHO';camera.data.ortho_scale=grid;scene.camera=camera
 scene.world=bpy.data.worlds.new('SOURCE_AtlasWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0;scene.view_settings.exposure=0;scene.view_settings.gamma=1
 maps=[];padded=0
 for mode,mat in zip(('ALBEDO','NORMAL'),materials):
  mesh.materials[0]=mat;scene.view_settings.view_transform='Standard' if mode=='ALBEDO' else 'Raw';path=out/('LeafCluster_'+mode+'.png');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  if mode=='ALBEDO':
   image=bpy.data.images.load(str(path),check_existing=False);padded=pad_image(image,atlas);image.save(filepath=str(path),save_copy=True)
  maps.append(dict(file=path.name,sha256=sha(path),mode=mode))
 mesh.materials[0]=materials[0];scene.view_settings.view_transform='Standard'
 # Keep source texture paths through repository aliases; the whole source remains reproducible.
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
 blend=out/'SmallPlantAtlasSource.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,relative_remap=False)
 result=dict(result='SMALL_PLANT_ATLAS_SAVED',atlas_source_sha256=sha(blend),recipe_sha256=sha(CONFIG),author_sha256=sha(__file__),source_sha256=sha(source),
  maps=maps,tiles=tile,atlas_size=atlas['size'],sprigs=plan['sprigs'],boughs=atlas['bough_count'],cards=cards,sprig_transforms_sha256=sha(raw/'sprig-transforms.json'),
  bough_assignment=boughs.tolist(),transparent_rgb_padding_pixels=padded,source_colour_space='sRGB',atlas_colour_space='sRGB8',runtime_rollout=False)
 (out/'atlas-manifest.json').write_text(json.dumps(result,indent=2)+'\n');(out/'authoring-config.json').write_bytes(CONFIG.read_bytes());(out/'atlas-authoring-script.py').write_bytes(Path(__file__).read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==2
 for image in bpy.data.images:
  if image.source=='FILE':assert Path(bpy.path.abspath(image.filepath)).is_file(),image.filepath
 bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(source)==cfg['source_sha256']
 return {k:v for k,v in result.items() if k not in ('cards','bough_assignment')}
