"""Source terrain inspection and linked accepted-tree placement authoring via Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,gzip,hashlib,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001');SOURCE=P/'DriftwoodCove_ShorelineForm01.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def inspect():
 assert sha(SOURCE)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1]
 bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());groups=read(H/'groups.json');existing=[]
 for g in groups:
  for t in g['transforms']:
   dx=t[0]-234000;dy=t[1]-312000;existing.append([(.8*dx-.6*dy)/100,(.6*dx+.8*dy)/100,t[2]/100,0 if 'small_tree' in g['label'] else 1])
 existing=np.asarray(existing);grid=[]
 for x in np.arange(-155,156,3):
  for y in np.arange(-10,326,3):
   co,n,i,d=bvh.ray_cast(Vector((float(x),-float(y),130)),Vector((0,0,-1)),140)
   if co is None or co.z<25:continue
   nearest=float(np.linalg.norm(existing[existing[:,3]==1,:2]-[x,y],axis=1).min())
   grid.append(dict(x=float(x),y=float(y),z=co.z,normal_z=n.z,nearest_tree_m=nearest,material=int(o.data.polygons[i].material_index)))
 write('terrain-coverage.json',grid)
 r=dict(result='CURRENT_UPPER_TERRAIN_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=sha(SOURCE),existing_plants=len(existing),mature_trees=int(existing[:,3].sum()),upper_grid_samples=len(grid),plantable_samples=sum(r['normal_z']>=.65 for r in grid),bare_plantable_samples=sum(r['normal_z']>=.65 and r['nearest_tree_m']>5.3 for r in grid),clean=not bpy.data.is_dirty)
 bpy._aaa64_canopy=dict(bvh=bvh,existing=existing,terrain=o);write('source-inspection.json',r);return r
def author():
 s=bpy._aaa64_canopy;c=read(H/'config.json');target=H/'DriftwoodCove_CanopyFill01.blend';assert not target.exists() and not bpy.data.is_dirty
 bvh=s['bvh'];existing=s['existing'];mature=existing[existing[:,3]==1,:2];small=existing[existing[:,3]==0,:2]
 def ground(x,y):
  co,n,face,d=bvh.ray_cast(Vector((x,-y,130)),Vector((0,0,-1)),140)
  return (co.z,n.z,face) if co is not None else None
 # Low-discrepancy candidates with a fixed ordering; no random state or source edits.
 candidates=[];reject={};prisms=read(H.with_name('canopy-v026')/'authoring-config.json')['protected_prisms_m']
 def drop(k):reject[k]=reject.get(k,0)+1
 for i in range(c['candidate_count']):
  q=i+c['seed'];x=-155+310*((q*.7548776662466927)%1);y=-10+336*((q*.5698402909980532)%1);hit=ground(x,y)
  if not hit or hit[0]<c['minimum_height_m'] or hit[1]<c['minimum_normal_z']:drop('height_or_slope');continue
  r=c['root_radius_m'];feet=[ground(x+dx,y+dy) for dx,dy in [(r,0),(-r,0),(0,r),(0,-r)]]
  if not all(feet):drop('unsupported_root');continue
  relief=max(f[0] for f in feet)-min(f[0] for f in feet)
  if relief>c['maximum_root_relief_m'] or min(f[0] for f in feet)<hit[0]-c['root_sink_m']:drop('root_relief');continue
  near=float(np.linalg.norm(mature-[x,y],axis=1).min())
  if near<c['minimum_existing_distance_m'] or float(np.linalg.norm(small-[x,y],axis=1).min())<c['minimum_small_plant_distance_m']:drop('existing_plant');continue
  candidates.append(dict(id=i,x=x,y=y,z=hit[0]-c['root_sink_m'],normal_z=hit[1],ground_z=hit[0],root_relief_m=relief,nearest_existing_m=near))
 # Start near existing woodland and bridge outward, avoiding detached geometric rows.
 candidates.sort(key=lambda r:(int(r['nearest_existing_m']/8),r['id']))
 selected=[]
 for row in candidates:
  if any(math.hypot(row['x']-a['x'],row['y']-a['y'])<c['minimum_new_distance_m'] for a in selected):continue
  selected.append(row)
  if len(selected)>=c['maximum_additions']:break
 assert len(selected)>=150,len(selected)
 # A source cannot link to itself. Start an empty derivative only after the
 # read-only terrain analysis; the accepted master is never saved.
 bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
 scene=bpy.context.scene;scene.name=c['name']
 # Link the accepted terrain and six exact accepted meshes; never copy old canopy proxies.
 with bpy.data.libraries.load(str(SOURCE),link=True) as (src,dst):dst.objects=['SM_Island02_Continuous69']
 terrain=dst.objects[0];scene.collection.objects.link(terrain);prototypes={};dependencies={str(SOURCE):sha(SOURCE)}
 for variant in c['variants']:
  folder=H.with_name('twig-continuity-v001')/('SM_Island02_'+variant);manifest=read(folder/'manifest.json');path=folder/'DriftwoodCove_TwigContinuity01.blend';assert sha(path)==manifest['blend_sha256'];name=manifest['lods'][0]['name']
  with bpy.data.libraries.load(str(path),link=True) as (src,dst):dst.objects=[name]
  obj=dst.objects[0];assert obj is not None;prototypes[variant]=(obj,manifest);dependencies[str(path)]=sha(path)
 groups=read(H/'groups.json');placements=[]
 for index,row in enumerate(selected):
  variant=c['variants'][row['id']%len(c['variants'])];prototype,manifest=prototypes[variant];bounds=np.asarray(manifest['lods'][0]['bounds_unreal_cm'])/100
  height=c['height_range_m'][0]+(c['height_range_m'][1]-c['height_range_m'][0])*((row['id']*.38196601125)%1);scale=height/(bounds[1,2]-bounds[0,2]);sc=[scale*c['width_multiplier'],scale*c['width_multiplier'],scale];yaw=(row['id']*137.50776405)%360
  a=math.radians(yaw);rot=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);corners=np.array([[xx,yy] for xx in bounds[:,0] for yy in bounds[:,1]])*sc[:2];corners=corners@rot.T+np.array([row['x'],row['y']]);lo=[*corners.min(0),row['z']+bounds[0,2]*scale];hi=[*corners.max(0),row['z']+bounds[1,2]*scale]
  assert not any(all(lo[k]<=p['high'][k] and hi[k]>=p['low'][k] for k in range(3)) for p in prisms)
  obj=bpy.data.objects.new('CanopyFill01_%04d'%index,prototype.data);scene.collection.objects.link(obj);obj.location=(row['x'],-row['y'],row['z']);obj.rotation_euler.z=-a;obj.scale=sc
  native=next(g for g in groups if g['mesh'].split('.')[-1]==prototype.name);obj['native_component']=native['component'];obj['placement_id']=index
  placements.append(dict(row,index=index,variant=variant,component=native['component'],mesh=native['mesh'],location_m=[row['x'],row['y'],row['z']],yaw_deg=yaw,scale=sc,bounds_m=[lo,hi]))
 for old in list(bpy.data.scenes):
  if old!=scene:bpy.data.scenes.remove(old)
 for old in list(bpy.data.objects):
  if old.name not in scene.objects and old.library is None:bpy.data.objects.remove(old,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 for row in placements:
  obj=bpy.data.objects['CanopyFill01_%04d'%row['index']];assert max(abs(obj.location[k]-[row['x'],-row['y'],row['z']][k]) for k in range(3))<.0001
 assert not bpy.data.is_dirty and len(bpy.context.scene.objects)==len(placements)+1
 for p,digest in dependencies.items():assert sha(p)==digest
 r=dict(result='CANOPY_FILL_SOURCE_SAVED_REOPENED',source=str(target),source_sha256=sha(target),pid=os.getpid(),added_plants=len(placements),existing_plants=1162,config_sha256=sha(H/'config.json'),linked_dependencies=dependencies,rejected=reject,candidates=len(candidates),placements=placements,original_source_unchanged=True,native_accepted=False)
 write('source-manifest.json',r);return {k:v for k,v in r.items() if k!='placements'}
def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),source=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='CANOPY_SOURCE_OWNER_CLOSED',pid=os.getpid())
