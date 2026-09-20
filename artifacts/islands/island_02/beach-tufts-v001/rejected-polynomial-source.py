"""Beach-only prototype derivatives through the official Blender MCP addon."""
from pathlib import Path
import json,hashlib,os
import bpy,numpy as np
H=Path(__file__).parent;R=H.parents[3];P=R/'artifacts/environment/groundcover-v1/ShoreGrass.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def groups(mesh):
 parent=list(range(len(mesh.vertices)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for e in mesh.edges:
  a,b=[root(i) for i in e.vertices];parent[max(a,b)]=min(a,b)
 rows={}
 for i in range(len(parent)):rows.setdefault(root(i),[]).append(i)
 return list(rows.values())
def inspect():
 assert not (H/'source-inspection.json').exists()
 manifest=json.loads((P.parent/'manifest.json').read_text());assert sha(P)==manifest['files']['ShoreGrass.blend']
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);rows=[]
 for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
  assert o.type=='MESH';m=o.data;m.calc_loop_triangles();v=np.array([x.co[:] for x in m.vertices]);g=groups(m);uv=np.array([x.uv[:] for x in m.uv_layers.active.data]);tri=np.array([t.vertices[:] for t in m.loop_triangles]);normals=np.array([n.vector[:] for n in m.corner_normals]);np.savez_compressed(H/(o.name+'-before.npz'),vertices=v,uv=uv,triangles=tri,normals=normals)
  rows.append(dict(name=o.name,mesh=m.name,vertices=len(v),triangles=len(tri),blades=len(g),bounds=[v.min(0).tolist(),v.max(0).tolist()],object_matrix=[list(x) for x in o.matrix_world],materials=[x.name for x in m.materials],blade_bounds=[dict(indices=idx,bounds=[v[idx].min(0).tolist(),v[idx].max(0).tolist()]) for idx in g]))
 r=dict(result='BEACH_TUFT_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=sha(P),objects=rows,clean=not bpy.data.is_dirty);write('source-inspection.json',r)
 return dict(result=r['result'],pid=os.getpid(),objects=len(rows),lod0=[dict(name=x['name'],triangles=x['triangles'],blades=x['blades'],bounds=x['bounds']) for x in rows if '_LOD' not in x['name']])
def close():
 assert not bpy.data.is_dirty
 r=dict(result='BEACH_TUFT_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def author():
 proof=json.loads((H/'source-inspection.json').read_text());cfg=json.loads((H/'config.json').read_text());assert sha(P)==proof['sha256'] and Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 target=H/'BeachTufts01.blend';assert not target.exists();rows=[]
 # One deformation per original vertex, reused exactly in all four whole-blade LODs.
 changes={}
 for variant in 'ABCDE':
  o=bpy.data.objects['SM_ShoreGrass_'+variant];m=o.data;v=np.array([x.co[:] for x in m.vertices]);uv=np.zeros((len(v),2))
  for loop in m.loops:uv[loop.vertex_index]=m.uv_layers.active.data[loop.index].uv[:]
  result=v.copy();widths=[]
  for indices in groups(m):
   idx=np.array(indices);p=v[idx];tuv=uv[idx]-uv[idx].mean(0);_,_,axes=np.linalg.svd(tuv,full_matrices=False);t=tuv@axes[0];t=(t-t.min())/max(np.ptp(t),1e-12);degree=min(cfg['centreline_polynomial_degree'],len(idx)//2-1);basis=np.polynomial.legendre.legvander(t*2-1,degree);centre=basis@np.linalg.lstsq(basis,p[:,:2],rcond=None)[0];residual=p[:,:2]-centre
   z=(p[:,2]-p[:,2].min())/max(np.ptp(p[:,2]),1e-12);root=np.clip((p[:,2]-p[:,2].min())/cfg['root_pin_height_m'],0,1);tip=np.clip((1-z)/cfg['tip_fade_fraction'],0,1);weight=(root*root*(3-2*root))*(tip*tip*(3-2*tip));result[idx,:2]+=residual*((cfg['width_gain']-1)*weight[:,None]);widths.extend(np.linalg.norm(result[idx]-p,axis=1))
  assert np.array_equal(result[:,2],v[:,2]);m.calc_loop_triangles();tri=np.array([t.vertices[:] for t in m.loop_triangles]);na=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]);nb=np.cross(result[tri[:,1]]-result[tri[:,0]],result[tri[:,2]]-result[tri[:,0]]);dots=np.sum(na*nb,axis=1);assert np.all(dots>0),(variant,int((dots<=0).sum()))
  changes[variant]={tuple(p):q for p,q in zip(v,result)};rows.append(dict(variant=variant,blades=len(groups(m)),vertices=len(v),triangles=len(tri),maximum_vertex_shift_m=max(widths),z_exact=True,no_flipped_faces=True))
 objects=[]
 for old in list(bpy.context.scene.objects):
  name=old.name;variant=name[len('SM_ShoreGrass_')];m=old.data.copy();m.name=name.replace('ShoreGrass','BeachTuft01');verts=np.array([v.co[:] for v in m.vertices]);new=np.array([changes[variant][tuple(v)] for v in verts]);m.vertices.foreach_set('co',new.astype(np.float32).ravel());m.update()
  # Recalculate normals on the widened geometry rather than retaining old surface normals.
  m.normals_split_custom_set([tuple(n.vector) for n in m.corner_normals]) if False else None
  if m.has_custom_normals:
   import bmesh
   bm=bmesh.new();bm.from_mesh(m);layer=bm.loops.layers.float_vector.get('custom_normal')
   bm.free()
  # Empty custom normals select the smooth geometric normal; FBX exports these explicitly.
  m.normals_split_custom_set([(0,0,0)]*len(m.loops));m.update()
  old.data=m;old.name=m.name;objects.append(old)
 for oldrow in proof['objects']:
  obj=bpy.data.objects[oldrow['name'].replace('ShoreGrass','BeachTuft01')];d=np.load(H/(oldrow['name']+'-before.npz'));m=obj.data;m.calc_loop_triangles();assert np.array_equal(np.array([t.vertices[:] for t in m.loop_triangles]),d['triangles']);assert np.array_equal(np.array([u.uv[:] for u in m.uv_layers.active.data]),d['uv']);assert np.array_equal(np.array([v.co.z for v in m.vertices]),d['vertices'][:,2]);assert [list(x) for x in obj.matrix_world]==oldrow['object_matrix']
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(P)==proof['sha256'];r=dict(result='BEACH_TUFT_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),original_source_sha256=proof['sha256'],objects=20,variants=rows,all_lod_topology_uv_and_z_exact=True,config=cfg,clean=True);write('source-manifest.json',r);return r

def export():
 proof=json.loads((H/'source-manifest.json').read_text());target=Path(proof['source']);assert Path(bpy.data.filepath).resolve()==target.resolve() and sha(target)==proof['sha256'] and not bpy.data.is_dirty;rows=[]
 try:
  for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
   name=obj.name;path=H/(name+'.fbx');assert not path.exists();m=obj.data;coords=np.array([v.co[:] for v in m.vertices]);m.calc_loop_triangles();tri=np.array([t.vertices[:] for t in m.loop_triangles]);loops=np.array([t.loops[:] for t in m.loop_triangles]);uv=np.array([u.uv[:] for u in m.uv_layers.active.data]);norm=np.array([n.vector[:] for n in m.corner_normals]);expected=dict(vertices_cm=(coords*[100,-100,100]).tolist(),triangles=tri.tolist(),corner_normals=(norm[loops].reshape(-1,3)*[1,-1,1]).tolist(),corner_uv=uv[loops].reshape(-1,2).tolist());write(name+'-expected.json',expected)
   m.vertices.foreach_set('co',(coords*100).astype(np.float32).ravel());m.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   m.vertices.foreach_set('co',coords.astype(np.float32).ravel());m.update();rows.append(dict(name=name,variant=name[len('SM_BeachTuft01_')],lod=int(name[-1]) if '_LOD' in name else 0,triangles=len(tri),fbx=str(path),fbx_sha256=sha(path),expected_sha256=sha(H/(name+'-expected.json'))))
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(target)==proof['sha256'];r=dict(result='BEACH_TUFT_SOURCE_EXPORTED',source_sha256=proof['sha256'],meshes=rows);write('export-manifest.json',r);return dict(result=r['result'],meshes=len(rows))
