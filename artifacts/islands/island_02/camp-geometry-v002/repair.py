"""Correct outward winding of bedroll body/caps; retain spiral ridges and straps."""
from pathlib import Path
import bpy,bmesh,json,hashlib,os,numpy as np
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/camp-geometry-v002')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def components(mesh):
 adjacency=[[] for _ in mesh.vertices]
 for e in mesh.edges:
  a,b=e.vertices;adjacency[a].append(b);adjacency[b].append(a)
 seen=set();rows=[]
 for i in range(len(adjacency)):
  if i in seen:continue
  stack=[i];seen.add(i);group=[]
  while stack:
   j=stack.pop();group.append(j)
   for k in adjacency[j]:
    if k not in seen:seen.add(k);stack.append(k)
  rows.append(group)
 return rows
def inspect():
 m=json.loads((H/'source-manifest-02.json').read_text());assert sha(m['source'])==m['source_sha256'];bpy.ops.wm.open_mainfile(filepath=m['source'],use_scripts=False,load_ui=False);o=bpy.data.objects['Island02_Camp_SM_CoveCamp_Bedroll02'];groups=components(o.data);result=dict(result='BEDROLL02_WINDING_INSPECTED',pid=os.getpid(),source_sha256=m['source_sha256'],components=[dict(vertices=len(g),roles=sorted({p.material_index for p in o.data.polygons if p.vertices[0] in set(g)})) for g in groups]);(H/'bedroll-winding-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result
def repair():
 m=json.loads((H/'source-manifest-02.json').read_text());assert Path(bpy.data.filepath).resolve()==Path(m['source']).resolve();assert json.loads((H/'bedroll-winding-inspection.json').read_text())['pid']==os.getpid();o=bpy.data.objects['Island02_Camp_SM_CoveCamp_Bedroll02'];groups=components(o.data);selected=[g for g in groups if len(g) in (2112,65)];assert sorted(len(g) for g in selected)==[65,65,2112];ids={v for g in selected for v in g};oldcoords=np.array([v.co[:] for v in o.data.vertices],np.float32);bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.verts.index_update();changed=0
 for f in bm.faces:
  if f.verts[0].index in ids:assert f.material_index==0;f.normal_flip();changed+=1
 assert changed==4224;bm.to_mesh(o.data);bm.free();o.data.update();assert np.array_equal(oldcoords,np.array([v.co[:] for v in o.data.vertices],np.float32));name='SM_CoveCamp_Bedroll03';o.name='Island02_Camp_'+name;o.data.name=name;o.data.calc_loop_triangles();tri=np.array([t.vertices[:] for t in o.data.loop_triangles],np.int32);mi=np.array([t.material_index for t in o.data.loop_triangles],np.int32);uv=np.array([[o.data.uv_layers.active.data[i].uv[:] for i in t.loops] for t in o.data.loop_triangles],np.float32);np.savez_compressed(H/(name+'.npz'),vertices_cm=oldcoords*np.array([100,-100,100],np.float32),triangles=tri,material_indices=mi,corner_uv=uv)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;location=o.location.copy();o.location=(0,0,0);o.data.vertices.foreach_set('co',(oldcoords*100).ravel());o.data.update();bpy.context.scene.unit_settings.scale_length=.01;fbx=H/(name+'.fbx');assert not fbx.exists();bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False);o.data.vertices.foreach_set('co',oldcoords.ravel());o.data.update();o.location=location;bpy.context.scene.unit_settings.scale_length=1;source=H/'DriftwoodCove_CampGeometry03.blend';assert not source.exists();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);o=bpy.data.objects['Island02_Camp_'+name];assert np.array_equal(oldcoords,np.array([v.co[:] for v in o.data.vertices],np.float32));o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==10496
 row=dict(fbx=str(fbx),sha256=sha(fbx),triangles=len(tri),vertices=len(oldcoords),material_slots=[mat.name for mat in o.data.materials]);m['exports'].pop('SM_CoveCamp_Bedroll02');m['exports'][name]=row;m.update(source=str(source),source_sha256=sha(source),pid=os.getpid(),result='CAMP03_SOURCE_SAVED_REOPENED_EXPORTED',repair='Reverse only4224body/end-cap faces; vertices, UV attachment, straps and spiral ridges preserved. Tent02 unchanged.');(H/'source-manifest.json').write_text(json.dumps(m,indent=2)+'\n');return m
