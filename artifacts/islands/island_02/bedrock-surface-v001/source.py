"""Connected seabed shape study, authored through owned Blender MCP only."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shore-grade-v001')/'DriftwoodCove_ShoreGrade01.blend';BASE='bbca346d9916202c9fd87ce4a704aac984cd56eab0568c979f3dde7954885127'
def sha(p):
 with Path(p).open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
def terrain():
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);return o,m,v,f,mat
def bed_bvh(v,f,mat):
 t=v[f]*[1,-1,1];lo=t.min(1);hi=t.max(1);ids=np.flatnonzero((lo[:,0]<-20)&(hi[:,0]>-80)&(lo[:,1]<215)&(hi[:,1]>125)&(lo[:,2]<.5)&(hi[:,2]>-25));used=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[used]=np.arange(len(used));bvh=BVHTree.FromPolygons(v[used].tolist(),remap[f[ids]].tolist(),all_triangles=True);return bvh,ids
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);o,m,v,f,mat=terrain();d=np.load(H.with_name('shore-grade-v001')/'native-expectations.npz');assert np.array_equal(v*[100,-100,100],d['vertices_cm']) or np.allclose(v*[100,-100,100],d['vertices_cm'],atol=.001)
 bvh,ids=bed_bvh(v,f,mat);rows=[]
 for x in np.arange(-61,-37,2):
  for y in np.arange(151,196,2):
   hit,n,idx,distance=bvh.ray_cast(Vector((x,-y,.1)),Vector((0,0,-1)),30)
   if hit is not None:rows.append(dict(x=float(x),y=float(y),z=float(hit.z),normal_z=float(n.z),material=int(mat[ids[idx]]),eligible=bool(mat[ids[idx]]==3 and n.z>.65 and hit.z< -3.65)))
 write('survey.json',rows);r=dict(result='CURRENT_BED_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(v),triangles=len(f),survey_points=len(rows),eligible=sum(x['eligible'] for x in rows),eligible_bounds=[min(x[k] for x in rows if x['eligible']) for k in ['x','y','z']]+[max(x[k] for x in rows if x['eligible']) for k in ['x','y','z']],clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='BEDROCK_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 o,m,v,f,mat=terrain();bvh,rayids=bed_bvh(v,f,mat);t=v[f]*[1,-1,1];lo=t.min(1);hi=t.max(1)
 ids=np.flatnonzero((lo[:,0]<-15)&(hi[:,0]>-80)&(lo[:,1]<215)&(hi[:,1]>125)&(lo[:,2]<22)&(hi[:,2]>-25));used=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[used]=np.arange(len(used))
 mesh=bpy.data.meshes.new('SM_Bedrock_Control01');mesh.from_pydata(v[used].tolist(),[],remap[f[ids]].tolist());mesh.update()
 for material in m.materials:mesh.materials.append(material)
 mesh.materials.append(bpy.data.materials.new('Island02_bedrock'))
 mesh.polygons.foreach_set('material_index',mat[ids]);mesh.polygons.foreach_set('use_smooth',np.ones(len(ids),bool))
 for layer in m.uv_layers:mesh.uv_layers.new(name=layer.name).data.foreach_set('uv',arr(layer.data,'uv',2).reshape(-1,3,2)[ids].ravel())
 for layer in m.color_attributes:
  assert layer.domain=='POINT';mesh.color_attributes.new(name=layer.name,type=layer.data_type,domain='POINT').data.foreach_set('color',arr(layer.data,'color',4)[used].ravel())
 scene=bpy.data.scenes.new('BedrockSurfaceStudy01');control=bpy.data.objects.new('SM_Bedrock_Control01',mesh);scene.collection.objects.link(control);bpy.context.window.scene=scene;bpy.context.view_layer.objects.active=control;control.select_set(True)
 mod=control.modifiers.new('Matched coarse context','DECIMATE');mod.ratio=min(1,12000/len(ids));mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);mesh=control.data
 bm=bmesh.new();bm.from_mesh(mesh);history=[]
 for iteration in range(9):
  edges=[]
  for e in bm.edges:
   a,b=[q.co for q in e.verts]
   if not any(p.material_index==3 for p in e.link_faces):continue
   if max(a.x,b.x)<-62 or min(a.x,b.x)>-36 or max(-a.y,-b.y)<148 or min(-a.y,-b.y)>199:continue
   if e.calc_length()>.55:edges.append(e)
  if not edges:break
  bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True);history.append(dict(iteration=iteration,edges=len(edges),faces=len(bm.faces)));assert len(bm.faces)<150000
 bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
 before=arr(mesh.vertices,'co',3).astype(float)*[1,-1,1];faces=arr(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3);materials=arr(mesh.polygons,'material_index',dtype=np.int32);bedverts=np.unique(faces[materials==3]);valid=np.zeros(len(before),bool)
 for j in bedverts:
  x,y,z=before[j]
  if not(-63<x<-36 and 147<y<200):continue
  hit,n,idx,dist=bvh.ray_cast(Vector((x,-y,.1)),Vector((0,0,-1)),30)
  if hit is not None and mat[rayids[idx]]==3 and n.z>.75 and abs(hit.z-z)<1.2:
   before[j,2]=hit.z;valid[j]=True
 # Every boundary and material-interface vertex stays fixed; the prototype is
 # one continuous terrain surface. No individual rock objects are appended.
 edges,count=np.unique(np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1),axis=0,return_counts=True)
 valid[np.unique(edges[count!=2])]=False;valid[np.unique(faces[materials!=3])]=False
 tri=before[faces];normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(normals,axis=1);stable=(area>1e-7)&(normals[:,2]<-.85*area);valid[np.unique(faces[~stable])]=False
 x,y,z=before.T;turn=(x/34)**2+((y-181)/31)**2;protected=np.any((abs(before[faces,0])<=19)|(((before[faces,0]/34)**2+((before[faces,1]-181)/31)**2)<=1.05),axis=1);valid[np.unique(faces[protected])]=False
 envelope=smooth((x+59)/3)*(1-smooth((x+41)/3))*smooth((y-150)/4)*(1-smooth((y-191)/5))*smooth((-z-3.65)/1.2)
 sites=np.array([[-52,155],[-44,157],[-48,164],[-54,171],[-42,174],[-48,180],[-54,187],[-43,191]],float)
 warped=np.column_stack([x+.55*np.sin(y*.31),y+.35*np.sin(x*.49)]);dist=np.linalg.norm(warped[:,None,:]-sites[None,:,:],axis=2);order=np.argsort(dist,axis=1);near=order[:,0];gap=np.take_along_axis(dist,order[:,1:2],axis=1).ravel()-np.take_along_axis(dist,order[:,:1],axis=1).ravel()
 heights=np.array([.43,.32,.51,.37,.46,.54,.41,.34]);fracture=smooth((gap-.08)/.38);grain=.018*np.sin(x*5.3+y*1.7)*np.sin(y*3.9-x*.7)
 lift=np.clip((heights[near]+grain)*fracture*envelope,0,.55)*valid;after=before.copy();after[:,2]+=lift
 assert lift.max()>.3 and np.all(after[lift>0,2]<-3.1) and np.array_equal(after[np.unique(faces[protected])],before[np.unique(faces[protected])])
 a=before[faces];n0=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);guard=[]
 for iteration in range(32):
  after=before.copy();after[:,2]+=lift;b=after[faces];n1=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);ratio=(n0*n1).sum(1)/np.maximum((n0*n0).sum(1),1e-20);bad=(ratio<.05)&np.any(lift[faces]>0,axis=1)
  if not bad.any():break
  guard.append(dict(iteration=iteration,bad_faces=int(bad.sum())));lift[np.unique(faces[bad])]*=.65
 else:raise AssertionError('Changed face orientation guard failed')
 write('orientation-check.json',dict(bad_faces=int(bad.sum()),changed_faces=int(np.any(lift[faces]>0,axis=1).sum()),backtracking=guard));assert lift.max()>.3

 before=before.astype(np.float32);after=after.astype(np.float32);mesh.vertices.foreach_set('co',(before*[1,-1,1]).ravel());mesh.update();candidate=control.copy();candidate.data=mesh.copy();candidate.name='SM_Bedrock_Fractured01';candidate.data.name=candidate.name;scene.collection.objects.link(candidate);candidate.data.vertices.foreach_set('co',(after*[1,-1,1]).ravel())
 changedmat=materials.copy();rock=(materials==3)&(lift[faces].mean(1)>.075);changedmat[rock]=5;candidate.data.polygons.foreach_set('material_index',changedmat);candidate.data.update()
 for obj in (control,candidate):
  if 'custom_normal' in obj.data.attributes:obj.data.attributes.remove(obj.data.attributes['custom_normal'])
  obj.data.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));obj.data.update()
 for other in list(bpy.data.scenes):
  if other!=scene:bpy.data.scenes.remove(other)
 for other in list(bpy.data.objects):
  if other not in (control,candidate):bpy.data.objects.remove(other,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True);target=H/'BedrockSurface01.blend';assert not target.exists();np.savez_compressed(H/'proposal.npz',before=before,after=after,faces=faces,control_materials=materials,candidate_materials=changedmat,lift=lift,protected_faces=protected)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert sha(P)==BASE
 r=dict(result='CONNECTED_BEDROCK_PAIR_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=BASE,cropped_source_triangles=len(ids),triangles=len(faces),vertices=len(before),changed_vertices=int((lift>0).sum()),rock_faces=int(rock.sum()),maximum_relief_m=float(lift.max()),highest_changed_vertex_m=float(after[lift>0,2].max()),perimeter_exact=True,protected_faces_exact=True,minimum_changed_orientation_ratio=float(ratio[np.any(lift[faces]>0,axis=1)].min()),refinement=history,scope='Cropped/coarse continuous-surface hypothesis; not full terrain topology, shading, material or collision acceptance.',clean=not bpy.data.is_dirty);write('source-manifest.json',r);return r

def export():
 manifest=json.loads((H/'source-manifest.json').read_text());assert sha(manifest['source'])==manifest['sha256'] and not bpy.data.is_dirty;rows=[]
 for name in manifest.get('names',('SM_Bedrock_Control01','SM_Bedrock_Fractured01')):
  o=bpy.data.objects[name];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;file=H/(name+'.fbx');assert not file.exists();m=o.data
  np.savez_compressed(H/(name+'-expectations.npz'),vertices_cm=arr(m.vertices,'co',3)*np.array([100,-100,100],np.float32),triangles=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),material_indices=arr(m.polygons,'material_index',dtype=np.int32))
  bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
  rows.append(dict(mesh=name,fbx=str(file),sha256=sha(file),vertices=len(m.vertices),triangles=len(m.polygons),materials=[x.name for x in m.materials]))
 bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False);r=dict(result='CONNECTED_BEDROCK_PAIR_EXPORTED',source=manifest['source'],source_sha256=manifest['sha256'],meshes=rows,clean=not bpy.data.is_dirty);write('export-manifest.json',r);return r

def clean_pair():
 old=json.loads((H/'source-manifest.json').read_text());assert not bpy.data.is_dirty and sha(old['source'])==old['sha256'];d=np.load(H/'proposal.npz');a=d['before'][d['faces']];area=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);bad=area<1e-8;assert bad.sum()==65
 _,inverse,counts=np.unique(np.sort(d['faces'],axis=1),axis=0,return_inverse=True,return_counts=True);duplicate=(counts[inverse]>1)&~bad;assert duplicate.sum()==2
 bad|=duplicate;assert not np.any(d['lift'][d['faces'][bad]]>0);np.save(H/'removed-common-faces.npy',np.flatnonzero(bad))
 rows=[]
 for name in ('SM_Bedrock_Control01','SM_Bedrock_Fractured01'):
  o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.flatnonzero(bad)],context='FACES_ONLY');bm.to_mesh(o.data);bm.free();o.data.update();o.name=name.replace('01','02');o.data.name=o.name
  faces=arr(o.data.loops,'vertex_index',dtype=np.int32).reshape(-1,3);v=arr(o.data.vertices,'co',3);e,count=np.unique(np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1),axis=0,return_counts=True);tri=v[faces];ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
  assert ar.min()>1e-8 and not np.any(count>2),'Clean diagnostic mesh must have no nonmanifold edges'
  rows.append(dict(name=o.name,triangles=len(faces),boundary_edges=int((count==1).sum()),nonmanifold_edges=int((count>2).sum()),minimum_double_area=float(ar.min())))
 target=H/'BedrockSurface02.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert sha(P)==BASE
 r=dict(old,result='CONNECTED_PAIR_CLEANED_SAVED_REOPENED',source=str(target),sha256=sha(target),names=[x['name'] for x in rows],triangles=rows[0]['triangles'],cleaning=rows,removed_common_unchanged_degenerate_faces=65,removed_opposed_duplicate_faces=2,prior_study_sha256=old['sha256']);write('source-manifest.json',r);return r

def review():
 manifest=json.loads((H/'source-manifest.json').read_text());assert not bpy.data.is_dirty and sha(manifest['source'])==manifest['sha256'];scene=bpy.context.scene
 try:
  neutral=bpy.data.materials.new('Temporary neutral geometry review');neutral.diffuse_color=(.47,.47,.47,1);neutral.use_nodes=True;bs=neutral.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.47,.47,.47,1);bs.inputs['Roughness'].default_value=.85
  for name in manifest['names']:
   obj=bpy.data.objects[name]
   for i in range(len(obj.data.materials)):obj.data.materials[i]=neutral
  cam=bpy.data.objects.new('Temporary review camera',bpy.data.cameras.new('Review'));scene.collection.objects.link(cam);cam.location=(-32,-178,0);cam.rotation_euler=(Vector((-49,-178,-6.8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=40;scene.camera=cam
  light=bpy.data.objects.new('Temporary review area',bpy.data.lights.new('Review light','AREA'));scene.collection.objects.link(light);light.location=(-40,-160,13);light.rotation_euler=(Vector((-49,-178,-6))-light.location).to_track_quat('-Z','Y').to_euler();light.data.energy=1800;light.data.shape='DISK';light.data.size=12
  scene.world=bpy.data.worlds.new('Review world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.4
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
  for name in manifest['names']:
   for other in manifest['names']:bpy.data.objects[other].hide_render=other!=name
   scene.render.filepath=str(H/(name+'-neutral.png'));bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False)
 return dict(result='NEUTRAL_SOURCE_PAIR_RENDERED',clean=not bpy.data.is_dirty)
