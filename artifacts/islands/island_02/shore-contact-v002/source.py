"""Dry beach limestone prototypes, authored only via official Blender MCP."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,gzip,runpy,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
P=H.with_name('weathered-stones-v001')/'DriftwoodCove_WeatheredStones01.blend'
BASE='baee5031a31f98707f97eb21abb4110718678dcce4764d78992bf5973d67bf68'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def protected():
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name.startswith('Island02_BeachScatter_'):continue
  k=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and k not in cache:cache[k]=sig(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(k),matrix=[list(r) for r in o.matrix_world],materials=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],parent=o.parent.name if o.parent else None)
 return rows
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 objects=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_BeachScatter_')];assert len(objects)==1855
 rows=[]
 for name in sorted(set(o.data.name for o in objects)):
  m=bpy.data.meshes[name];m.calc_loop_triangles();v=np.array([x.co[:] for x in m.vertices]);tri=np.array([x.vertices[:] for x in m.loop_triangles]);np.savez_compressed(H/(name+'-before.npz'),vertices=v,triangles=tri)
  rows.append(dict(mesh=name,vertices=len(v),polygons=len(m.polygons),triangles=len(tri),smooth_faces=sum(p.use_smooth for p in m.polygons),bounds=[v.min(0).tolist(),v.max(0).tolist()],users=sum(o.data==m for o in objects),uv_layers=[u.name for u in m.uv_layers],materials=[x.name for x in m.materials]))
 poses={o.name:dict(mesh=o.data.name,matrix=[list(r) for r in o.matrix_world]) for o in objects};write('beach-before.json',poses);(H/'protected-source-before.json.gz').write_bytes(gzip.compress(json.dumps(protected()).encode(),mtime=0))
 r=dict(result='BEACH_STONE_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),meshes=rows,clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty
 r=dict(result='BEACH_STONE_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 target=H/'DriftwoodCove_BeachStones01.blend';assert not target.exists()
 before=json.loads(gzip.decompress((H/'protected-source-before.json.gz').read_bytes()));assert protected()==before
 poses=json.loads((H/'beach-before.json').read_text());meshes={};changes=[]
 for variant in range(4):
  old=bpy.data.meshes['CovePebble_'+str(variant)];m=old.copy();m.name='BeachStone01_'+str(variant);original=np.array([v.co[:] for v in m.vertices])
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
  vertices=np.array([v.co[:] for v in m.vertices],np.float64);subdivided=vertices.copy();edges=np.array([e.vertices[:] for e in m.edges]);degree=np.bincount(edges.ravel(),minlength=len(vertices)).astype(float)
  # Two restrained convex abrasion passes keep the irregular limestone shape.
  for _ in range(2):
   total=np.zeros_like(vertices);np.add.at(total,edges[:,0],vertices[edges[:,1]]);np.add.at(total,edges[:,1],vertices[edges[:,0]]);vertices=vertices*.65+(total/degree[:,None])*.35
  assert np.all(vertices.min(0)>=original.min(0)) and np.all(vertices.max(0)<=original.max(0))
  m.vertices.foreach_set('co',vertices.astype(np.float32).ravel())
  for p in m.polygons:p.use_smooth=True
  m.update();m.calc_loop_triangles();tri=np.array([t.vertices[:] for t in m.loop_triangles]);a,b,c=(vertices[tri[:,i]] for i in range(3));na=np.cross(b-a,c-a);a,b,c=(subdivided[tri[:,i]] for i in range(3));nb=np.cross(b-a,c-a)
  assert np.all(np.sum(na*nb,axis=1)>0) and np.all(np.linalg.norm(na,axis=1)>1e-10)
  assert len(tri)==672;meshes[str(variant)]=m;changes.append(dict(variant=str(variant),vertices=len(vertices),triangles=len(tri),maximum_abrasion_m=float(np.linalg.norm(vertices-subdivided,axis=1).max()),bounds=[vertices.min(0).tolist(),vertices.max(0).tolist()],degenerate_or_flipped_faces=0))
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());contacts=[];checked=0
 for name,pose in poses.items():
  o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'];variant=pose['mesh'][-1];m=meshes[variant];signed=[]
  for v in m.vertices:
   point=o.matrix_world@v.co;hit,n,face,dist=bv.ray_cast(Vector((point.x,point.y,5)),Vector((0,0,-1)),12);assert hit is not None,name;signed.append(point.z-hit.z)
  assert min(signed)<0 and max(signed)>.001,(name,min(signed),max(signed))
  checked+=len(signed);contacts.append(dict(name=name,variant=variant,range_m=[min(signed),max(signed)]))
 for name,pose in poses.items():bpy.data.objects[name].data=meshes[pose['mesh'][-1]]
 def check():
  assert protected()==before
  for name,pose in poses.items():
   o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'] and o.data.name=='BeachStone01_'+pose['mesh'][-1]
 check();write('contacts.json',contacts);write('shape-changes.json',changes)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='BEACH_STONES_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),protected_objects_exact=len(before),stones=1855,stone_transforms_exact=True,stone_vertices_contact_checked=checked,meshes=changes,clean=not bpy.data.is_dirty,native_visual_acceptance=False);write('source-manifest.json',r);return r

def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty and sha(target)==manifest['sha256'];exports=[]
 try:
  for variant in range(4):
   name='SM_BeachStone01_'+str(variant);path=H/(name+'.fbx');assert not path.exists();mesh=bpy.data.meshes['BeachStone01_'+str(variant)].copy();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
   coords=np.array([v.co[:] for v in mesh.vertices],np.float32);mesh.calc_loop_triangles();tri=np.array([t.vertices[:] for t in mesh.loop_triangles],np.int32);normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
   mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   pts=coords*np.array([100,-100,100],np.float32);expected=dict(vertices_cm=pts.tolist(),triangles=tri.tolist(),bounds_cm=[pts.min(0).tolist(),pts.max(0).tolist()],corner_normals=(normals*np.array([1,-1,1])).tolist());write(name+'-expected.json',expected)
   exports.append(dict(variant=str(variant),mesh=name,fbx=str(path),fbx_sha256=sha(path),vertices=len(coords),triangles=len(tri),bounds_cm=expected['bounds_cm'],expected_sha256=sha(H/(name+'-expected.json'))));bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==json.loads(gzip.decompress((H/'protected-source-before.json.gz').read_bytes())) and not bpy.data.is_dirty and sha(target)==manifest['sha256']
 r=dict(result='BEACH_STONES_EXPORTED',source_sha256=manifest['sha256'],meshes=exports);write('export-manifest.json',r);return r
