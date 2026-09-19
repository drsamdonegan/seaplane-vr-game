"""Inspect and refine the four existing reef-stone prototypes via official Blender MCP."""
from pathlib import Path
import bpy, bmesh, numpy as np, json, hashlib, gzip, runpy, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
P=H.with_name('shelf-transition-v001')/'DriftwoodCove_ShelfFairing01.blend'
BASE='31411975b12797bfb8b3aa32ea05444a63795a31696a862db3e240a5d3bd0833'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def protected():return runpy.run_path(str(H.with_name('reef-shelf-v001')/'source.py'))['protected']()
def inspect():
 assert sha(P)==BASE
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 objects=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_ReefShelf_')]
 assert len(objects)==599
 rows=[]
 for name in sorted(set(o.data.name for o in objects)):
  m=bpy.data.meshes[name];m.calc_loop_triangles();v=np.array([x.co[:] for x in m.vertices]);tri=np.array([x.vertices[:] for x in m.loop_triangles]);np.savez_compressed(H/(name+'-before.npz'),vertices=v,triangles=tri)
  rows.append(dict(mesh=name,vertices=len(v),triangles=len(tri),smooth_faces=sum(p.use_smooth for p in m.polygons),bounds=[v.min(0).tolist(),v.max(0).tolist()],users=sum(o.data==m for o in objects)))
 poses={o.name:dict(mesh=o.data.name,matrix=[list(r) for r in o.matrix_world]) for o in objects}
 write('reef-before.json',poses)
 (H/'protected-before.json.gz').write_bytes(gzip.compress(json.dumps(protected()).encode(),mtime=0))
 r=dict(result='WEATHERED_STONE_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),meshes=rows,clean=not bpy.data.is_dirty)
 write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty
 r=dict(result='WEATHERED_STONE_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 target=H/'DriftwoodCove_WeatheredStones01.blend';assert not target.exists()
 before=json.loads(gzip.decompress((H/'protected-before.json.gz').read_bytes()));assert protected()==before
 poses=json.loads((H/'reef-before.json').read_text());meshes={};changes=[]
 for variant in range(4):
  old=bpy.data.meshes['ReefFracture_'+str(variant)];m=old.copy();m.name='WeatheredReef_'+str(variant)
  vertices=np.array([v.co[:] for v in m.vertices],np.float64);original=vertices.copy();edges=np.array([e.vertices[:] for e in m.edges]);degree=np.bincount(edges.ravel(),minlength=len(vertices)).astype(float)
  # Local abrasion: repeated convex averages round the chipped edges while retaining
  # the asymmetric slab. No expansion, displacement noise or added geometry.
  for _ in range(4):
   total=np.zeros_like(vertices);np.add.at(total,edges[:,0],vertices[edges[:,1]]);np.add.at(total,edges[:,1],vertices[edges[:,0]])
   vertices=vertices*.65+(total/degree[:,None])*.35
  assert np.all(vertices.min(0)>=original.min(0)) and np.all(vertices.max(0)<=original.max(0))
  m.vertices.foreach_set('co',vertices.astype(np.float32).ravel())
  for polygon in m.polygons:polygon.use_smooth=True
  m.update();meshes[str(variant)]=m
  changes.append(dict(variant=str(variant),vertices=len(vertices),triangles=len(m.polygons),maximum_abrasion_m=float(np.linalg.norm(vertices-original,axis=1).max()),bounds=[vertices.min(0).tolist(),vertices.max(0).tolist()]))
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());contacts=[]
 for name,pose in poses.items():
  o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'];variant=pose['mesh'][-1];m=meshes[variant]
  points=[o.matrix_world@v.co for v in m.vertices];signed=[]
  for point in points:
   hit,normal,face,dist=bv.ray_cast(Vector((point.x,point.y,.05)),Vector((0,0,-1)),8)
   assert hit is not None,name
   signed.append(point.z-hit.z)
  assert min(signed)<-.012 and max(signed)>.005 and max(signed)<.35,(name,min(signed),max(signed))
  assert max(p.z for p in points)<-.35
  contacts.append(dict(name=name,variant=variant,range_m=[min(signed),max(signed)],highest_vertex_m=max(p.z for p in points)))
 for name,pose in poses.items():bpy.data.objects[name].data=meshes[pose['mesh'][-1]]
 def check():
  assert protected()==before
  for name,pose in poses.items():
   o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'] and o.data.name=='WeatheredReef_'+pose['mesh'][-1]
 check();write('contacts.json',contacts);write('shape-changes.json',changes)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False)
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='WEATHERED_STONES_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),protected_objects_exact=len(before),stones=599,stone_transforms_exact=True,stone_vertices_contact_checked=599*288,meshes=changes,clean=not bpy.data.is_dirty,native_visual_acceptance=False)
 write('source-manifest.json',r);return r

def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty and sha(target)==manifest['sha256'];exports=[]
 try:
  for variant in range(4):
   name='SM_WeatheredReef_'+str(variant);path=H/(name+'.fbx');assert not path.exists();mesh=bpy.data.meshes['WeatheredReef_'+str(variant)].copy();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
   coords=np.array([v.co[:] for v in mesh.vertices],np.float32);mesh.calc_loop_triangles();tri=np.array([t.vertices[:] for t in mesh.loop_triangles],np.int32);normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
   mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   pts=coords*np.array([100,-100,100],np.float32);expected=dict(vertices_cm=pts.tolist(),triangles=tri.tolist(),bounds_cm=[pts.min(0).tolist(),pts.max(0).tolist()],corner_normals=(normals*np.array([1,-1,1])).tolist());write(name+'-expected.json',expected)
   exports.append(dict(variant=str(variant),mesh=name,fbx=str(path),fbx_sha256=sha(path),vertices=len(coords),triangles=len(tri),bounds_cm=expected['bounds_cm'],expected_sha256=sha(H/(name+'-expected.json'))));bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==json.loads(gzip.decompress((H/'protected-before.json.gz').read_bytes())) and not bpy.data.is_dirty and sha(target)==manifest['sha256']
 r=dict(result='WEATHERED_STONES_EXPORTED',source_sha256=manifest['sha256'],meshes=exports);write('export-manifest.json',r);return r
