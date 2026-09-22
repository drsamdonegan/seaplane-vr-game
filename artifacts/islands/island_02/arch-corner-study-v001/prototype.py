"""Coarse matched shape controls, authored only through the owned Blender MCP session."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];write=S['write'];sha=S['sha']
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def author():
 assert Path(bpy.data.filepath).resolve()==S['P'].resolve() and not bpy.data.is_dirty
 target=H/'ArchCornerStudy01.blend';assert not target.exists();old=bpy.data.objects['SM_Island02_Continuous69'].data;v=arr(old.vertices,'co',3);f=arr(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3);uv=arr(old.uv_layers.active.data,'uv',2).reshape(-1,3,2);mat=arr(old.polygons,'material_index',dtype=np.int32);tri=v[f]*[1,-1,1];lo=tri.min(1);hi=tri.max(1)
 mask=(lo[:,0]<65)&(hi[:,0]>-65)&(lo[:,1]<150)&(hi[:,1]>10)&(lo[:,2]<75)&(hi[:,2]>-25);ids=np.flatnonzero(mask);used=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[used]=np.arange(len(used));faces=remap[f[ids]]
 mesh=bpy.data.meshes.new('CornerStudyControl');mesh.from_pydata(v[used].tolist(),[],faces.tolist());mesh.update()
 for material in old.materials:mesh.materials.append(material)
 mesh.polygons.foreach_set('material_index',mat[ids]);mesh.polygons.foreach_set('use_smooth',np.ones(len(ids),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[ids].ravel())
 for layer in old.color_attributes:
  assert layer.domain=='POINT' and layer.data_type=='FLOAT_COLOR';colors=arr(layer.data,'color',4)[used];mesh.color_attributes.new(name=layer.name,type=layer.data_type,domain=layer.domain).data.foreach_set('color',colors.ravel())
 scene=bpy.data.scenes.new('ArchCornerStudy01');control=bpy.data.objects.new('SM_ArchCorner_Control01',mesh);scene.collection.objects.link(control);bpy.context.window.scene=scene;bpy.context.view_layer.objects.active=control;control.select_set(True)
 mod=control.modifiers.new('Coarse shape study only','DECIMATE');mod.ratio=min(1,10000/len(ids));mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 bm=bmesh.new();bm.from_mesh(control.data);history=[]
 for iteration in range(6):
  selected=[]
  for e in bm.edges:
   a,b=[v.co for v in e.verts]
   if max(a.z,b.z)<-18 or min(a.z,b.z)>4 or max(-a.y,-b.y)<72 or min(-a.y,-b.y)>115:continue
   if max(a.x,b.x)<-30 or min(a.x,b.x)>30:continue
   if e.calc_length()>2:selected.append(e)
  if not selected:break
  bmesh.ops.subdivide_edges(bm,edges=selected,cuts=1,use_grid_fill=True);history.append(dict(iteration=iteration,split_edges=len(selected),faces=len(bm.faces)))
  assert len(bm.faces)<80000,'Keep this prototype low complexity'
 bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(control.data);bm.free();control.data.update()
 before=arr(control.data.vertices,'co',3).astype(float)*[1,-1,1];faces=arr(control.data.loops,'vertex_index',dtype=np.int32).reshape(-1,3)
 candidate=control.copy();candidate.data=control.data.copy();candidate.name='SM_ArchCorner_Eroded01';scene.collection.objects.link(candidate)
 x,y,z=before.T;side=np.where(x<0,-1.,1.);height=(1-smooth((z-.2)/3.3))*smooth((z+17)/5);radius=8*(.92+.08*np.cos(z*.6+side*.7))*height;xc=13.8;yc=93.6+np.clip(-z*.9,0,9.8);cx=xc+radius;cy=yc-radius;dx=np.abs(x)-cx;dy=y-cy;distance=np.hypot(dx,dy)
 active=(radius>.001)&(dx<0)&(dy>0)&(np.abs(x)>11.05)&(np.abs(x)<32)&(y>72)&(y<115)&(distance>radius)
 # Blend the remote outside of the corner domain so the source sampling crop
 # cannot become a hard deformation boundary. This removes rock, never adds a toe.
 domain=(1-smooth((np.maximum(xc-np.abs(x),0))/1.5))*(1-smooth(np.maximum(y-yc,0)/3))
 reduction=np.maximum(distance-radius,0)*domain;reduction=np.minimum(reduction,4);factor=np.divide(reduction,distance,out=np.zeros_like(distance),where=distance>0);after=before.copy();after[active,0]-=side[active]*dx[active]*factor[active];after[active,1]-=dy[active]*factor[active]
 displacement=np.linalg.norm(after-before,axis=1);assert np.any(displacement>.5);assert np.all(after[:,2]==before[:,2]);assert np.all(np.abs(after[active,0])>=np.abs(before[active,0]));assert np.all(after[active,1]<=before[active,1]);assert np.array_equal(after[before[:,2]>=3.5],before[before[:,2]>=3.5]);assert np.array_equal(after[np.abs(before[:,0])<=11.05],before[np.abs(before[:,0])<=11.05])
 candidate.data.vertices.foreach_set('co',(after*[1,-1,1]).astype(np.float32).ravel());candidate.data.update();candidate.data.name='CornerStudyEroded'
 for obj in (control,candidate):
  if 'custom_normal' in obj.data.attributes:obj.data.attributes.remove(obj.data.attributes['custom_normal'])
  obj.data.update()
 np.savez_compressed(H/'prototype-arrays.npz',before=before,after=after,faces=faces)
 for other in list(bpy.data.scenes):
  if other!=scene:bpy.data.scenes.remove(other)
 for other in list(bpy.data.objects):
  if other not in (control,candidate):bpy.data.objects.remove(other,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert sha(S['P'])==S['BASE']
 r=dict(result='COARSE_CORNER_CONTROLS_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),original_source_sha256=S['BASE'],original_region_triangles=len(ids),prototype_triangles=len(faces),vertices=len(before),changed_vertices=int(np.count_nonzero(displacement)),max_displacement_m=float(displacement.max()),refinement=history,source_clean=not bpy.data.is_dirty,scope='Cropped/decimated matched diagnostic controls only. Open crop boundaries and approximate context are intentional; no production topology, normals, collision or art acceptance. Local multi-axis corner erosion affects below3.5m including wave-contact strip; central22.1m coordinates preserved. Native visual comparison required before any full-source derivative.');write('prototype-manifest.json',r);return r
def export():
 manifest=json.loads((H/'prototype-manifest.json').read_text());assert Path(bpy.data.filepath).resolve()==Path(manifest['source']).resolve() and not bpy.data.is_dirty;assert sha(Path(manifest['source']))==manifest['sha256'];rows=[]
 for name in ('SM_ArchCorner_Control01','SM_ArchCorner_Eroded01'):
  o=bpy.data.objects[name];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;file=H/(name+'.fbx');assert not file.exists()
  m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32)
  np.savez_compressed(H/(name+'-expectations.npz'),vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,material_indices=mat)
  bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
  rows.append(dict(mesh=name,fbx=str(file),sha256=sha(file),vertices=len(o.data.vertices),triangles=len(o.data.polygons),materials=[m.name for m in o.data.materials]))
 bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False);r=dict(result='COARSE_CORNER_CONTROLS_EXPORTED',source_sha256=manifest['sha256'],meshes=rows,source_clean=not bpy.data.is_dirty);write('export-manifest.json',r);return r
