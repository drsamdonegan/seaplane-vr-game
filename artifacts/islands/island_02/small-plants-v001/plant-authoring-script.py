"""Blender MCP: retain scanned sprig arrangement with bounded wood and foliage LODs."""
from pathlib import Path
import hashlib,importlib.util,json,math
import bpy,bmesh
import numpy as np
ROOT=Path(__file__).resolve().parents[2];CONFIG=ROOT/'scripts/game/new_island_small_plants_v1.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def module(name):
 spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 cfg=read(CONFIG);source=ROOT/cfg['source_blend'];out=ROOT/cfg['source_directory'];raw=Path(cfg['inspection_directory']);atlas=read(out/'atlas-manifest.json')
 assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==cfg['source_sha256']
 assert out.resolve()==Path(cfg['source_storage_directory']).resolve() and not (out/cfg['blend_name']).exists()
 assert atlas['recipe_sha256']==sha(CONFIG) and atlas['sprig_transforms_sha256']==sha(raw/'sprig-transforms.json')
 for row in atlas['maps']:assert sha(out/row['file'])==row['sha256']
 A=module('author_new_island_leaf_clusters');C=module('author_new_island_cluster_tree');B=module('author_new_island_bough_crown');S=module('new_island_crown_shape')
 original=bpy.data.objects[cfg['source_object']];mesh=original.data;plan=read(raw/'sprig-transforms.json');placement=read(ROOT/cfg['placement_recipe'])
 cloud=np.asarray([tuple(v.co) for v in mesh.vertices]);low=cloud.min(0);high=cloud.max(0);height=float(high[2])
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
 base=bpy.data.images.load(str(out/'LeafCluster_ALBEDO.png'),check_existing=False);normal=bpy.data.images.load(str(out/'LeafCluster_NORMAL.png'),check_existing=False);normal.colorspace_settings.name='Non-Color'
 bark=mesh.materials[2].copy();bark.name='SmallPlant_ClusterBark';branch=mesh.materials[0].copy();branch.name='SmallPlant_ClusterBranches'
 materials=[bark,branch,C.leaf_material('SmallPlant_LeafClusters',base,normal,None,cfg['leaf_tint'])]
 prototypes=[];reductions=[]
 for lod,foliage in enumerate(cfg['foliage_lods']):
  data=A.empty();wood_stats={}
  for role,label,target_role in [(2,'trunk',0),(0,'branches',1)]:
   obj=original.copy();obj.data=mesh.copy();bpy.context.scene.collection.objects.link(obj)
   bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=role],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(obj.data);bm.free()
   # Modifier normals are intentionally rebuilt on the simplified wood topology.
   custom=obj.data.attributes.get('custom_normal')
   if custom:obj.data.attributes.remove(custom)
   bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
   modifier=obj.modifiers.new('Source wood reduction','DECIMATE');modifier.ratio=cfg['wood_reduction'][label][lod];modifier.use_collapse_triangulate=True
   bpy.ops.object.modifier_apply(modifier=modifier.name);wood=obj.data;wood.calc_loop_triangles();wood_stats[label]=len(wood.loop_triangles)
   repaired=0;dropped=0
   for face in wood.polygons:
    xyz=np.asarray([tuple(wood.vertices[i].co) for i in face.vertices]);ns=np.asarray([tuple(wood.corner_normals[i].vector) for i in face.loop_indices]);uv=np.asarray([tuple(wood.uv_layers.active.data[i].uv) for i in face.loop_indices])
    geometric=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]);area=float(np.linalg.norm(geometric))
    if area<=1e-12:dropped+=1;continue
    invalid=np.linalg.norm(ns,axis=1)<.99
    if invalid.any():
     # Opposing flat branch faces can cancel an averaged vertex normal after
     # collapse. Use the nondegenerate face normal only at those corners.
     ns[invalid]=geometric/area;repaired+=int(invalid.sum())
    if np.linalg.norm(ns,axis=1).min()<.99:raise RuntimeError('Invalid simplified wood normals')
    A.append_face(data,xyz,ns,uv,target_role)
   wood_stats[label+'_repaired_corner_normals']=repaired;wood_stats[label+'_zero_area_faces_removed']=dropped
   bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(wood)
  leaf_cards=0
  if foliage=='sprigs':
   sources=[]
   for record in plan['records']:
    matrix=np.asarray(record['matrix']);normal_matrix=np.linalg.inv(matrix[:3]).T
    for card in [c for c in atlas['cards'] if c.get('kind')==record['kind']]:
     points=np.c_[np.asarray(card['xyz']),np.ones(4)]@matrix;n=np.asarray(card['normal'])@normal_matrix;n/=np.linalg.norm(n)
     sources.append((points,np.asarray(card['uv']),n))
  else:sources=[(np.asarray(c['xyz']),np.asarray(c['uv']),np.asarray(c['normal'])) for c in atlas['cards'] if 'bough' in c]
  for points,uv,n in sources:
   clipped=B.clipped(points,uv,low,high)
   if clipped is None:continue
   points,uv=clipped
   for i in range(1,len(points)-1):
    ids=[0,i,i+1]
    if np.linalg.norm(np.cross(points[i]-points[0],points[i+1]-points[0]))<1e-11:continue
    A.append_face(data,points[ids],[n]*3,uv[ids],2)
   leaf_cards+=1
  prototype=A.make_mesh('SOURCE_SmallPlant_LOD'+str(lod),data,materials);prototypes.append(prototype)
  reductions.append(dict(lod=lod,wood=wood_stats,foliage=foliage,leaf_cards=leaf_cards,triangles=len(prototype.data.loop_triangles)))
 source_points=[np.asarray([tuple(v.co) for v in o.data.vertices]) for o in prototypes];aggregate=np.concatenate(source_points);made=[];rows=[];fits=[]
 for variant in cfg['variants']:
  allowed=np.asarray(next(r['bounds_cm'] for r in placement['prototypes'] if r['name']==variant['replaces']));box=allowed*[.01,-.01,.01];lo=box.min(0);hi=box.max(0)
  shape=variant['crown_shape'];proof=S.validate(aggregate,shape,height);shaped=[S.deform(x,shape,height) for x in source_points]
  angle=math.radians(variant['yaw_deg']);rotation=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])
  allpoints=np.concatenate([s[0] for s in shaped])@rotation.T
  xy=min(*(lo[:2]/allpoints.min(0)[:2]),*(hi[:2]/allpoints.max(0)[:2]))*cfg['bounds_margin'];z=hi[2]/aggregate[:,2].max()*cfg['bounds_margin'];below=lo[2]/aggregate[:,2].min()*cfg['bounds_margin']
  transform=np.diag([xy,xy,z])@rotation;below_transform=np.diag([xy,xy,below])@rotation;fits.append(dict(name=variant['name'],xy_scale=xy,z_scale=z,below_scale=below,shape=proof))
  for lod,prototype in enumerate(prototypes):
   m=prototype.data;xyz,jac=shaped[lod];xyz=xyz@transform.T;negative=source_points[lod][:,2]<0;xyz[negative]=source_points[lod][negative]@below_transform.T
   corners=np.asarray([l.vertex_index for l in m.loops]);original_normals=np.asarray([tuple(n.vector) for n in m.corner_normals]);normals=np.linalg.solve(jac[corners].transpose(0,2,1),original_normals[...,None])[...,0]
   desired=normals@np.linalg.inv(transform);negative_loops=negative[corners];desired[negative_loops]=original_normals[negative_loops]@np.linalg.inv(below_transform);desired/=np.linalg.norm(desired,axis=1)[:,None]
   m.calc_loop_triangles();tri=np.asarray([tuple(t.vertices) for t in m.loop_triangles]);tri_loops=np.asarray([tuple(t.loops) for t in m.loop_triangles]);roles=np.asarray([t.material_index for t in m.loop_triangles]);uv=np.asarray([tuple(x.uv) for x in m.uv_layers.active.data])[tri_loops]
   name=variant['name']+(f'_LOD{lod}' if lod else '');final=bpy.data.meshes.new(name);final.from_pydata(xyz.astype(np.float32).tolist(),[],tri.tolist())
   for mat in materials:final.materials.append(mat)
   final.polygons.foreach_set('material_index',roles);final.polygons.foreach_set('use_smooth',np.ones(len(tri),bool));final.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
   desired=desired[tri_loops].reshape(-1,3);final.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',desired.astype(np.float32).ravel());final.update();final.calc_loop_triangles()
   actual=np.asarray([tuple(v.co) for v in final.vertices]);native=actual*[100,-100,100];ns=np.asarray([tuple(n.vector) for n in final.corner_normals]);normal_error=float(np.degrees(np.arccos(np.clip(np.sum(ns*desired,axis=1),-1,1))).max())
   assert np.all(native.min(0)>=allowed[0]-.001) and np.all(native.max(0)<=allowed[1]+.001)
   assert np.linalg.norm(ns,axis=1).min()>.99 and normal_error<.1
   assert np.linalg.norm(np.cross(actual[tri[:,1]]-actual[tri[:,0]],actual[tri[:,2]]-actual[tri[:,0]]),axis=1).min()>1e-12
   obj=bpy.data.objects.new(name,final);bpy.context.scene.collection.objects.link(obj);obj.hide_render=lod!=0;obj['island_feature']='island_02';obj['source_prototype']=variant['replaces'];obj['lod']=lod;made.append(obj)
   rows.append(dict(name=name,replaces=variant['replaces'],lod=lod,triangles=len(final.loop_triangles),materials=[m.name for m in materials],bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],allowed_bounds_cm=allowed.tolist(),zero_normals=0,zero_area_triangles=0,normal_fit_error_deg=normal_error))
 for obj in list(bpy.data.objects):
  if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
 bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
 dest=out/cfg['blend_name'];bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 result=dict(result='SMALL_PLANTS_SOURCE_SAVED',blend_sha256=sha(dest),source_sha256=sha(source),recipe_sha256=sha(CONFIG),author_sha256=sha(__file__),atlas_manifest_sha256=sha(out/'atlas-manifest.json'),sprig_transforms_sha256=sha(raw/'sprig-transforms.json'),lods=rows,fits=fits,reductions=reductions,runtime_rollout=False,AAA_accepted=False)
 (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(out/'plant-authoring-script.py').write_bytes(Path(__file__).read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==12 and sha(source)==cfg['source_sha256']
 for image in bpy.data.images:
  if image.source=='FILE':assert Path(bpy.path.abspath(image.filepath)).is_file(),image.filepath
 return result
