"""Reproject only affected plants to supported nearby rim positions in the wider shoulder source."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,copy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v020'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def _run():
 parent=ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend';assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
 assert sha(parent)=='2199fd6b603fe178d826dc1ec92ba9fa709888e74d224b8654b42756e81c53ab'
 import runpy
 geometry_directory=ROOT/'artifacts/islands/island_02/rim-v019'
 pins={'geometry.py': '020d29d9964c89956c602421fef82099d18a1a5f52c3659327e2e92b67d69539', 'config.json': '518f434102dd682a35d8f6af7d3f11966dd94a24ba00ff3aafa89b085e4cb245', 'rim-surfaces.npz': 'd3fed01d92f941f0fac45d7478c95491be43d58a5f8ffb15e12e736c56a44cf1', 'temporary-proof.json': 'f50bfd03d1c61c7323169564da5934b7a949bd4caa7445f644631d26388bfba9'}
 for name,pin in pins.items():assert sha(geometry_directory/name)==pin
 proof=json.loads((geometry_directory/'temporary-proof.json').read_text());assert not any(r['proper_intersections'] for r in proof['records'])
 G=runpy.run_path(str(geometry_directory/'geometry.py'));checked=np.load(geometry_directory/'rim-surfaces.npz');geometry_records=[]
 for name in [G['P']['target']]:
  o=bpy.data.objects[name];r=G['modify'](o.data);assert r['closed'] and r['normals_pass']
  assert np.array_equal(np.array([tuple(v.co) for v in o.data.vertices],np.float32),checked[name+'_vertices_m'])
  assert np.array_equal(np.array([tuple(f.vertices) for f in o.data.polygons],np.int32),checked[name+'_triangles'])
  geometry_records.append(dict(name=name,**r))
 canonical=json.loads((ROOT/'artifacts/islands/island_02/canopy-v019/manifest.json').read_text());rows=copy.deepcopy(canonical['placements']);p=json.loads((ROOT/'artifacts/islands/island_02/canopy-v019/authoring-config.json').read_text());q=p['distribution'];trees=[]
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
 import runpy
 A=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v028/author-qualified-source.py'))['signature']
 def snapshot():
  cache={};data={}
  for obj in bpy.data.objects:
   key=obj.data.as_pointer()
   if key not in cache:cache[key]=A(obj)
   data[obj.name]=dict(cache[key],matrix=[list(r) for r in obj.matrix_world])
  return data
 before=snapshot()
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
 # Full source contract: all geometry/materials, all orientation/scale, all protected bounds and spacing.
 bpy.context.view_layer.update();after=snapshot()
 for name,b in before.items():
  a=after[name]
  assert {k:v for k,v in a.items() if k!='matrix'}=={k:v for k,v in b.items() if k!='matrix'}
  assert np.array_equal(np.array(a['matrix'])[:3,:3],np.array(b['matrix'])[:3,:3])
  if not name.startswith('Island02_Tree_'):assert a==b
 xy=np.array([r['location_m'][:2] for r in rows]);radii=np.array([r['radius_m'] for r in rows]);dist=np.linalg.norm(xy[:,None,:]-xy[None,:,:],axis=2);gap=dist-q['spacing_factor']*(radii[:,None]+radii[None,:]);gap[np.diag_indices_from(gap)]=np.inf
 assert float(gap.min())>=-0.0001
 for row in rows:
  assert not any(all(row['bounds_m'][0][i]<=pr['high'][i] and row['bounds_m'][1][i]>=pr['low'][i] for i in range(3)) for pr in p['protected_prisms_m'])
 source=OUT/'DriftwoodCove_Rim.blend';assert not source.exists();bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and snapshot()==after
 for row in rows:
  o=bpy.data.objects['Island02_Tree_%04d'%row['id']];assert np.max(np.abs(np.array(o.location)-np.array(row['location_m'])*[1,-1,1]))<.0001
 report={'result':'RIM_SOURCE_WITH_SUPPORTED_PLANTS','source_sha256':sha(source),'baseline_canopy_sha256':sha(parent),'geometry_recipe_pins':pins,'geometry_records':geometry_records,'count':822,'counts':canonical['counts'],'placements':rows,'changes':changes,'initial_failures':initial_failures,'failed_roots':failed,'source_reopened_exact':True,'all_geometry_materials_orientation_scale_unchanged':True,'full_spacing_margin_m':float(gap.min()),'full_protected_prisms_clear':True,'retention_ready':False,'criteria':q}
 (OUT/'manifest.json').write_text(json.dumps({'result':'RIM_WITH_SUPPORTED_PLANTS','source_sha256':sha(source),'baseline_canopy_sha256':sha(parent),'geometry_recipe_pins':pins,'author_sha256':sha(Path(__file__)),'objects':len(bpy.data.objects),'retention_ready':False},indent=2)+chr(10))
 (OUT/'plant-manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return {k:v for k,v in report.items() if k not in ('placements','changes','criteria','initial_failures')}|{'reprojected_plants':len(changes),'reprojected_ids':[r['id'] for r in changes]}


def run():
 try:return _run()
 except Exception:
  bpy.ops.wm.open_mainfile(filepath=str(ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'),use_scripts=False,load_ui=False)
  raise
