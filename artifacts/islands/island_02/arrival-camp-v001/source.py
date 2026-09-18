"""Deterministic, terrain-seated canvas camp, run only through Blender MCP."""
from pathlib import Path
import bpy,json,hashlib,math,os,runpy,copy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/arrival-camp-v001')
P=H.with_name('ground-dressing-v001')/'DriftwoodCove_GroundDressing.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='439c064f792729e44ba875cabf1b34bcc9e25e3d89ca9ae6e348ce1648e0cb84'
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rows=[]
 for x in [11,13,15,17]:
  for y in [233,235,237]:
   co,n,i,d=bv.ray_cast(Vector((x,-y,120)),Vector((0,0,-1)),200);rows.append(dict(x=x,y=y,z=co.z,normal=list(n),material=terrain.data.polygons[i].material_index))
 r=dict(result='ARRIVAL_CAMP_PARENT_INSPECTED',pid=os.getpid(),objects=len(bpy.context.scene.objects),terrain_materials=[m.name for m in terrain.data.materials],survey=rows)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def fingerprint():
 sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH' or o.name.startswith('Island02_Camp_'):continue
  key=o.data.as_pointer()
  if key not in cache:cache[key]=sig(o)
  row=copy.deepcopy(cache[key]);row['matrix']=[list(r) for r in o.matrix_world];rows[o.name]=row
 return json.loads(json.dumps(rows))
def author():
 import numpy as np,bmesh
 assert Path(bpy.data.filepath).resolve()==P.resolve() and (H/'source-inspection.json').exists()
 target=H/'DriftwoodCove_ArrivalCamp.blend';assert not target.exists()
 before=fingerprint();assert len(before)==6105
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());anchor=[14.0,234.0,0.0];contacts=[]
 def ground(x,y):
  co,n,i,d=bv.ray_cast(Vector((anchor[0]+x,-anchor[1]-y,120)),Vector((0,0,-1)),200)
  assert co is not None and terrain.data.polygons[i].material_index==1 and n.z>.95,(x,y,None if co is None else list(co))
  return co.z-anchor[2]
 anchor[2]=ground(0,0)
 collection=bpy.data.collections.new('Island02 restrained arrival camp');bpy.context.scene.collection.children.link(collection)
 palette={'canvas':(.50,.40,.23),'canvas_seam':(.29,.22,.12),'floor':(.10,.075,.047),'rope':(.32,.26,.16),'pole':(.26,.16,.08),'steel':(.085,.091,.088),'wood':(.27,.20,.12),'bedroll':(.19,.22,.13),'leather':(.09,.044,.018)}
 mats={}
 for role,col in palette.items():
  m=bpy.data.materials.new('CoveCamp_'+role);m.use_nodes=True;m.diffuse_color=(*col,1);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.85 if role!='steel' else .66;mats[role]=m
 class Builder:
  def __init__(self,name):self.name=name;self.v=[];self.f=[];self.uv=[];self.roles=[];self.indices=[]
  def piece(self,verts,faces,role,uv=None):
   base=len(self.v);self.v.extend(verts);self.f.extend([tuple(base+i for i in f) for f in faces]);self.indices.extend([role]*len(faces));self.uv.extend(uv if uv else [[(verts[i][0],verts[i][2]+verts[i][1]*.1) for i in f] for f in faces])
  def grid(self,fn,nu,nv,role):
   v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];f=[];uv=[]
   for j in range(nv):
    for i in range(nu):
     a=j*(nu+1)+i;f.append((a,a+1,a+nu+2,a+nu+1));uv.append([(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)])
   self.piece(v,f,role,uv)
  def tube(self,points,radius,role,sides=8):
   points=[Vector(p) for p in points];v=[];f=[]
   for i,p in enumerate(points):
    tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized();ref=Vector((0,0,1)) if abs(tangent.z)<.9 else Vector((0,1,0));a=tangent.cross(ref).normalized();b=tangent.cross(a)
    for j in range(sides):v.append(tuple(p+radius*(a*math.cos(j*math.tau/sides)+b*math.sin(j*math.tau/sides))))
   for i in range(len(points)-1):
    for j in range(sides):k=i*sides+j;l=i*sides+(j+1)%sides;f.append((k,l,l+sides,k+sides))
   f.extend([tuple(range(sides-1,-1,-1)),tuple((len(points)-1)*sides+j for j in range(sides))]);self.piece(v,f,role)
  def box(self,center,size,role,bevel=.008):
   # Beveling is applied to a temporary mesh and joined into the authored asset.
   bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
   mod=o.modifiers.new('Small worn edges','BEVEL');mod.width=bevel;mod.segments=2;bpy.ops.object.modifier_apply(modifier=mod.name)
   self.piece([tuple(o.matrix_world@v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],role);mesh=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
  def finish(self):
   mesh=bpy.data.meshes.new(self.name);mesh.from_pydata([(x,-y,z) for x,y,z in self.v],[],[tuple(reversed(f)) for f in self.f]);mesh.update();roles=list(dict.fromkeys(self.indices))
   for role in roles:mesh.materials.append(mats[role])
   layer=mesh.uv_layers.new(name='UVMap')
   for p,role,uv in zip(mesh.polygons,self.indices,self.uv):
    p.material_index=roles.index(role);p.use_smooth=True
    for li,coord in zip(p.loop_indices,reversed(uv)):layer.data[li].uv=coord
   o=bpy.data.objects.new('Island02_Camp_'+self.name,mesh);collection.objects.link(o);o.location=(anchor[0],-anchor[1],anchor[2]);return o,roles
 tent=Builder('SM_CoveCamp_Tent01');w=1.56;half=1.86;height=2.12
 def roof(side,t,v):
  y=(v*2-1)*half;x=side*w*(1-t);sag=.075*math.sin(math.pi*v)*math.sin(math.pi*t);wrinkle=.011*math.sin(v*math.pi*16+t*4)*math.sin(math.pi*t)
  return (x,y,ground(x,y)+height*t-sag+wrinkle-.018*(1-t))
 for side in [-1,1]:
  tent.grid(lambda t,v:roof(side,t,v),24,40,'canvas')
  # Hem and three tailored seams follow the sagged fabric instead of straight bars.
  for v in [0,.34,.67,1]:tent.tube([tuple(Vector(roof(side,i/32,v))+Vector((0,0,.003))) for i in range(33)],.006,'canvas_seam',6)
  tent.tube([roof(side,0,j/48) for j in range(49)],.011,'canvas_seam',8)
 # End panels: the front is gathered back, leaving a real opening and shaded floor.
 def end(side,t,u,front):
  y=-half if front else half;outer=side*w*(1-t);inner=side*(.30*(1-t) if front else 0);x=outer*(1-u)+inner*u
  z=ground(x,y)+height*t-.018*(1-t)+.010*math.sin(u*31)*math.sin(math.pi*t)
  return x,y+(.035*math.sin(u*math.pi*3)*math.sin(math.pi*t) if front else .016*math.sin(u*11)),z
 for side in [-1,1]:
  for front in [True,False]:tent.grid(lambda t,u:end(side,t,u,front),24,12,'canvas')
  tent.tube([end(side,i/32,1,True) for i in range(33)],.010,'canvas_seam',8)
 tent.grid(lambda u,v:((u*2-1)*1.45,(v*2-1)*1.75,ground((u*2-1)*1.45,(v*2-1)*1.75)+.012),12,18,'floor')
 tent.tube([(0,y,ground(0,y)+height-.035) for y in [-half,half]],.025,'pole',12)
 for y in [-half+.13,half-.1]:tent.tube([(0,y,ground(0,y)-.035),(0,y,ground(0,y)+height-.018)],.023,'pole',12)
 # Front and rear ridge guys plus four side guys, all seated to the actual beach.
 pairs=[((0,-half,ground(0,-half)+height),(.22,-half-1.1,ground(.22,-half-1.1)+.07)),((0,half,ground(0,half)+height),(-.17,half+1.0,ground(-.17,half+1.0)+.07))]
 for side in [-1,1]:
  for y in [-1.35,1.35]:pairs.append(((side*w*.82,y,ground(side*w*.82,y)+height*.18),(side*(w+.65),y+.12,ground(side*(w+.65),y+.12)+.05)))
 for a,b in pairs:
  points=[]
  for i in range(17):t=i/16;p=Vector(a).lerp(Vector(b),t);p.z-=.020*math.sin(math.pi*t);points.append(tuple(p))
  tent.tube(points,.0065,'rope',8);x,y,z=b;tent.tube([(x+.04,y,z-.22),(x,y,z+.015),(x+.07,y,z+.04)],.010,'steel',8);contacts.append(dict(kind='peg',position=[anchor[0]+x,anchor[1]+y,anchor[2]+z],ground=anchor[2]+ground(x,y)))
 # Single slatted supply crate with metal fastenings, beside the door.
 crate=Builder('SM_CoveCamp_Crate01');cx,cy=2.8,-1.30;gz=ground(cx,cy)
 for j in range(4):
  z=gz+.06+j*.108
  for side in [-1,1]:crate.box((cx,cy+side*.225,z),(.70,.035,.095),'wood')
  for side in [-1,1]:crate.box((cx+side*.337,cy,z),(.028,.46,.095),'wood')
 for i in range(5):crate.box((cx-.28+i*.14,cy,gz+.455),(.131,.48,.035),'wood')
 for x in [-.24,.24]:
  for side in [-1,1]:crate.box((cx+x,cy+side*.25,gz+.22),(.055,.025,.47),'wood',.004)
  for y in [-.26,.26]:
   for z in [.07,.38]:crate.tube([(cx+x,cy+y,gz+z),(cx+x,cy+y*1.014,gz+z)],.009,'steel',8)
 # A rolled olive blanket on the crate, with two worn straps.
 roll=Builder('SM_CoveCamp_Bedroll01');rc=(cx,cy,gz+.60)
 for role,rad,ys in [('bedroll',.135,[-.25+i*.5/24 for i in range(25)]),('leather',.140,[-.175,-.144]),('leather',.140,[.144,.175])]:
  verts=[];faces=[];n=28
  for j,y in enumerate(ys):
   for i in range(n):a=i*math.tau/n;rr=rad*(1+.035*math.sin(a*5+y*21));verts.append((rc[0]+rr*math.cos(a),rc[1]+y,rc[2]+rr*math.sin(a)))
  for j in range(len(ys)-1):
   for i in range(n):a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
  if role=='bedroll':faces.extend([tuple(range(n-1,-1,-1)),tuple((len(ys)-1)*n+i for i in range(n))])
  roll.piece(verts,faces,role)
 objects=[builder.finish() for builder in [tent,crate,roll]];bpy.context.view_layer.update();exports={};expectations={}
 for obj,roles in objects:
  obj.data.calc_loop_triangles();coords=np.array([v.co[:] for v in obj.data.vertices],dtype=np.float32);coords_ue=coords*np.array([100,-100,100]);expectations[obj.data.name]=dict(roles=roles,triangles=len(obj.data.loop_triangles),bounds_cm=[coords_ue.min(axis=0).tolist(),coords_ue.max(axis=0).tolist()],position_m=anchor,source_name=obj.name)
  np.savez_compressed(H/(obj.data.name+'.npz'),vertices=coords_ue)
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;location=obj.location.copy();obj.location=(0,0,0);obj.data.vertices.foreach_set('co',(coords*100).ravel());obj.data.update();bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
  path=H/(obj.data.name+'.fbx');bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  obj.data.vertices.foreach_set('co',coords.ravel());obj.data.update();obj.location=location;exports[path.name]=sha(path)
 bpy.context.scene.unit_settings.scale_length=1;bpy.context.view_layer.update();assert fingerprint()==before
 (H/'placements.json').write_text(json.dumps(dict(anchor_m=anchor,meshes=expectations,contacts=contacts,clear_route_abs_x_m=7,footprint_x_m=[anchor[0]-w-.65,anchor[0]+3.2],camp_count=1),indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert fingerprint()==before
 r=dict(result='ARRIVAL_CAMP_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=sha(P),original_6105_meshes_poses_exact=True,objects=len(bpy.context.scene.objects),exports=exports,placements_sha256=sha(H/'placements.json'),mesh_triangles={k:v['triangles'] for k,v in expectations.items()},provenance='New original procedural geometry; existing protected terrain used for seating. No image-derived textures.',whole_goal_accepted=False)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty
 (H/'source-closed.json').write_text(json.dumps(dict(pid=os.getpid(),parent_restored=True,clean=True)))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop()
 return dict(result='ARRIVAL_CAMP_SOURCE_CLOSED',pid=os.getpid())
def seat_supplies():
 import numpy as np
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert sha(target)==manifest['sha256'];assert Path(bpy.data.filepath).resolve()==target.resolve();before=fingerprint()
 p=json.loads((H/'placements.json').read_text());anchor=p['anchor_m'];terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());co,n,i,d=bv.ray_cast(Vector((anchor[0]+2.8,-anchor[1]+1.3,120)),Vector((0,0,-1)),200);pivot=Vector((2.8,1.30,co.z-anchor[2]));q=Vector((0,0,1)).rotation_difference(n)
 for name in ['SM_CoveCamp_Crate01','SM_CoveCamp_Bedroll01']:
  obj=bpy.data.objects['Island02_Camp_'+name]
  for v in obj.data.vertices:v.co=pivot+q@(v.co-pivot)-Vector((0,0,.02))
  obj.data.update();coords=np.array([v.co[:] for v in obj.data.vertices],dtype=np.float32);ue=coords*np.array([100,-100,100]);p['meshes'][name]['bounds_cm']=[ue.min(axis=0).tolist(),ue.max(axis=0).tolist()];np.savez_compressed(H/(name+'.npz'),vertices=ue)
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;location=obj.location.copy();obj.location=(0,0,0);obj.data.vertices.foreach_set('co',(coords*100).ravel());obj.data.update();bpy.context.scene.unit_settings.scale_length=.01;path=H/(name+'.fbx')
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  obj.data.vertices.foreach_set('co',coords.ravel());obj.data.update();obj.location=location;manifest['exports'][path.name]=sha(path)
 bpy.context.scene.unit_settings.scale_length=1;bpy.context.view_layer.update();assert fingerprint()==before
 (H/'placements.json').write_text(json.dumps(p,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert fingerprint()==before
 manifest.update(sha256=sha(target),placements_sha256=sha(H/'placements.json'),supply_seating='Rigid alignment to local sand normal; 2cm base burial');(H/'source-manifest.json').write_text(json.dumps(manifest,indent=2));return manifest
