"""Weathered fracture geometry for dry beach pebbles. Official Blender MCP only."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,gzip,runpy,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
P=H.with_name('shore-contact-v002')/'DriftwoodCove_BeachStones01.blend'
BASE='2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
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
  rows.append(dict(mesh=name,vertices=len(v),triangles=len(tri),bounds=[v.min(0).tolist(),v.max(0).tolist()],users=sum(o.data==m for o in objects)))
 poses={o.name:dict(mesh=o.data.name,matrix=[list(r) for r in o.matrix_world]) for o in objects};write('beach-before.json',poses);(H/'protected-source-before.json.gz').write_bytes(gzip.compress(json.dumps(protected()).encode(),mtime=0))
 r=dict(result='CURRENT_BEACH_STONES_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),meshes=rows,clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r

def close():
 assert not bpy.data.is_dirty
 r=dict(result='BEACH_LIMESTONE_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty and sha(target)==manifest['sha256'];exports=[]
 try:
  for variant in range(4):
   name='SM_BeachLimestone01_'+str(variant);path=H/(name+'.fbx');assert not path.exists();mesh=bpy.data.meshes['BeachLimestone01_'+str(variant)].copy();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
   coords=np.array([v.co[:] for v in mesh.vertices],np.float32);mesh.calc_loop_triangles();tri=np.array([t.vertices[:] for t in mesh.loop_triangles],np.int32);normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
   mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   pts=coords*np.array([100,-100,100],np.float32);expected=dict(vertices_cm=pts.tolist(),triangles=tri.tolist(),bounds_cm=[pts.min(0).tolist(),pts.max(0).tolist()],corner_normals=(normals*np.array([1,-1,1])).tolist());write(name+'-expected.json',expected)
   exports.append(dict(variant=str(variant),mesh=name,fbx=str(path),fbx_sha256=sha(path),vertices=len(coords),triangles=len(tri),bounds_cm=expected['bounds_cm'],expected_sha256=sha(H/(name+'-expected.json'))));bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==json.loads(gzip.decompress((H/'protected-source-before.json.gz').read_bytes())) and not bpy.data.is_dirty and sha(target)==manifest['sha256']
 r=dict(result='BEACH_STONES_EXPORTED',source_sha256=manifest['sha256'],meshes=exports);write('export-manifest.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 target=H/'DriftwoodCove_BeachLimestone01.blend';assert not target.exists()
 before=json.loads(gzip.decompress((H/'protected-source-before.json.gz').read_bytes()));assert protected()==before
 poses=json.loads((H/'beach-before.json').read_text());meshes={};changes=[]
 # Retain one water-worn pebble; varied exposed fractures on the other three.
 cuts=[[],[((.35,-.16,1.0),.87)], [((.95,.18,.85),.83),((-.2,-.7,1.0),.91)], [((-.65,.25,1.0),.84),((.22,.8,.7),.89),((.8,-.35,1.0),.94)]]
 for variant in range(4):
  old=bpy.data.meshes['BeachStone01_'+str(variant)];m=old.copy();m.name='BeachLimestone01_'+str(variant);original=np.array([v.co[:] for v in m.vertices]);bm=bmesh.new();bm.from_mesh(m);cut_records=[]
  for normal,quantile in cuts[variant]:
   n=Vector(normal).normalized();values=[v.co.dot(n) for v in bm.verts];offset=float(np.quantile(values,quantile));bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=n*offset,plane_no=n,clear_outer=True,clear_inner=False)
   boundary=[e for e in bm.edges if e.is_boundary];assert boundary
   filled=bmesh.ops.holes_fill(bm,edges=boundary,sides=0)['faces'];assert filled
   for face in filled:face.smooth=False
   bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
   # Small abrasion band softens each newly fractured rim without rounding the whole pebble.
   bevel=bmesh.ops.bevel(bm,geom=boundary,offset=.0014,segments=2,affect='EDGES',clamp_overlap=True)
   for face in bevel['faces']:face.smooth=True
   cut_records.append(dict(normal=list(n),offset_m=offset,quantile=quantile,abrasion_width_m=.0014))
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0
  bm.to_mesh(m);bm.free();m.update();v=np.array([x.co[:] for x in m.vertices]);lo,hi=original[:,2].min(),original[:,2].max()
  # Keep the exact original vertical support envelope, anchoring its untouched underside.
  if cuts[variant]:v[:,2]=lo+(v[:,2]-v[:,2].min())*(hi-lo)/(v[:,2].max()-v[:,2].min());m.vertices.foreach_set('co',v.astype(np.float32).ravel());m.update()
  m.calc_loop_triangles();tri=np.array([t.vertices[:] for t in m.loop_triangles]);a,b,c=(v[tri[:,i]] for i in range(3));areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5;assert min(areas)>1e-12 and len(tri)<1300
  assert np.all(v.min(0)[:2]>=original.min(0)[:2]-1e-6) and np.all(v.max(0)[:2]<=original.max(0)[:2]+1e-6)
  meshes[str(variant)]=m;changes.append(dict(variant=variant,triangles=len(tri),vertices=len(v),planar_faces=sum(not f.use_smooth for f in m.polygons),cuts=cut_records,minimum_triangle_area_m2=float(min(areas)),bounds=[v.min(0).tolist(),v.max(0).tolist()]))
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());contacts=[]
 for name,pose in poses.items():
  o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'];variant=pose['mesh'][-1];m=meshes[variant];points=[o.matrix_world@v.co for v in m.vertices];signed=[];top=5.0 # Same full-height source contact probe as the retained BeachStones01 authoring.
  for point in points:
   hit,n,face,dist=bv.ray_cast(Vector((point.x,point.y,top)),Vector((0,0,-1)),12);assert hit is not None,name;signed.append(point.z-hit.z)
  assert min(signed)<0 and max(signed)>.001,(name,min(signed),max(signed));contacts.append(dict(name=name,variant=variant,range_m=[min(signed),max(signed)]))
 for name,pose in poses.items():bpy.data.objects[name].data=meshes[pose['mesh'][-1]]
 def check():
  assert protected()==before
  for name,pose in poses.items():
   o=bpy.data.objects[name];assert [list(r) for r in o.matrix_world]==pose['matrix'] and o.data.name=='BeachLimestone01_'+pose['mesh'][-1]
 check();write('contacts.json',contacts);write('shape-changes.json',changes)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='BEACH_LIMESTONE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),protected_objects_exact=len(before),stones=1855,stone_transforms_exact=True,contacts_checked=len(contacts),meshes=changes,clean=not bpy.data.is_dirty,native_visual_acceptance=False,scope='Prototype source derivative only; current tree/tuft/terrain native authorities remain separate. No master-wide reimport.');write('source-manifest.json',r);return r
def diagnose_contact():
 name='Island02_BeachScatter_00044';o=bpy.data.objects[name];terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rows=[]
 for mesh in (o.data,bpy.data.meshes['BeachLimestone01_'+o.data.name[-1]]):
  points=[o.matrix_world@v.co for v in mesh.vertices];top=max(p.z for p in points);miss=[]
  for i,p in enumerate(points):
   if bv.ray_cast(Vector((p.x,p.y,top+.02)),Vector((0,0,-1)),12)[0] is None:
    hits={str(z):None if (v:=bv.ray_cast(Vector((p.x,p.y,z)),Vector((0,0,-1)),12)[0]) is None else list(v) for z in (5,top+.2,top+1)}
    miss.append(dict(index=i,point=list(p),hits=hits))
  rows.append(dict(mesh=mesh.name,top=top,missing=len(miss),examples=miss[:3]))
 r=dict(result='CONTACT_RAY_DIAGNOSIS',object=name,terrain_matrix=[list(r) for r in terrain.matrix_world],stones=rows,source=bpy.data.filepath,dirty=bpy.data.is_dirty);write('contact-ray-diagnosis.json',r);return r

def author_retry():
 assert not (H/'DriftwoodCove_BeachLimestone01.blend').exists()
 assert sha(P)==BASE and Path(bpy.data.filepath).resolve()==P.resolve()
 assert protected()==json.loads(gzip.decompress((H/'protected-source-before.json.gz').read_bytes()))
 for name,pose in json.loads((H/'beach-before.json').read_text()).items():
  o=bpy.data.objects[name];assert o.data.name==pose['mesh'] and [list(r) for r in o.matrix_world]==pose['matrix']
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 return author()
def inspect_scan():
 return runpy.run_path(str(H/'source-scan.py'))['inspect']()
def author_scan():
 return runpy.run_path(str(H/'source-scan.py'))['author']()
def export_scan():
 return runpy.run_path(str(H/'source-scan.py'))['export']()
def close_scan():
 return runpy.run_path(str(H/'source-scan.py'))['close']()
def inspect_bake():
 return runpy.run_path(str(H/'contact-bake.py'))['inspect']()
def bake_scanned():
 return runpy.run_path(str(H/'contact-bake.py'))['bake']()
def close_bake():
 return runpy.run_path(str(H/'contact-bake.py'))['close']()
def diagnose_bake_poses():
 return runpy.run_path(str(H/'contact-bake.py'))['diagnose_bake_poses']()

def inspect_bake_again():
 return runpy.run_path(str(H/'contact-bake.py'))['inspect']()
