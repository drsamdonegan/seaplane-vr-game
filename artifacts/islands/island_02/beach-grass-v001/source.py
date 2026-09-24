"""Scoped beach-grass study; execute only through Blender MCP."""
from pathlib import Path
import bpy,json,numpy as np,hashlib,os
H=Path(__file__).parent
P=H.with_name('beach-foot-v001')/'transition-v002/DriftwoodCove_BeachFoot02.blend'
BASE='f36117a100c74fbffff72f744cafa1fa42ffb70fd7434d53a127b670629d6932'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 rows=[r for r in json.loads((H.with_name('ground-dressing-v001')/'placements-retained.json').read_text())['rows'] if r['kind']=='grass']
 beach=[r for r in rows if r['zone']=='beach'];assert len(beach)==283
 meshes={};poses=[]
 for row in rows:
  o=bpy.data.objects[row['name']];m=o.data
  if m.name not in meshes:
   v=np.array([list(x.co) for x in m.vertices]);m.calc_loop_triangles()
   edges=[tuple(x.vertices) for x in m.edges];adj=[[] for _ in v]
   for a,b in edges:adj[a].append(b);adj[b].append(a)
   groups=[];seen=set()
   for a in range(len(v)):
    if a in seen:continue
    stack=[a];seen.add(a);ids=[]
    while stack:
     b=stack.pop();ids.append(b)
     for c in adj[b]:
      if c not in seen:seen.add(c);stack.append(c)
    ids=sorted(ids);points=v[ids];groups.append(dict(vertices=ids,bounds=[points.min(0).tolist(),points.max(0).tolist()]))
   meshes[m.name]=dict(vertices=len(v),triangles=len(m.loop_triangles),bounds=[v.min(0).tolist(),v.max(0).tolist()],materials=[x.name for x in m.materials],groups=groups)
  if row['zone']=='beach':poses.append(dict(name=o.name,mesh=m.name,position=list(o.location),scale=list(o.scale),matrix=[list(x) for x in o.matrix_world],recipe=row))
 write('source-meshes.json',meshes);write('beach-before.json',poses)
 r=dict(result='BEACH_GRASS_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),beach=len(beach),canopy=len(rows)-len(beach),meshes={k:{a:b for a,b in v.items() if a!='groups'}|{'connected_blades':len(v['groups'])} for k,v in meshes.items()},scale_min=np.min([p['scale'] for p in poses],axis=0).tolist(),scale_max=np.max([p['scale'] for p in poses],axis=0).tolist(),clean=not bpy.data.is_dirty)
 write('source-inspection.json',r);return r

def survey():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rows=[]
 for row in json.loads((H/'beach-before.json').read_text()):
  o=bpy.data.objects[row['name']];co,n,i,d=bv.ray_cast(Vector((o.location.x,o.location.y,5)),Vector((0,0,-1)),15)
  assert co is not None
  rows.append(dict(name=o.name,surface=list(co),normal=list(n),material=terrain.data.polygons[i].material_index,root_offset_m=o.location.z-co.z,old_height_m=(max(v.co.z for v in o.data.vertices)-min(v.co.z for v in o.data.vertices))*o.scale.z))
 write('root-survey.json',rows)
 return dict(result='BEACH_GRASS_ROOT_SURVEY',count=len(rows),root_offset_quantiles=np.quantile([r['root_offset_m'] for r in rows],[0,.1,.5,.9,1]).tolist(),height_quantiles=np.quantile([r['old_height_m'] for r in rows],[0,.1,.5,.9,1]).tolist(),surface_materials={str(k):sum(r['material']==k for r in rows) for k in {r['material'] for r in rows}})

def author():
 import runpy,gzip,copy
 from mathutils import Vector,Matrix,Quaternion
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['source_file'];assert not target.exists()
 before=runpy.run_path(str(H.with_name('beach-polish-v001')/'source.py'))['other_objects']()
 sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature']
 terrain=json.loads(json.dumps(sig(bpy.data.objects['SM_Island02_Continuous69'])))
 (H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 roots={r['name']:r for r in json.loads((H/'root-survey.json').read_text())};poses=[]
 for row in json.loads((H/'beach-before.json').read_text()):
  o=bpy.data.objects[row['name']];r=roots[o.name];assert r['material'] in (1,4) and r['normal'][2]>.85
  # Keep each clump's exact X/Y, heading and prototype; only compress the enlarged
  # beach silhouette and seat its origin 25 mm beneath the measured sand.
  o.scale=[v*m for v,m in zip(row['scale'],cfg['scale_multiplier'])]
  o.location.z=r['surface'][2]-cfg['root_burial_m']
  bpy.context.view_layer.update()
  q=o.rotation_quaternion;ref=Matrix(((1,0,0),(0,-1,0),(0,0,1)));nq=(ref@q.to_matrix()@ref).to_quaternion()
  recipe=copy.deepcopy(row['recipe']);recipe.update(position_m=[o.location.x,-o.location.y,o.location.z],scale=list(o.scale),quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w])
  poses.append(recipe)
 def check():
  actual=runpy.run_path(str(H.with_name('beach-polish-v001')/'source.py'))['other_objects']();expected=copy.deepcopy(before)
  for r in poses:
   o=bpy.data.objects[r['name']];expected[r['name']]['matrix']=[list(x) for x in o.matrix_world]
   assert max(abs(a-b) for a,b in zip(o.scale,r['scale']))<1e-7
   assert max(abs(a-b) for a,b in zip([o.location.x,-o.location.y,o.location.z],r['position_m']))<1e-7
  assert actual==expected
  assert json.loads(json.dumps(sig(bpy.data.objects['SM_Island02_Continuous69'])))==terrain
 check();write('placements.json',dict(rows=poses,config=cfg))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='BEACH_GRASS_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=BASE,placements_sha256=sha(H/'placements.json'),objects=len(bpy.context.scene.objects),beach_grass=283,all_mesh_data_exact=True,other_object_poses_exact=7627,changed_fields=['283 beach grass scales','283 beach grass origin heights'],unchanged=['all XY positions','headings','shared prototype geometry/materials','4606 canopy grass','terrain','1855 pebbles','trees','jetty','camp'],config=cfg,whole_goal_accepted=False)
 write('source-manifest.json',r);return r

def close():
 assert not bpy.data.is_dirty
 r=dict(result='BEACH_GRASS_BLENDER_CLOSED',pid=os.getpid(),path=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
