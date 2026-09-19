"""Source-authored submerged limestone clusters; run only through Blender MCP."""
from pathlib import Path
import bpy,json,numpy as np,hashlib,os,runpy,gzip,math
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('beach-grass-v001')/'DriftwoodCove_BeachGrass01.blend'
BASE='a492731461a0c40343563a5bdf8b3dbd8ee412a4f188572b3115b0678846e80d'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);terrain=bpy.data.objects['SM_Island02_Continuous69'];assert list(terrain.location)==[0,0,0] and list(terrain.scale)==[1,1,1];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rows=[];meshes={}
 for x in range(-90,91,3):
  for y in range(55,251,3):
   co,n,i,d=bv.ray_cast(Vector((x,-y,0.05)),Vector((0,0,-1)),16)
   if co is not None:rows.append(dict(x=x,y=y,z=co.z,normal_z=n.z,material=terrain.data.polygons[i].material_index))
 for o in bpy.context.scene.objects:
  if o.type!='MESH' or not any(k in o.name.lower() for k in ('rock','pebble','scatter','talus')) or o.data.name in meshes:continue
  m=o.data;pts=np.array([list(v.co) for v in m.vertices]);m.calc_loop_triangles();meshes[m.name]=dict(object=o.name,triangles=len(m.loop_triangles),bounds=[pts.min(0).tolist(),pts.max(0).tolist()],materials=[m.name for m in m.materials],dimensions=list(o.dimensions))
 write('shelf-survey.json',rows);write('source-meshes.json',meshes);report=dict(result='REEF_SHELF_CURRENT_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),terrain_materials=[m.name for m in terrain.data.materials],survey_samples=len(rows),candidate_meshes=meshes,clean=not bpy.data.is_dirty);write('source-inspection.json',report);return report

def protected():
 helper=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name.startswith('Island02_ReefShelf_'):continue
  key=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and key not in cache:cache[key]=helper(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(key),matrix=[list(r) for r in o.matrix_world],materials=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],parent=o.parent.name if o.parent else None)
 return rows

def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 cfg=json.loads((H/'recipe.json').read_text());target=H/cfg['source'];assert not target.exists()
 before=protected();assert len(before)==7910;(H/'source-protected.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 meshes={str(i):bpy.data.meshes['CovePebble_'+str(i)] for i in range(4)}
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 collection=bpy.data.collections.new('Island02 submerged limestone shelf');bpy.context.scene.collection.children.link(collection)
 rng=np.random.default_rng(cfg['seed']);rows=[];rejections={};occupied={};mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
 def reject(k):rejections[k]=rejections.get(k,0)+1
 for attempt in range(cfg['attempts']):
  x=float(rng.uniform(*cfg['x_bounds']));y=float(rng.uniform(*cfg['y_bounds']));width=float(rng.uniform(*cfg['stone_width_m']));radius=width*.7
  if abs(x)<cfg['route_half_width_m']+radius or ((x-cfg['turn_centre'][0])/(cfg['turn_radii'][0]+radius))**2+((y-cfg['turn_centre'][1])/(cfg['turn_radii'][1]+radius))**2<1:reject('protected_route');continue
  co,n,i,d=bv.ray_cast(Vector((x,-y,.05)),Vector((0,0,-1)),8)
  if co is None or terrain.data.polygons[i].material_index not in (1,3) or not(-cfg['depth_bounds_m'][1]<co.z<-cfg['depth_bounds_m'][0] and n.z>cfg['minimum_normal_z']):reject('surface');continue
  field=.5+.25*math.sin(x*.32+y*.19)+.18*math.sin(x*.71-y*.29)+.1*math.sin(x*1.23+y*.83)
  if field<.37 or rng.random()>field*.9:reject('cluster_gaps');continue
  cell=(math.floor(x/2),math.floor(y/2));overlap=False
  for dx in range(-2,3):
   for dy in range(-2,3):
    for px,py,pr in occupied.get((cell[0]+dx,cell[1]+dy),[]):
     if (px-x)**2+(py-y)**2<(radius+pr+.08)**2:overlap=True
  if overlap:reject('spacing');continue
  variant=str(int(rng.integers(0,4)));sc=[width/.285,width/.235*float(rng.uniform(.65,.95)),width*float(rng.uniform(.28,.46))/.127]
  yaw=float(rng.uniform(-math.pi,math.pi));q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw);location=co-n*(.065*sc[2]*cfg['burial_fraction'])
  pts=[location+q@Vector((v.co.x*sc[0],v.co.y*sc[1],v.co.z*sc[2])) for v in meshes[variant].vertices]
  if max(p.z for p in pts)>-cfg['minimum_submergence_m']:reject('submergence');continue
  heights=[]
  for p in pts:
   hc,hn,hi,hd=bv.ray_cast(Vector((p.x,p.y,.05)),Vector((0,0,-1)),8)
   if hc is not None:heights.append(p.z-hc.z)
  if len(heights)!=len(pts) or min(heights)>-.015 or max(heights)<.025:reject('seabed_contact');continue
  obj=bpy.data.objects.new('Island02_ReefShelf_'+str(len(rows)).zfill(5),meshes[variant]);collection.objects.link(obj);obj.location=location;obj.rotation_mode='QUATERNION';obj.rotation_quaternion=q;obj.scale=sc
  occupied.setdefault(cell,[]).append((x,y,radius));nq=(mirror@q.to_matrix()@mirror).to_quaternion()
  rows.append(dict(name=obj.name,kind='submerged_limestone',variant=variant,position_m=[location.x,-location.y,location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=list(obj.scale),terrain_face=i,terrain_material=terrain.data.polygons[i].material_index,contact_height_m=co.z,signed_surface_range_m=[min(heights),max(heights)],highest_vertex_m=max(p.z for p in pts),radius_m=radius))
 assert 100<len(rows)<1500,len(rows)
 assert protected()==before
 write('placements.json',dict(rows=rows,counts={v:sum(r['variant']==v for r in rows) for v in meshes},rejections=rejections,config=cfg))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==before
 for r in rows:
  o=bpy.data.objects[r['name']];assert max(abs(a-b) for a,b in zip([o.location.x,-o.location.y,o.location.z],r['position_m']))<1e-6;assert max(abs(a-b) for a,b in zip(o.scale,r['scale']))<1e-6
 report=dict(result='REEF_SHELF_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,placements_sha256=sha(H/'placements.json'),stones=len(rows),protected_objects=7910,protected_exact=True,objects=len(bpy.context.scene.objects),highest_vertex_m=max(r['highest_vertex_m'] for r in rows),maximum_exposed_height_m=max(r['signed_surface_range_m'][1] for r in rows),clean=not bpy.data.is_dirty,whole_goal_accepted=False)
 write('source-manifest.json',report);return report

def close():
 assert not bpy.data.is_dirty
 report=dict(result='REEF_SHELF_BLENDER_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',report)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return report
