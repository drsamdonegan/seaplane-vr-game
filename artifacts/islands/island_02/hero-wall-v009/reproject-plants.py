"""Reproject only affected plants to supported nearby rim positions in the hero source."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,copy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/hero-wall-v009'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 parent=ROOT/'artifacts/islands/island_02/hero-wall-v008/DriftwoodCove_HeroWall.blend';assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
 assert sha(parent)=='00f744d211340b283ed858a05164eac402bf243e274bfbe6dc448769c077e00b'
 canonical=json.loads((ROOT/'artifacts/islands/island_02/canopy-v018/manifest.json').read_text());rows=copy.deepcopy(canonical['placements']);p=json.loads((ROOT/'scripts/game/new_island_canopy_v18.json').read_text());q=p['distribution'];trees=[]
 for o in bpy.data.objects:
  if o.name.startswith('SM_Island02_'):
   box=np.array([tuple(x.co) for x in o.data.vertices]);trees.append((o.name,box.min(0),box.max(0),BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
 def ground(x,y):
  hits=[]
  for name,lo,hi,bvh in trees:
   if not(lo[0]-.001<=x<=hi[0]+.001 and lo[1]-.001<=-y<=hi[1]+.001):continue
   point,normal,face,d=bvh.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
   if point is not None:hits.append((point.z,normal.z,name))
  return max(hits) if hits else None
 def support(x,y):
  g=ground(x,y)
  if not g or g[0]<q['minimum_height_m'] or g[1]<q['minimum_normal_z']:return None
  feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
  if not all(feet):return None
  relief=max(f[0] for f in feet)-min(f[0] for f in feet)
  return (*g,relief) if relief<=q['maximum_root_relief_m'] else None
 changes=[];initial_failures=[]
 for row in rows:
  x,y,z=row['location_m'];old=copy.deepcopy(row);g=support(x,y)
  if g and abs(g[0]-row['ground_z_m'])<.0001:continue
  initial_failures.append({'id':row['id'],'support':g,'previous_ground_z_m':row['ground_z_m']})
  a=math.atan2(y-161.16,x);radial=np.array([math.cos(a),math.sin(a)]);tangent=np.array([-radial[1],radial[0]]);best=None;counters={"samples":0,"support":0,"height":0,"spacing":0};available=[]
  for dr in np.arange(-2,14.01,.4):
   for dt in np.arange(-6,6.01,.4):
    move=dr*radial+dt*tangent;xy=np.array([x,y])+move;distance=float(move@move)
    if best and distance>=best[0]:continue
    counters["samples"]+=1;candidate=support(*xy)
    if candidate:counters["support"]+=1;available.append([float(xy[0]),float(xy[1]),*candidate])
    if not candidate:continue
    counters['height']+=1
    if any(other['id']!=row['id'] and math.hypot(xy[0]-other['location_m'][0],xy[1]-other['location_m'][1])<q['spacing_factor']*(row['radius_m']+other['radius_m']) for other in rows):continue
    counters["spacing"]+=1
    cost=distance+3*(candidate[0]-old['ground_z_m'])**2
    if best is None or cost<best[0]:best=(cost,xy,candidate)
  if best is None:
   (OUT/'search-failure.json').write_text(json.dumps({'id':row['id'],'row':old,'counters':counters,'supported_candidates':available},indent=2)+chr(10))
   raise RuntimeError(('No qualified local rim position',row['id'],counters))
  _,xy,g=best;new=[float(xy[0]),float(xy[1]),g[0]-q['root_sink_m']];delta=np.array(new)-old['location_m'];row.update(location_m=new,ground_z_m=g[0],ground_mesh=g[2],root_relief_m=g[3],bounds_m=(np.array(old['bounds_m'])+delta).tolist())
  assert not any(all(row['bounds_m'][0][i]<=pr['high'][i] and row['bounds_m'][1][i]>=pr['low'][i] for i in range(3)) for pr in p['protected_prisms_m'])
  o=bpy.data.objects['Island02_Tree_%04d'%row['id']];assert int(o['island02_placement_id'])==row['id'];assert np.max(np.abs(np.array(o.location)-np.array([x,-y,z])))<.0001;o.location=(new[0],-new[1],new[2]);changes.append({'id':row['id'],'before':old,'after':copy.deepcopy(row),'delta_m':delta.tolist()})
 # Full recheck uses the moved arrangement and the unchanged criteria.
 failed=[]
 for row in rows:
  g=support(*row['location_m'][:2])
  if not g or abs(g[0]-row['ground_z_m'])>=.0001:failed.append(row['id'])
 assert not failed and len(rows)==822 and len(bpy.data.objects)==840
 source=OUT/'DriftwoodCove_HeroWall.blend';assert not source.exists();bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 for row in rows:
  o=bpy.data.objects['Island02_Tree_%04d'%row['id']];assert np.max(np.abs(np.array(o.location)-np.array(row['location_m'])*[1,-1,1]))<.0001
 report={'result':'HERO_SOURCE_WITH_SUPPORTED_PLANTS','source_sha256':sha(source),'parent_geometry_sha256':sha(parent),'count':822,'counts':canonical['counts'],'placements':rows,'changes':changes,'initial_failures':initial_failures,'failed_roots':failed,'source_reopened_exact':True,'retention_ready':False,'criteria':q}
 (OUT/'manifest.json').write_text(json.dumps({'result':'DENSE_HERO_WITH_SUPPORTED_PLANTS','source_sha256':sha(source),'parent_sha256':sha(parent),'author_sha256':sha(Path(__file__)),'objects':len(bpy.data.objects),'retention_ready':False},indent=2)+chr(10))
 (OUT/'plant-manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return {k:v for k,v in report.items() if k not in ('placements','changes','criteria','initial_failures')}|{'reprojected_plants':len(changes),'reprojected_ids':[r['id'] for r in changes]}
