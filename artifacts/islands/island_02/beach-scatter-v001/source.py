"""Beach scatter authored on the current ShoreFinish source through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip,math
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shore-finish-v001')/'DriftwoodCove_ShoreFinish01.blend'
BASE='90f27c6cd901ce309cb46ff909b2a3337c49d741dcc56409474f16a3dfb2f63d'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def oldrows():return [r for r in json.loads((H.with_name('ground-dressing-v001')/'placements-retained.json').read_text())['rows'] if r['kind']=='pebble']
def mesh_sig(m):
 d=hashlib.sha256()
 for c,k,n,t in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'material_index',1,np.int32),(m.corner_normals,'vector',3,np.float32)]+[(uv.data,'uv',2,np.float32) for uv in m.uv_layers]:
  a=np.empty(len(c)*n,t);c.foreach_get(k,a);d.update(a.tobytes())
 return d.hexdigest()
def protected():
 old={r['name'] for r in oldrows()};cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name in old or o.name.startswith('Island02_BeachScatter_'):continue
  sig=None
  if o.type=='MESH':
   k=o.data.as_pointer()
   if k not in cache:cache[k]=mesh_sig(o.data)
   sig=cache[k]
  rows[o.name]=dict(type=o.type,mesh=sig,matrix=[list(r) for r in o.matrix_world],parent=o.parent.name if o.parent else None)
 return rows
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1]
 bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());survey=[]
 for x in range(-42,43,6):
  samples=[]
  for y in range(210,249,2):
   co,n,i,d=bv.ray_cast(Vector((x,-y,5)),Vector((0,0,-1)),12)
   samples.append(dict(y=y,z=None if co is None else co.z,normal_z=None if co is None else n.z,material=None if co is None else o.data.polygons[i].material_index))
  survey.append(dict(x=x,samples=samples))
 old=oldrows();assert len(old)==393
 for r in old:
  ob=bpy.data.objects[r['name']];assert max(abs(ob.location[i]-[r['position_m'][0],-r['position_m'][1],r['position_m'][2]][i]) for i in range(3))<1e-5
 facts=dict(result='BEACH_SCATTER1_CURRENT_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),terrain_mesh_sha256=mesh_sig(o.data),terrain_materials=[m.name for m in o.data.materials],pebbles=len(old),pebble_meshes={r['variant']:bpy.data.objects[r['name']].data.name for r in old},survey=survey)
 write('source-inspection.json',facts);return {k:v for k,v in facts.items() if k!='survey'}

def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 cfg=json.loads((H/'recipe.json').read_text());target=H/cfg['source'];assert not target.exists()
 before=protected();(H/'source-protected.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 old=oldrows();meshes={r['variant']:bpy.data.objects[r['name']].data for r in old}
 mesh_hash={v:mesh_sig(m) for v,m in meshes.items()}
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 for r in old:bpy.data.objects.remove(bpy.data.objects[r['name']],do_unlink=True)
 collection=bpy.data.collections.new('Island02 graded beach pebbles');bpy.context.scene.collection.children.link(collection)
 rng=np.random.default_rng(cfg['seed']);rows=[];rejections={};occupied={};mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
 def reject(k):rejections[k]=rejections.get(k,0)+1
 for attempt in range(cfg['attempts']):
  x=float(rng.uniform(-44,38));y=float(rng.uniform(208,246))
  if abs(x)<cfg['route_half_width_m'] or ((x-14)/6)**2+((y-234)/6)**2<1:reject('route_or_camp');continue
  co,n,i,d=bv.ray_cast(Vector((x,-y,5)),Vector((0,0,-1)),12)
  if co is None or terrain.data.polygons[i].material_index!=1 or not(.28<co.z<2.62 and n.z>.935):reject('surface');continue
  # Continuous density follows the beach gradient, with broad irregular variation.
  field=.5+.22*math.sin(x*.31+y*.17)+.14*math.sin(x*.83-y*.43)+.09*math.sin(x*1.57+y*1.1)
  back=max(0,min(1,(co.z-.3)/1.8));prob=.18+.42*back+.25*field
  if rng.random()>prob:reject('density');continue
  u=float(rng.random());scale=float(rng.uniform(.16,.42) if u<.64 else rng.uniform(.43,.9) if u<.96 else rng.uniform(.95,1.75))
  if co.z<.75:scale*=.75
  sc=[scale*float(rng.uniform(.8,1.3)),scale,scale*float(rng.uniform(.65,1.05))]
  radius=.145*max(sc[0],sc[1]);cell=(math.floor(x/.5),math.floor(y/.5));overlap=False
  for dx in range(-2,3):
   for dy in range(-2,3):
    for px,py,pr in occupied.get((cell[0]+dx,cell[1]+dy),[]):
     if (px-x)**2+(py-y)**2<(radius+pr+.012)**2:overlap=True
  if overlap:reject('spacing');continue
  variant=str(int(rng.integers(0,4)));yaw=float(rng.uniform(-math.pi,math.pi));q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw)
  burial=.016*sc[2];location=co-n*burial
  obj=bpy.data.objects.new('Island02_BeachScatter_'+str(len(rows)).zfill(5),meshes[variant]);collection.objects.link(obj);obj.location=location;obj.rotation_mode='QUATERNION';obj.rotation_quaternion=q;obj.scale=sc
  # Validate geometry crosses the actual current sand surface, not just a pivot.
  heights=[]
  for v in obj.data.vertices:
   p=location+q@Vector((v.co.x*sc[0],v.co.y*sc[1],v.co.z*sc[2]));hc,hn,hi,hd=bv.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)),12)
   if hc is not None:heights.append(p.z-hc.z)
  if not heights or min(heights)>0 or max(heights)<.001:
   bpy.data.objects.remove(obj,do_unlink=True);reject('surface_intersection');continue
  occupied.setdefault(cell,[]).append((x,y,radius));nq=(mirror@q.to_matrix()@mirror).to_quaternion()
  rows.append(dict(name=obj.name,kind='pebble',variant=variant,position_m=[location.x,-location.y,location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=sc,normal=[n.x,-n.y,n.z],terrain_face=i,terrain_material=1,contact_height_m=co.z,signed_surface_range_m=[min(heights),max(heights)],radius_m=radius))
 assert 1000<len(rows)<6500,len(rows)
 assert protected()==before and {v:mesh_sig(m) for v,m in meshes.items()}==mesh_hash
 write('placements.json',dict(seed=cfg['seed'],rows=rows,counts={v:sum(r['variant']==v for r in rows) for v in meshes},rejections=rejections,route_half_width_m=cfg['route_half_width_m'],camp_exclusion='6m radius around (14,234)',surface=BASE))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert protected()==before
 for r in rows:
  o=bpy.data.objects[r['name']];assert mesh_sig(o.data)==mesh_hash[r['variant']]
  assert max(abs(o.location[i]-[r['position_m'][0],-r['position_m'][1],r['position_m'][2]][i]) for i in range(3))<1e-5
 write('source-manifest.json',dict(result='BEACH_SCATTER1_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,placements_sha256=sha(H/'placements.json'),pebbles=len(rows),removed_old_pebbles=len(old),protected_objects=len(before),protected_objects_exact=True,mesh_hashes=mesh_hash,terrain_sha256=mesh_sig(bpy.data.objects['SM_Island02_Continuous69'].data),objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty,whole_goal_accepted=False))
 return json.loads((H/'source-manifest.json').read_text())

def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),path=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='BEACH_SCATTER1_BLENDER_CLOSED',pid=os.getpid())

def verify_saved():
 record=json.loads((H/'source-manifest.json').read_text());path=Path(record['source']);assert sha(path)==record['sha256'];bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 before=json.loads(gzip.decompress((H/'source-protected.json.gz').read_bytes()));assert protected()==before
 rows=json.loads((H/'placements.json').read_text())['rows'];mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)));errors=dict(position=0,quaternion=0,scale=0);mesh_cache={}
 for r in rows:
  o=bpy.data.objects[r['name']];nq=(mirror@o.rotation_quaternion.to_matrix()@mirror).to_quaternion();q=[nq.x,nq.y,nq.z,nq.w];old=r['quaternion_xyzw'];errors['quaternion']=max(errors['quaternion'],min(max(abs(a-b) for a,b in zip(q,old)),max(abs(a+b) for a,b in zip(q,old))))
  errors['position']=max(errors['position'],max(abs(a-b) for a,b in zip([o.location.x,-o.location.y,o.location.z],r['position_m'])));errors['scale']=max(errors['scale'],max(abs(a-b) for a,b in zip(o.scale,r['scale'])))
  if r['variant'] not in mesh_cache:mesh_cache[r['variant']]=mesh_sig(o.data)
 assert max(errors.values())<1e-6 and mesh_cache==record['mesh_hashes'];assert not bpy.data.is_dirty
 proof=dict(result='BEACH_SCATTER1_FRESH_SOURCE_POSES_VERIFIED',pid=os.getpid(),sha256=record['sha256'],pebbles=len(rows),errors=errors,protected_objects=len(before),protected_exact=True);write('source-reopened.json',proof);return proof
