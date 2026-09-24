"""Original cloth geometry, authored only through the official Blender MCP."""
from pathlib import Path
import bpy, json, hashlib, os, math, textwrap
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/camp-geometry-v002');P=H.with_name('arrival-camp-v001');SOURCE=P/'DriftwoodCove_ArrivalCamp.blend';SOURCE_SHA='535900c6c29a5cce029244041680804ebbb1628fa9afd9376eb7b7dd699a2ae7'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(SOURCE)==SOURCE_SHA;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 rows=[]
 for suffix in ('Tent01','Crate01','Bedroll01'):
  o=bpy.data.objects['Island02_Camp_SM_CoveCamp_'+suffix];o.data.calc_loop_triangles();rows.append(dict(name=o.name,vertices=len(o.data.vertices),triangles=len(o.data.loop_triangles),materials=[m.name for m in o.data.materials],matrix=[list(r) for r in o.matrix_world],bounds=[list(v) for v in o.bound_box]))
 r=dict(result='CAMP02_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=SOURCE_SHA,objects=len(bpy.context.scene.objects),assets=rows);write('source-inspection.json',r);return r
def author():
 import bmesh,numpy as np
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve();assert json.loads((H/'source-inspection.json').read_text())['pid']==os.getpid();assert sha(SOURCE)==SOURCE_SHA
 target=H/'DriftwoodCove_CampGeometry02.blend';assert not target.exists()
 oldtent=bpy.data.objects['Island02_Camp_SM_CoveCamp_Tent01'];oldroll=bpy.data.objects['Island02_Camp_SM_CoveCamp_Bedroll01'];oldcrate=bpy.data.objects['Island02_Camp_SM_CoveCamp_Crate01'];anchor=list(oldtent.location);anchor=[anchor[0],-anchor[1],anchor[2]]
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 def ground(x,y):
  p,n,i,d=bv.ray_cast(Vector((anchor[0]+x,-anchor[1]-y,120)),Vector((0,0,-1)),200);assert p is not None;return p.z-anchor[2]
 scene=bpy.data.scenes.new('CampGeometry02');scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
 collection=bpy.data.collections.new('CampGeometry02_assets');scene.collection.children.link(collection)
 mats={m.name.removeprefix('CoveCamp_'):m for o in (oldtent,oldroll,oldcrate) for m in o.data.materials}
 source=(P/'source.py').read_text();builder=source[source.index(' class Builder:'):source.index(" tent=Builder('SM_CoveCamp_Tent01')")];ns=dict(bpy=bpy,math=math,Vector=Vector,collection=collection,anchor=anchor,mats=mats);exec(textwrap.dedent(builder),ns);Builder=ns['Builder']
 tent=Builder('SM_CoveCamp_Tent02');w=1.56;half=1.86;height=2.12
 def roof(side,t,v):
  x=side*w*(1-t);y=(2*v-1)*half
  pin=max(math.exp(-((v-(yg/half+1)/2)/.065)**2-((t-.18)/.10)**2) for yg in (-1.35,1.35))
  envelope=math.sin(math.pi*t)*(1-pin)
  sag=(.16*math.sin(math.pi*v)+.032)*envelope
  broad=.022*math.sin(7*math.pi*v+1.6*t+side*.32)*envelope*math.sin(math.pi*v)
  folds=.011*math.sin(17*math.pi*v+5*t+side*.5)*envelope*(.35+.65*(1-t))
  return (x,y,ground(x,y)+height*t-sag+broad+folds-.018*(1-t)*(1-pin))
 for side in (-1,1):
  tent.grid(lambda t,v:roof(side,t,v),36,64,'canvas')
  # Flat woven seam tapes follow the cloth, with small raised rolled edges.
  for v in (0,.34,.67,1):
   tent.grid(lambda t,u,v=v:tuple(Vector(roof(side,t,min(1,max(0,v+(u-.5)*.007))))+Vector((0,0,.0035))),36,2,'canvas_seam')
   tent.tube([tuple(Vector(roof(side,i/48,v))+Vector((0,0,.004))) for i in range(49)],.0035,'canvas_seam',6)
  tent.tube([roof(side,0,j/64) for j in range(65)],.011,'canvas_seam',8)
 def end(side,t,u,front):
  v=0 if front else 1;y=(2*v-1)*half;outer=side*w*(1-t);inner=side*(.36*(1-t) if front else 0);x=outer*(1-u)+inner*u
  edge=roof(side,t,v);delta=edge[2]-ground(outer,y)-height*t
  fold=.021*math.sin(5*math.pi*u+3*t)*math.sin(math.pi*u)*math.sin(math.pi*t)
  gather=(.060 if front else .030)*math.sin(math.pi*u)*math.sin(math.pi*t)
  return (x,y+(-1 if front else 1)*(gather+fold),ground(x,y)+height*t+delta-.023*math.sin(math.pi*u)*math.sin(math.pi*t))
 for side in (-1,1):
  for front in (True,False):tent.grid(lambda t,u:end(side,t,u,front),36,22,'canvas')
  tent.tube([tuple(Vector(end(side,i/48,1,True))+Vector((0,-.003,0))) for i in range(49)],.010,'canvas_seam',8)
 # Retain the accepted floor, ridge/poles, guys and pegs verbatim.
 protected=[];uv=oldtent.data.uv_layers.active
 for role in ('floor','pole','rope','steel'):
  polys=[p for p in oldtent.data.polygons if oldtent.data.materials[p.material_index].name=='CoveCamp_'+role];used=sorted({i for p in polys for i in p.vertices});lookup={i:j for j,i in enumerate(used)};verts=[(oldtent.data.vertices[i].co.x,-oldtent.data.vertices[i].co.y,oldtent.data.vertices[i].co.z) for i in used];faces=[tuple(lookup[i] for i in reversed(p.vertices)) for p in polys];coords=[[tuple(uv.data[i].uv) for i in reversed(p.loop_indices)] for p in polys];tent.piece(verts,faces,role,coords);protected.extend([dict(role=role)]*len(polys))
 tentobj,roles=tent.finish()
 # Rolled blanket: original placement/straps, recessed ends and visible spiral layers.
 roll=Builder('SM_CoveCamp_Bedroll02');cx,cy=2.8,-1.30;gz=ground(cx,cy);rc=Vector((cx,cy,gz+.60));co,n,i,d=bv.ray_cast(Vector((anchor[0]+cx,-anchor[1]-cy,120)),Vector((0,0,-1)),200);pivot=Vector((cx,-cy,co.z-anchor[2]));q=Vector((0,0,1)).rotation_difference(n)
 def seated(p):
  p=Vector((p[0],-p[1],p[2]));p=pivot+q@(p-pivot)-Vector((0,0,.02));return (p.x,-p.y,p.z)
 nseg=64;v=[];f=[]
 for j in range(33):
  y=-.25+j*.5/32
  for i in range(nseg):
   a=i*math.tau/nseg;rad=.135*(1+.035*math.sin(5*a+y*21));v.append(seated(rc+Vector((rad*math.cos(a),y,rad*math.sin(a)))))
 for j in range(32):
  for i in range(nseg):a=j*nseg+i;b=j*nseg+(i+1)%nseg;f.append((a,b,b+nseg,a+nseg))
 roll.piece(v,f,'bedroll')
 for side in (-1,1):
  # Concave backing avoids a flat cylinder cap while keeping the rolled end closed.
  v=[seated(rc+Vector((0,side*.238,0)))]+[seated(rc+Vector((.132*math.cos(i*math.tau/nseg),side*.248,.132*math.sin(i*math.tau/nseg)))) for i in range(nseg)]
  f=[(0,1+i,1+(i+1)%nseg) if side==1 else (0,1+(i+1)%nseg,1+i) for i in range(nseg)];roll.piece(v,f,'bedroll')
  pts=[]
  for i in range(257):
   t=i/256;a=t*math.tau*3.7;rad=.014+.115*t;pts.append(seated(rc+Vector((rad*math.cos(a),side*(.25+.002*math.sin(a*1.7)),rad*math.sin(a)))))
  roll.tube(pts,.003,'bedroll',6)
 # Original leather straps remain exactly positioned and shaped.
 uv=oldroll.data.uv_layers.active;polys=[p for p in oldroll.data.polygons if oldroll.data.materials[p.material_index].name=='CoveCamp_leather'];used=sorted({i for p in polys for i in p.vertices});lookup={i:j for j,i in enumerate(used)};verts=[(oldroll.data.vertices[i].co.x,-oldroll.data.vertices[i].co.y,oldroll.data.vertices[i].co.z) for i in used];faces=[tuple(lookup[i] for i in reversed(p.vertices)) for p in polys];coords=[[tuple(uv.data[i].uv) for i in reversed(p.loop_indices)] for p in polys];roll.piece(verts,faces,'leather',coords)
 rollobj,rollroles=roll.finish();objects=[tentobj,rollobj]
 # Explicit triangles make exported/source topology reproducible; discard zero-area apex only.
 for o in objects:
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='BEAUTY');bad=[f for f in bm.faces if f.calc_area()<1e-12]
  if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
  bm.to_mesh(o.data);bm.free();o.data.update()
 # Save a standalone source scene, never a stale full-world replacement.
 crate=oldcrate.copy();crate.data=oldcrate.data.copy();crate.name='Camp02_Crate_reference_only';collection.objects.link(crate)
 # Scene-library partial writes crash in this Blender build. Isolate in memory,
 # then use the normal save operator; never write back to the full source path.
 active=bpy.context.scene;active.collection.children.link(collection);keep={tentobj,rollobj,crate}
 for o in list(bpy.data.objects):
  if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
 for sc in list(bpy.data.scenes):
  if sc!=active:bpy.data.scenes.remove(sc)
 active.name='CampGeometry02';bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True);assert len(bpy.context.scene.objects)==3
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);assert sha(SOURCE)==SOURCE_SHA
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1;bpy.context.preferences.filepaths.save_version=0
 exports={};assets=[]
 for name in ('SM_CoveCamp_Tent02','SM_CoveCamp_Bedroll02'):
  o=bpy.data.objects['Island02_Camp_'+name];o.data.calc_loop_triangles();coords=np.array([v.co[:] for v in o.data.vertices],dtype=np.float32);tri=np.array([t.vertices[:] for t in o.data.loop_triangles],dtype=np.int32);mi=np.array([t.material_index for t in o.data.loop_triangles],dtype=np.int32);uv=np.array([[o.data.uv_layers.active.data[i].uv[:] for i in t.loops] for t in o.data.loop_triangles],dtype=np.float32)
  np.savez_compressed(H/(name+'.npz'),vertices_cm=coords*np.array([100,-100,100],dtype=np.float32),triangles=tri,material_indices=mi,corner_uv=uv)
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;location=o.location.copy();o.location=(0,0,0);o.data.vertices.foreach_set('co',(coords*100).ravel());o.data.update();bpy.context.scene.unit_settings.scale_length=.01
  path=H/(name+'.fbx');bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  o.data.vertices.foreach_set('co',coords.ravel());o.data.update();o.location=location;bpy.context.scene.unit_settings.scale_length=1;exports[name]=dict(fbx=str(path),sha256=sha(path),triangles=len(tri),vertices=len(coords),material_slots=[m.name for m in o.data.materials]);assets.append(o)
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 for name,row in exports.items():
  o=bpy.data.objects['Island02_Camp_'+name];expected=np.load(H/(name+'.npz'));actual=np.array([v.co[:] for v in o.data.vertices],dtype=np.float32)*np.array([100,-100,100],dtype=np.float32);assert np.array_equal(actual,expected['vertices_cm']);o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==row['triangles']
 assert sha(SOURCE)==SOURCE_SHA
 r=dict(result='CAMP02_SOURCE_SAVED_REOPENED_EXPORTED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent=str(SOURCE),parent_sha256=SOURCE_SHA,exports=exports,anchor_m=anchor,objects=len(bpy.context.scene.objects),protected_floor_pole_rope_peg_faces=len(protected),standalone_source=True,production_promoted=False,whole_goal_accepted=False);write('source-manifest.json',r);return r
def close():
 assert (H/'source-manifest.json').exists();assert not bpy.data.is_dirty;assert sha(SOURCE)==SOURCE_SHA;r=dict(result='CAMP02_SOURCE_CLOSED',pid=os.getpid(),source=str(bpy.data.filepath),clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
