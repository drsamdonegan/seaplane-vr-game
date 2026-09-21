"""Separate scanned beach-stone prototype source; never reimport the old full master."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,os,math,runpy
from mathutils import Vector,Euler,Matrix
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3];MASTER=H.with_name('shore-contact-v002')/'DriftwoodCove_BeachStones01.blend';SCAN=R/'artifacts/environment/shore-rocks-v1/SM_ShoreBoulder_01.blend';TARGET=H/'BeachLimestone02.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
def inspect():
 manifest=read(SCAN.parent/'manifest.json');row=next(a for a in manifest['assets'] if a['name']=='SM_ShoreBoulder_01')
 bpy.ops.wm.open_mainfile(filepath=str(SCAN),use_scripts=False,load_ui=False);rows=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  o.data.calc_loop_triangles();v=np.array([x.co[:] for x in o.data.vertices]);rows.append(dict(name=o.name,mesh=o.data.name,triangles=len(o.data.loop_triangles),bounds=[v.min(0).tolist(),v.max(0).tolist()],modifiers=[m.type for m in o.modifiers],matrix=[list(r) for r in o.matrix_world]))
 r=dict(result='RETAINED_SCANNED_BOULDER_INSPECTED',pid=os.getpid(),file=str(SCAN),sha256=sha(SCAN),original_provenance=row['source_sha256'],objects=rows,source_license='CC0-1.0, existing boulder_01 provenance');write('scan-inspection.json',r);return r
def author():
 assert not TARGET.exists();inspection=read(H/'scan-inspection.json');assert sha(SCAN)==inspection['sha256'];assert sha(MASTER)=='2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192'
 bpy.ops.wm.open_mainfile(filepath=str(MASTER),use_scripts=False,load_ui=False)
 helper=runpy.run_path(str(H/'source.py'));before=helper['protected']();poses=read(H/'beach-before.json')
 with bpy.data.libraries.load(str(SCAN),link=False) as (a,b):b.meshes=['SM_ShoreBoulder_01_LOD3']
 scan=b.meshes[0];scan.calc_loop_triangles();sv=np.array([v.co[:] for v in scan.vertices]);st=[list(t.vertices) for t in scan.loop_triangles];center=(sv.min(0)+sv.max(0))*.5
 scene=bpy.data.scenes.new('BeachLimestone02');meshes={};rows=[]
 for variant,angles in enumerate(((0,0,0),(13,-9,27),(-17,21,119),(22,14,247))):
  original=bpy.data.meshes['BeachStone01_'+str(variant)];original.calc_loop_triangles();ov=np.array([v.co[:] for v in original.vertices]);lo,hi=ov.min(0),ov.max(0)
  if variant==0:v=ov.copy();tri=[list(t.vertices) for t in original.loop_triangles]
  else:
   rot=np.array(Euler(tuple(math.radians(a) for a in angles),'XYZ').to_matrix());v=(sv-center)@rot.T;v=(v-v.min(0))/(v.max(0)-v.min(0))*(hi-lo)+lo;tri=st
  mesh=bpy.data.meshes.new('BeachLimestone02_'+str(variant));mesh.from_pydata(v.tolist(),[],tri)
  for face in mesh.polygons:face.use_smooth=True
  mesh.update();mesh.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(mesh);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.free()
  obj=bpy.data.objects.new('SM_BeachLimestone02_'+str(variant),mesh);scene.collection.objects.link(obj);meshes[str(variant)]=mesh;rows.append(dict(variant=str(variant),mesh=mesh.name,vertices=len(v),triangles=len(tri),rotation_degrees=angles,bounds=[v.min(0).tolist(),v.max(0).tolist()],source='BeachStone01_0' if variant==0 else 'SM_ShoreBoulder_01_LOD3'))
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());contacts=[]
 for name,pose in poses.items():
  o=bpy.data.objects[name];assert o.data.name==pose['mesh'] and [list(r) for r in o.matrix_world]==pose['matrix'];mesh=meshes[pose['mesh'][-1]];signed=[]
  for vertex in mesh.vertices:
   p=o.matrix_world@vertex.co;hit,n,face,dist=bv.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)),12);assert hit is not None,name;signed.append(p.z-hit.z)
  assert min(signed)<0 and max(signed)>.001,(name,min(signed),max(signed));contacts.append(dict(name=name,variant=pose['mesh'][-1],range_m=[min(signed),max(signed)]))
 assert helper['protected']()==before
 write('contacts02.json',contacts);write('shape-changes02.json',rows)
 bpy.data.libraries.write(str(TARGET),{scene},path_remap='ABSOLUTE',fake_user=True,compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);assert len(bpy.data.objects)==4 and len(bpy.context.scene.objects)==4
 for row in rows:
  m=bpy.data.meshes[row['mesh']];m.calc_loop_triangles();assert len(m.loop_triangles)==row['triangles']
 r=dict(result='SCANNED_BEACH_PROTOTYPES_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),reference_master=str(MASTER),reference_master_sha256=sha(MASTER),scan=str(SCAN),scan_sha256=sha(SCAN),placement_reference='beach-before.json',placement_sha256=sha(H/'beach-before.json'),objects=4,poses_exact=1855,source_contacts_checked=1855,protected_original_objects=6654,meshes=rows,scope='Supplementary4prototype source. Original master/tree/tuft/terrain and1855poses unchanged. Native placement is a mesh-reference override only.',native_visual_acceptance=False);write('source02-manifest.json',r);return r

def export():
 manifest=read(H/'source02-manifest.json');assert Path(bpy.data.filepath).resolve()==TARGET.resolve() and not bpy.data.is_dirty and sha(TARGET)==manifest['sha256'];exports=[]
 try:
  for variant in range(4):
   o=bpy.data.objects['SM_BeachLimestone02_'+str(variant)];mesh=o.data;coords=np.array([v.co[:] for v in mesh.vertices],np.float32);mesh.calc_loop_triangles();tri=np.array([x.vertices[:] for x in mesh.loop_triangles],np.int32);normals=np.array([mesh.corner_normals[li].vector[:] for t in mesh.loop_triangles for li in t.loops],np.float32);path=H/(o.name+'.fbx');assert not path.exists()
   mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   pts=coords*np.array([100,-100,100],np.float32);expected=dict(vertices_cm=pts.tolist(),triangles=tri.tolist(),bounds_cm=[pts.min(0).tolist(),pts.max(0).tolist()],corner_normals=(normals*np.array([1,-1,1])).tolist());write(o.name+'-expected.json',expected);exports.append(dict(variant=str(variant),mesh=o.name,fbx=str(path),fbx_sha256=sha(path),vertices=len(coords),triangles=len(tri),bounds_cm=expected['bounds_cm'],expected_sha256=sha(H/(o.name+'-expected.json'))))
 finally:bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 r=dict(result='SCANNED_BEACH_PROTOTYPES_EXPORTED',source_sha256=manifest['sha256'],meshes=exports);write('export02-manifest.json',r);return r

def close():
 assert not bpy.data.is_dirty
 r=dict(result='SCANNED_BEACH_PROTOTYPES_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('source02-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
