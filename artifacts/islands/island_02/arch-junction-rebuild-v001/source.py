"""Inspect current source and construct an explicit continuous arch-foot patch via MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('shore-grade-v001')/'DriftwoodCove_ShoreGrade01.blend';BASE='bbca346d9916202c9fd87ce4a704aac984cd56eab0568c979f3dde7954885127'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(H.with_name('shore-grade-v001')/'native-expectations.npz')
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']);assert np.array_equal(f,d['triangles'])
 r=dict(result='CURRENT_SHORE_GRADE_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,vertices=len(v),triangles=len(f),objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty,materials=[x.name for x in m.materials]);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='ARCH_JUNCTION_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def author():
 from mathutils import Vector
 from mathutils.geometry import delaunay_2d_cdt
 from mathutils.bvhtree import BVHTree
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 q=H.with_name('arch-corner-study-v001')/'ArchCornerStudy02.blend';assert sha(q)=='f47a51e3b24424170f8dfa17005da24294763068806f8bd40e4df4df414b6fcb'
 bpy.ops.wm.open_mainfile(filepath=str(q),use_scripts=False,load_ui=False)
 control=bpy.data.objects['SM_ArchCorner_Control02'];m=control.data;d=np.load(H/'patch-input02.npz');v=d['vertices'];f=d['faces'];cut=d['cut'];loop=d['loop'];uv=d['uv'];points=d['points'];nb=len(loop)
 assert np.array_equal(arr(m.vertices,'co',3)*[1,-1,1],v);assert np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
 out=delaunay_2d_cdt([Vector(x) for x in uv],[],[list(range(nb))],1,1e-8,True)
 assert all(len(x)==1 for x in out[3]),'No intersections/merges permitted in explicit chart'
 orig=np.array([x[0] for x in out[3]],np.int32);assert set(range(nb))<=set(orig.tolist());assert all(len(t)==3 for t in out[2])
 remap=np.where(orig<nb,loop[np.minimum(orig,nb-1)],len(v)+orig-nb);newfaces=remap[np.array(out[2],np.int32)][:,[0,2,1]]
 vertices=np.vstack([v,points[nb:]]).astype(np.float32).astype(float);faces=np.vstack([f[~cut],newfaces]);tri=vertices[newfaces];normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(normals,axis=1)/2
 assert area.min()>1e-8;assert np.all(normals@d['basis'][2]<0),'Patch has no reversed chart faces'
 assert vertices[len(v):,0].min()>11.3 and vertices[len(v):,2].max()<-.25
 def edges(fs):
  e=np.sort(np.concatenate([fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]]),axis=1);return np.unique(e,axis=0,return_counts=True)
 olde,oldn=edges(f);newe,newn=edges(faces);assert not np.any(newn>2);assert np.array_equal(newe[newn==1],olde[oldn==1]),'Exact unchanged outer boundary, no new holes'
 protected=np.any(np.abs(v[f,0])<=11.3,axis=1)|np.any(v[f,2]>=-.25,axis=1);assert not np.any(cut&protected)
 oldmat=arr(m.polygons,'material_index',dtype=np.int32);olduv=arr(m.uv_layers.active.data,'uv',2).reshape(-1,3,2);bvh=BVHTree.FromPolygons([Vector(x) for x in v],f.tolist(),all_triangles=True)
 mats=[];newuv=[]
 for face in newfaces:
  _,_,near,_=bvh.find_nearest(Vector(vertices[face].mean(0)));mats.append(int(oldmat[near]));faceuv=[]
  for vertex in vertices[face]:
   point,_,idx,_=bvh.find_nearest(Vector(vertex));a,b,c=v[f[idx]];ab=b-a;ac=c-a;ap=np.array(point)-a;gram=np.array([[ab@ab,ab@ac],[ab@ac,ac@ac]]);weights=np.linalg.solve(gram,np.array([ap@ab,ap@ac]));faceuv.append(olduv[idx,0]*(1-weights.sum())+olduv[idx,1]*weights[0]+olduv[idx,2]*weights[1])
  newuv.append(faceuv)
 mesh=bpy.data.meshes.new('SM_ArchJunction_Boundary01');mesh.from_pydata((vertices*[1,-1,1]).tolist(),[],faces.tolist());mesh.update()
 for material in m.materials:mesh.materials.append(material)
 mesh.polygons.foreach_set('material_index',np.concatenate([oldmat[~cut],mats]).astype(np.int32));mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate([olduv[~cut],np.array(newuv)]).astype(np.float32).ravel())
 candidate=bpy.data.objects.new('SM_ArchJunction_Boundary01',mesh);bpy.context.scene.collection.objects.link(candidate)
 for other in list(bpy.data.objects):
  if other not in (control,candidate):bpy.data.objects.remove(other,do_unlink=True)
 control.name='SM_ArchJunction_Control01';control.data.name=control.name
 for o in (control,candidate):
  if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
  o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));o.data.update()
 target=H/'ArchJunction01.blend';assert not target.exists();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 cm=bpy.data.objects['SM_ArchJunction_Boundary01'].data;assert np.array_equal(arr(cm.vertices,'co',3)*[1,-1,1],vertices);assert np.array_equal(arr(cm.loops,'vertex_index',dtype=np.int32).reshape(-1,3),faces)
 np.savez_compressed(H/'constructed-patch.npz',vertices=vertices,faces=faces,added_faces=newfaces,removed_faces=f[cut],boundary_ids=loop,original_vertices=v,original_faces=f)
 r=dict(result='BOUNDARY_JUNCTION_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),master_sha256=sha(P),control_sha256=sha(q),vertices=len(vertices),triangles=len(faces),removed_faces=int(cut.sum()),new_faces=len(newfaces),new_vertices=len(points)-nb,fixed_boundary_vertices=nb,minimum_new_face_area_m2=float(area.min()),no_new_boundary_edges=True,no_nonmanifold_edges=True,protected_dry_and_route_faces_exact=True,exterior_faces_exact=True,clean=not bpy.data.is_dirty,scope='Right submerged arch foot only. Explicit fixed-boundary interpolation with rebuilt constrained triangulation; not a whole-island derivative. Boundary and exterior use original vertex IDs. Self-intersection, neutral and native visual acceptance remain pending.')
 write('source-manifest.json',r);return r

def check_and_render():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 from mathutils.geometry import intersect_ray_tri
 manifest=json.loads((H/'source-manifest.json').read_text());assert sha(manifest['source'])==manifest['sha256'] and not bpy.data.is_dirty
 d=np.load(H/'constructed-patch.npz');v=d['vertices'];f=d['faces'];nf=d['added_faces'];outer=f[:-len(nf)];tree=BVHTree.FromPolygons([Vector(x) for x in v],outer.tolist(),all_triangles=True);patch=BVHTree.FromPolygons([Vector(x) for x in v],nf.tolist(),all_triangles=True)
 pairs=patch.overlap(tree);hits=[];nonadj=0;coplanar=[]
 for i,j in pairs:
  a=nf[i];b=outer[j]
  if set(a)&set(b):continue
  nonadj+=1;aa=v[a];bb=v[b]
  na=np.cross(aa[1]-aa[0],aa[2]-aa[0]);nb=np.cross(bb[1]-bb[0],bb[2]-bb[0]);na/=np.linalg.norm(na);nb/=max(np.linalg.norm(nb),1e-20)
  if abs(na@nb)>.999999 and max(abs((bb-aa[0])@na))<1e-5:coplanar.append([int(i),int(j)]);continue
  found=False
  for seg,tri in [(aa,bb),(bb,aa)]:
   for k in range(3):
    start=seg[k];delta=seg[(k+1)%3]-start;length=float(np.linalg.norm(delta))
    if length<1e-8:continue
    hit=intersect_ray_tri(*[Vector(x) for x in tri],Vector(delta/length),Vector(start),True)
    if hit is not None:
     dist=float((np.array(hit)-start)@(delta/length))
     if 1e-5<dist<length-1e-5:found=True
  if found:hits.append([int(i),int(j)])
 check=dict(result='PATCH_EXTERIOR_INTERSECTION_CHECK',bounding_box_pairs=len(pairs),nonadjacent_pairs=nonadj,segment_triangle_hits=hits,coplanar_pairs_pending=coplanar,scope='New chart triangulation is single-valued and oriented; BVH broad phase and finite segment-triangle tests check new versus unchanged nonadjacent triangles. Shared-vertex pairs skipped; coplanar pairs require separate handling. Not a full production solid/collision proof.')
 write('intersection-check.json',check)
 scene=bpy.context.scene
 try:
  gray=bpy.data.materials.new('Temporary neutral shape');gray.diffuse_color=(.42,.42,.42,1);gray.use_nodes=True;bsdf=gray.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=(.42,.42,.42,1);bsdf.inputs['Roughness'].default_value=.85;scene.view_layers[0].material_override=gray
  camera=bpy.data.objects.new('Temporary camera',bpy.data.cameras.new('Temporary camera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=38
  light=bpy.data.objects.new('Temporary sun',bpy.data.lights.new('Temporary sun','SUN'));scene.collection.objects.link(light);light.rotation_euler=(.5,-.65,-.5);light.data.energy=2
  scene.world=bpy.data.worlds.new('Temporary neutral world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.3,.3,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.6
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
  for view,pos,target in [('close',[0,120,6],[18,94,-6]),('down',[0,104,22],[18,97,-5])]:
   camera.location=Vector([pos[0],-pos[1],pos[2]]);aim=Vector([target[0],-target[1],target[2]]);camera.rotation_euler=(aim-camera.location).to_track_quat('-Z','Y').to_euler()
   for name in ['SM_ArchJunction_Control01','SM_ArchJunction_Boundary01']:
    for other in ['SM_ArchJunction_Control01','SM_ArchJunction_Boundary01']:bpy.data.objects[other].hide_render=other!=name
    scene.render.filepath=str(H/(name+'-'+view+'-neutral.png'));bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False)
 assert sha(manifest['source'])==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='FOUR_NEUTRAL_SOURCE_VIEWS_RENDERED',source_sha256=manifest['sha256'],intersection_hits=len(hits),coplanar_pending=len(coplanar),clean=True,scope='Cropped coarse source concept, neutral override, water absent. Native art acceptance remains required.');write('neutral-review.json',r);return r

def export():
 manifest=json.loads((H/'source-manifest.json').read_text());assert sha(manifest['source'])==manifest['sha256'] and not bpy.data.is_dirty;rows=[]
 for name in ['SM_ArchJunction_Control01','SM_ArchJunction_Boundary01']:
  o=bpy.data.objects[name];m=o.data;assert m.name==name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;file=H/(name+'.fbx');assert not file.exists()
  np.savez_compressed(H/(name+'-expectations.npz'),vertices_cm=arr(m.vertices,'co',3)*np.array([100,-100,100],np.float32),triangles=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),material_indices=arr(m.polygons,'material_index',dtype=np.int32))
  bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
  rows.append(dict(mesh=name,fbx=str(file),sha256=sha(file),vertices=len(m.vertices),triangles=len(m.polygons),materials=[x.name for x in m.materials]))
 bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False);r=dict(result='JUNCTION_PAIR_EXPORTED',source=manifest['source'],source_sha256=manifest['sha256'],meshes=rows,clean=not bpy.data.is_dirty);write('export-manifest.json',r);return r
