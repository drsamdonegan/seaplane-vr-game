"""Independent complete source and root readback after the supported candidate reopened."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
 source=OUT/'DriftwoodCove_LagoonComposition.blend';parent=ROOT/'artifacts/islands/island_02/canopy-v024/DriftwoodCove_Canopy.blend'
 assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 A=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))['signature']
 def snapshot():
  cache={};result={}
  for o in bpy.data.objects:
   key=o.data.as_pointer()
   if key not in cache:cache[key]=A(o)
   result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
  return result
 candidate=snapshot();trees=[]
 for o in bpy.data.objects:
  if o.name.startswith('SM_Island02_'):trees.append((o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
 assert len(trees)==18
 def ground(x,y):
  hits=[]
  for name,tree in trees:
   point,normal,face,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
   if point is not None:hits.append((point.z,normal.z,name))
  return max(hits) if hits else None
 plants=json.loads((ROOT/'artifacts/islands/island_02/canopy-v024/manifest.json').read_text());moves={};p=json.loads((ROOT/'artifacts/islands/island_02/canopy-v024/authoring-config.json').read_text());q=p['distribution'];roots=[];failed=[]
 for row in plants['placements']:
  o=bpy.data.objects['Island02_Tree_%04d'%row['id']];loc=np.array(o.location)*[1,-1,1];assert np.max(np.abs(loc-row['location_m']))<.0001
  x,y,z=loc;hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
  relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None
  good=bool(hit and all(feet) and hit[0]>=q['minimum_height_m'] and hit[1]>=q['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=q['maximum_root_relief_m'])
  r=dict(id=row['id'],hit=hit,height_error_m=hit[0]-row['ground_z_m'] if hit else None,root_relief_m=relief,passed=good);roots.append(r)
  if not good:failed.append(r)
 bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False)
 try:
  before=snapshot();assert sorted(before)==sorted(candidate) and len(before)==840
  changed=[]
  for name,old in before.items():
   now=candidate[name]
   if {k:v for k,v in old.items() if k!='matrix'}!={k:v for k,v in now.items() if k!='matrix'}:changed.append(name)
   expected=np.array(old['matrix'])
   if name.startswith('Island02_Tree_') and int(name.rsplit('_',1)[1]) in moves:expected[:3,3]+=np.array(moves[int(name.rsplit('_',1)[1])]['delta_m'])*[1,-1,1]
   assert np.max(np.abs(expected-np.array(now['matrix'])))<.0001
  (OUT/'scope-root-diagnostics.json').write_text(json.dumps(dict(changed_meshes=sorted(changed),failed_roots=failed,root_count=len(roots)),indent=2)+'\n')
  assert sorted(changed)==[f'SM_Island02_Sector_{i:02d}' for i in range(2,14)] and not failed
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and snapshot()==candidate
 report=dict(result='LAGOON_COMPOSITION_SOURCE_SCOPE_AND_ROOTS_PASS',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),root_count=len(roots),failed_roots=failed,roots=roots,changed_meshes=sorted(changed),unchanged_geometry_uv_sharp_corner_normal_material_objects=828,declared_plant_translations=sorted(moves),complete_objects=840,source_reopened_exact=True)
 (OUT/'source-scope-root-review.json').write_text(json.dumps(report,indent=2)+'\n')
 return {k:v for k,v in report.items() if k!='roots'}
