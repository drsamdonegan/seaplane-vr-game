"""Fractured submerged limestone groups, authored only through official Blender MCP."""
from pathlib import Path
import bpy,bmesh,json,numpy as np,hashlib,os,runpy,gzip,math
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('reef-shelf-v001')/'DriftwoodCove_ReefShelf01.blend'
BASE='f3b42177d2a6aa40c965cae978ef3e64729201fc6a3b54f589255308747ff065'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def protected():return runpy.run_path(str(H.with_name('reef-shelf-v001')/'source.py'))['protected']()
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 old=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_ReefShelf_')];assert len(old)==124
 report=dict(result='REEF_CLUSTERS_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),reef_objects=len(old),protected_objects=len(protected()),terrain_materials=[m.name for m in bpy.data.objects['SM_Island02_Continuous69'].data.materials],clean=not bpy.data.is_dirty)
 write('source-inspection.json',report);return report
def prototype(variant,cfg):
 rng=np.random.default_rng(cfg['seed']+variant*991);count=9;angles=np.arange(count)*2*math.pi/count+rng.uniform(-.14,.14,count);rad=rng.uniform(.78,1.05,count);vertices=[]
 # Unequal polygon corners, undercut base, chipped shoulder and tilted fracture plane.
 for level,(z,ratio) in enumerate([(-.18,.79),(-.075,1.),(.10,.91),(.16,.76)]):
  for i,a in enumerate(angles):
   x=.5*math.cos(a)*rad[i]*ratio;y=.39*math.sin(a)*rad[i]*ratio
   vertices.append((x+(.025*level-.035),y+.01*math.sin(i*1.7+variant),z+.05*x-.025*y+rng.uniform(-.018,.018)))
 faces=[tuple(reversed(range(count)))]
 for layer in range(3):
  for i in range(count):j=(i+1)%count;faces.append((layer*count+i,layer*count+j,(layer+1)*count+j,(layer+1)*count+i))
 faces.append(tuple(range(3*count,4*count)))
 mesh=bpy.data.meshes.new('ReefFracture_'+str(variant));mesh.from_pydata(vertices,[],faces);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.012,segments=2,affect='EDGES',clamp_overlap=True);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
 uv=mesh.uv_layers.new(name='RockProjection')
 for poly in mesh.polygons:
  axis=max(range(3),key=lambda j:abs(poly.normal[j]));axes=[j for j in range(3) if j!=axis]
  for index in poly.loop_indices:
   p=mesh.vertices[mesh.loops[index].vertex_index].co;uv.data[index].uv=(p[axes[0]],p[axes[1]])
 mesh.materials.append(bpy.data.materials['Cove small limestone']);mesh.calc_loop_triangles();assert len(mesh.loop_triangles)<1000
 return mesh
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 cfg=json.loads((H/'recipe.json').read_text());target=H/cfg['source'];assert not target.exists();before=protected();assert len(before)==7910;(H/'source-protected.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 old=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_ReefShelf_')];assert len(old)==124
 centres=np.array([[o.location.x,-o.location.y] for o in old]);rng=np.random.default_rng(cfg['seed']);rng.shuffle(centres);anchors=[]
 for x,y in centres:
  if all((x-a[0])**2+(y-a[1])**2>cfg['cluster_spacing_m']**2 for a in anchors):anchors.append((float(x),float(y)))
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 meshes={str(v):prototype(v,cfg) for v in range(4)};collection=bpy.data.collections.new('Island02 fractured submerged limestone');bpy.context.scene.collection.children.link(collection)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rows=[];rejections={};placed=[];mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
 def reject(k):rejections[k]=rejections.get(k,0)+1
 for group,(cx,cy) in enumerate(anchors):
  direction=float(rng.uniform(-.5,.5))+.6;cs=math.cos(direction);sn=math.sin(direction)
  for index in range(cfg['stones_per_cluster']):
   major=index<2;secondary=2<=index<8
   width=float(rng.uniform(*(cfg['large_width_m'] if major else cfg['medium_width_m'] if secondary else cfg['small_width_m'])))
   along=float(rng.normal(0,1.1 if major else 2.6));across=float(rng.normal(0,.7 if major else 1.55));x=cx+along*cs-across*sn;y=cy+along*sn+across*cs;radius=width*.76
   if abs(x)<cfg['route_half_width_m']+radius or ((x-cfg['turn_centre'][0])/(cfg['turn_radii'][0]+radius))**2+((y-cfg['turn_centre'][1])/(cfg['turn_radii'][1]+radius))**2<1:reject('route');continue
   co,n,i,d=bv.ray_cast(Vector((x,-y,.05)),Vector((0,0,-1)),8)
   if co is None or terrain.data.polygons[i].material_index not in (1,3) or not(-cfg['depth_bounds_m'][1]<co.z<-cfg['depth_bounds_m'][0] and n.z>cfg['minimum_normal_z']):reject('surface');continue
   if any((x-px)**2+(y-py)**2<((radius+pr)*.60)**2 for px,py,pr in placed):reject('spacing');continue
   variant=str(int(rng.integers(0,4)));sc=[width,width*float(rng.uniform(.68,1.04)),width*float(rng.uniform(.6,1.05))];yaw=direction+float(rng.normal(0,.42)) if major or secondary else float(rng.uniform(-math.pi,math.pi));q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw);location=co-n*(width*.065)
   pts=[location+q@Vector((v.co.x*sc[0],v.co.y*sc[1],v.co.z*sc[2])) for v in meshes[variant].vertices]
   if max(p.z for p in pts)>-cfg['minimum_submergence_m']:reject('submergence');continue
   heights=[]
   for p in pts:
    hc,hn,hi,hd=bv.ray_cast(Vector((p.x,p.y,.05)),Vector((0,0,-1)),8)
    if hc is not None:heights.append(p.z-hc.z)
   if len(heights)!=len(pts) or min(heights)>-.012 or max(heights)<.01 or max(heights)>cfg['maximum_exposure_m']:reject('contact');continue
   obj=bpy.data.objects.new('Island02_ReefShelf_'+str(len(rows)).zfill(5),meshes[variant]);collection.objects.link(obj);obj.location=location;obj.rotation_mode='QUATERNION';obj.rotation_quaternion=q;obj.scale=sc;placed.append((x,y,radius));nq=(mirror@q.to_matrix()@mirror).to_quaternion()
   rows.append(dict(name=obj.name,kind='fractured_submerged_limestone',variant=variant,cluster=group,category='large' if major else 'medium' if secondary else 'small',position_m=[location.x,-location.y,location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=list(obj.scale),terrain_face=i,terrain_material=terrain.data.polygons[i].material_index,contact_height_m=co.z,signed_surface_range_m=[min(heights),max(heights)],highest_vertex_m=max(p.z for p in pts),radius_m=radius))
 assert 300<len(rows)<1800,len(rows);assert protected()==before
 write('placements.json',dict(rows=rows,counts={v:sum(r['variant']==v for r in rows) for v in meshes},categories={k:sum(r['category']==k for r in rows) for k in ('large','medium','small')},clusters=anchors,rejections=rejections,config=cfg))
 signatures={v:runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'](m) for v,m in meshes.items()};write('mesh-signatures.json',signatures)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert protected()==before
 for r in rows:
  o=bpy.data.objects[r['name']];assert max(abs(a-b) for a,b in zip([o.location.x,-o.location.y,o.location.z],r['position_m']))<1e-6;assert max(abs(a-b) for a,b in zip(o.scale,r['scale']))<1e-6
 report=dict(result='REEF_CLUSTERS_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,placements_sha256=sha(H/'placements.json'),stones=len(rows),replaced_stones=124,protected_objects=7910,protected_exact=True,objects=len(bpy.context.scene.objects),highest_vertex_m=max(r['highest_vertex_m'] for r in rows),maximum_exposed_height_m=max(r['signed_surface_range_m'][1] for r in rows),clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-manifest.json',report);return report
def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty and sha(target)==manifest['sha256'];exports=[]
 try:
  for variant in range(4):
   name='SM_ReefFracture_'+str(variant);path=H/(name+'.fbx');assert not path.exists();original=bpy.data.meshes['ReefFracture_'+str(variant)];mesh=original.copy();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
   coords=np.array([v.co[:] for v in mesh.vertices],np.float32);mesh.calc_loop_triangles();tri=np.array([t.vertices[:] for t in mesh.loop_triangles],np.int32);normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
   mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
   pts=coords*np.array([100,-100,100],np.float32);expected=dict(vertices_cm=pts.tolist(),triangles=tri.tolist(),bounds_cm=[pts.min(0).tolist(),pts.max(0).tolist()],corner_normals=(normals*np.array([1,-1,1])).tolist());write(name+'-expected.json',expected)
   exports.append(dict(variant=str(variant),mesh=name,fbx=str(path),fbx_sha256=sha(path),vertices=len(coords),triangles=len(tri),bounds_cm=expected['bounds_cm'],expected_sha256=sha(H/(name+'-expected.json'))));bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==json.loads(gzip.decompress((H/'source-protected.json.gz').read_bytes())) and not bpy.data.is_dirty and sha(target)==manifest['sha256'];report=dict(result='REEF_CLUSTERS_EXPORTED',source_sha256=manifest['sha256'],meshes=exports);write('export-manifest.json',report);return report
def close():
 assert not bpy.data.is_dirty;report=dict(result='REEF_CLUSTERS_BLENDER_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',report)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return report
