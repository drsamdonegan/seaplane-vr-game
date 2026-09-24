"""Versioned shallow-corner derivative through Blender MCP; original master stays untouched."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');P=S/'DriftwoodCove_ShorelineForm01.blend';BASE='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data
 assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(S/'native-expectations.npz')
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles'])
 r=dict(result='SHALLOW_CORNER_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,vertices=len(v),triangles=len(f),attributes=[dict(name=x.name,type=x.data_type,domain=x.domain,count=len(x.data)) for x in m.attributes],uvs=[x.name for x in m.uv_layers],colors=[dict(name=x.name,type=x.data_type,domain=x.domain) for x in m.color_attributes],materials=[x.name for x in m.materials],objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty,scope='Original main terrain source inspected before local derivative authoring')
 write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='SHALLOW_CORNER_SOURCE_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def author():
 target=H/'DriftwoodCove_ShallowCorner02.blend';assert not target.exists();assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 proof=json.loads((H/'proposal-closed.json').read_text());assert sha(H/'proposal-closed.npz')==proof['proposal_sha256'];assert proof['central_abs_x_11m_exact'];topology=json.loads((H/'topology-proof.json').read_text());assert topology['result']=='REFINEMENT_TOPOLOGY_AND_DRY_SURFACE_PASS' and topology['proposal_sha256']==proof['proposal_sha256'];q=np.load(H/'proposal-closed.npz')
 old=bpy.data.objects['SM_Island02_Continuous69'].data;ov=arr(old.vertices,'co',3);of=arr(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3);om=arr(old.polygons,'material_index',dtype=np.int32);oldnormal=arr(old.corner_normals,'vector',3).reshape(-1,3,3);raw=arr(old.attributes['custom_normal'].data,'vector',3).reshape(-1,3,3)
 v=q['vertices'];before=q['before'];f=q['faces'];parents=q['parent'];refined=q['refined_faces'];bary=q['barycentric'];changed=q['affected_faces'];assert np.array_equal(before[:len(ov)],ov)
 assert np.array_equal(v[before[:,2]>=-.8],before[before[:,2]>=-.8]);assert np.array_equal(v[np.abs(before[:,0])<=11],before[np.abs(before[:,0])<=11])
 a=before[f[changed]].astype(float);b=v[f[changed]].astype(float);n0=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n1=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);areas=np.linalg.norm(n0,axis=1);assert np.all(areas>1e-12);assert np.all(np.sum(n0*n1,axis=1)>0),'Float32 face reversal'
 n0/=areas[:,None];n1/=np.linalg.norm(n1,axis=1)[:,None];cos=np.clip(np.sum(n0*n1,axis=1),-1,1);axis=np.cross(n0,n1)
 desired=raw[parents].copy();desired[refined]=np.einsum('ijk,ikl->ijl',bary,oldnormal[parents[refined]]).astype(np.float32);lens=np.linalg.norm(desired[refined],axis=2);desired[refined]/=lens[:,:,None]
 cn=desired[changed].astype(float);k=axis[:,None,:];rot=cn+np.cross(k,cn)+np.cross(k,np.cross(k,cn))/(1+cos[:,None,None]);rot/=np.linalg.norm(rot,axis=2)[:,:,None];desired[changed]=rot.astype(np.float32)
 uvs={}
 for layer in old.uv_layers:
  base=arr(layer.data,'uv',2).reshape(-1,3,2);values=base[parents].copy();values[refined]=np.einsum('ijk,ikl->ijl',bary,base[parents[refined]]).astype(np.float32);uvs[layer.name]=values
 colors={}
 for layer in old.color_attributes:
  assert layer.domain=='POINT' and layer.data_type=='FLOAT_COLOR';base=arr(layer.data,'color',4);values=np.zeros((len(v),4),np.float32);values[:len(ov)]=base;derived=np.einsum('ijk,ikl->ijl',bary,base[of[parents[refined]]]).astype(np.float32);newmask=f[refined]>=len(ov);values[f[refined][newmask]]=derived[newmask];assert len(np.unique(f[refined][newmask]))==len(v)-len(ov);colors[layer.name]=values
 name='SM_Island02_ShallowCorner02';mesh=bpy.data.meshes.new(name);mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel());mesh.loops.add(len(f)*3);mesh.loops.foreach_set('vertex_index',f.ravel());mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);mesh.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));mesh.update(calc_edges=True)
 for material in old.materials:mesh.materials.append(material)
 mesh.polygons.foreach_set('material_index',om[parents]);mesh.polygons.foreach_set('use_smooth',arr(old.polygons,'use_smooth',dtype=bool)[parents])
 for name,values in uvs.items():mesh.uv_layers.new(name=name).data.foreach_set('uv',values.ravel())
 for name,values in colors.items():mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',values.ravel())
 # Preserve the original full-float normal representation. The legacy setter
 # creates INT16_2D storage and cannot retain these original FLOAT_VECTOR bytes.
 mesh.attributes.new(name='custom_normal',type='FLOAT_VECTOR',domain='CORNER').data.foreach_set('vector',desired.ravel());mesh.update()
 actual=arr(mesh.corner_normals,'vector',3).reshape(-1,3,3);unaffected=np.ones(len(f),bool);unaffected[changed]=False;unaffected[refined]=False;normal_error=float(np.max(np.abs(actual[unaffected]-oldnormal[parents[unaffected]])));assert normal_error<1e-6,normal_error
 scene=bpy.data.scenes.new('ShallowCorner02');obj=bpy.data.objects.new('SM_Island02_ShallowCorner02',mesh);scene.collection.objects.link(obj);bpy.context.window.scene=scene
 for other in list(bpy.data.scenes):
  if other!=scene:bpy.data.scenes.remove(other)
 for other in list(bpy.data.objects):
  if other!=obj:bpy.data.objects.remove(other,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 m=bpy.data.objects['SM_Island02_ShallowCorner02'].data;assert np.array_equal(arr(m.vertices,'co',3),v);assert np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f);assert np.array_equal(arr(m.polygons,'material_index',dtype=np.int32),om[parents]);assert np.array_equal(arr(m.corner_normals,'vector',3).reshape(-1,3,3),actual)
 assert all(np.array_equal(arr(m.uv_layers[name].data,'uv',2).reshape(-1,3,2),values) for name,values in uvs.items());assert all(np.array_equal(arr(m.color_attributes[name].data,'color',4),values) for name,values in colors.items());assert sha(P)==BASE
 r=dict(result='SHALLOW_CORNER_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_source_sha256=BASE,vertices=len(v),triangles=len(f),refined_faces=len(refined),deformed_faces=len(changed),unaffected_corner_normal_error=normal_error,maximum_face_rotation_degrees=float(np.degrees(np.arccos(cos)).max()),source_clean=not bpy.data.is_dirty,dry_geometry_and_central_22m_corridor_unchanged=True,uv_and_point_colors_barycentric=True,source_scope='Standalone derivative of the main terrain mesh. Original 8509-object source and all production assets untouched.',native_visual_accepted=False,whole_goal_accepted=False);write('source-manifest.json',r);return r
