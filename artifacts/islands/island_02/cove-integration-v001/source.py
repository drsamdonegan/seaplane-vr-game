"""Inspect canopy cover, then seat additional approved trees into gaps in the wooded rim."""
from pathlib import Path
import bpy,json,hashlib,math,os,runpy,copy,random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/cove-integration-v001');P=H.with_name('arrival-camp-v001')/'DriftwoodCove_ArrivalCamp.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='535900c6c29a5cce029244041680804ebbb1628fa9afd9376eb7b7dd699a2ae7';bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());plants=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_Tree_')];types={};sites=[]
 for o in plants:
  if o.data.name not in types:types[o.data.name]=dict(bounds_m=[list(v) for v in o.bound_box],count=0)
  types[o.data.name]['count']+=1
 for y in range(-20,301,3):
  for x in range(-160,161,3):
   co,n,i,d=bv.ray_cast(Vector((x,-y,140)),Vector((0,0,-1)),220)
   if co is not None and co.z>18 and n.z>.88 and (terrain.data.polygons[i].material_index==2 or n.z>.96):sites.append(dict(position_m=[co.x,-co.y,co.z],normal=[n.x,-n.y,n.z],material=terrain.data.polygons[i].material_index))
 r=dict(result='COVE_INTEGRATION_SOURCE_INSPECTED',pid=os.getpid(),objects=len(bpy.context.scene.objects),plants=len(plants),types=types,plantable_grid_points=len(sites),sampled_plantable_area_m2=len(sites)*9)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));(H/'site-survey.json').write_text(json.dumps(sites,indent=2));return r
def fingerprint():
 sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH' or o.name.startswith('Island02_Grove_'):continue
  key=o.data.as_pointer()
  if key not in cache:cache[key]=sig(o)
  row=copy.deepcopy(cache[key]);row['matrix']=[list(r) for r in o.matrix_world];rows[o.name]=row
 return json.loads(json.dumps(rows))
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve();target=H/'DriftwoodCove_CoveIntegration.blend';assert not target.exists();before=fingerprint();assert len(before)==6108
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());old=json.loads((H.with_name('root-contact-v001')/'proposal.json').read_text())['rows'];donors={}
 for row in old:
  if 'SmallPlant' not in row['prototype']:donors.setdefault(row['native_prototype'],bpy.data.objects[row['name']])
 assert len(donors)==18;collection=bpy.data.collections.new('Island02 connected wooded rim');bpy.context.scene.collection.children.link(collection);rng=random.Random(190927);rows=[];rejected={};base_cache={};centres=[];crowns=[]
 for row in old:
  o=bpy.data.objects[row['name']];corners=np.array([o.matrix_world@Vector(v) for v in o.bound_box]);centre=(corners[:,:2].min(0)+corners[:,:2].max(0))*.5;radius=min(np.ptp(corners[:,0]),np.ptp(corners[:,1]))*.35;crowns.append([centre[0],-centre[1],radius]);centres.append([o.location.x,-o.location.y,1.0 if 'SmallPlant' in row['prototype'] else 2.2])
 centres=np.array(centres);old_crowns=np.array(crowns);sites=json.loads((H/'site-survey.json').read_text());points=np.array([s['position_m'][:2] for s in sites]);cover=lambda cr:np.any(np.linalg.norm(points[:,None,:]-np.asarray(cr)[None,:,:2],axis=2)<np.asarray(cr)[None,:,2],axis=1)
 covered_before=cover(crowns);candidates=[]
 for site in sites:
  x,y=site['position_m'][:2];x+=rng.uniform(-1.35,1.35);y+=rng.uniform(-1.35,1.35);dist=np.linalg.norm(old_crowns[:,:2]-[x,y],axis=1)-old_crowns[:,2];candidates.append((float(dist.min())+rng.uniform(-1,1),x,y))
 # Broad uncovered openings first, then irregular clusters. This is not a planting grid.
 candidates.sort(reverse=True);variants=list(donors);rng.shuffle(variants)
 def reject(key):rejected[key]=rejected.get(key,0)+1
 for score,x,y in candidates:
  if len(rows)>=340:break
  if abs(x)<18 and 45<y<122:reject('arch_approach_silhouette');continue
  if np.any(np.linalg.norm(centres[:,:2]-[x,y],axis=1)<centres[:,2]):reject('existing_trunks');continue
  if rows and min(math.hypot(x-r['position_m'][0],y-r['position_m'][1]) for r in rows)<3.6:reject('grove_spacing');continue
  co,n,face,d=bv.ray_cast(Vector((x,-y,140)),Vector((0,0,-1)),220)
  if co is None or co.z<18 or n.z<.91 or not(terrain.data.polygons[face].material_index==2 or n.z>.96):reject('surface');continue
  native=variants[len(rows)%len(variants)];donor=donors[native];mesh=donor.data
  if mesh.name not in base_cache:
   verts=np.array([v.co[:] for v in mesh.vertices]);base_cache[mesh.name]=(verts[verts[:,2]<.075],float(verts[:,2].max()),np.ptp(verts[:,:2],axis=0))
  base,height,span=base_cache[mesh.name];height_m=rng.uniform(6.6,10.3);sz=height_m/height;sx=sz*rng.uniform(.93,1.14);sy=sz*rng.uniform(.93,1.14);yaw=rng.uniform(-math.pi,math.pi);c=math.cos(yaw);sn=math.sin(yaw);local=base*[sx,sy,sz];bx=local[:,0]*c+local[:,1]*sn+x;by=-local[:,0]*sn+local[:,1]*c-y;tops=[];valid=True
  for xx,yy,zz in zip(bx,by,local[:,2]):
   hit,normal,fi,dd=bv.ray_cast(Vector((float(xx),float(yy),co.z+2)),Vector((0,0,-1)),5)
   if hit is None or normal.z<.72:valid=False;break
   tops.append(hit.z-float(zz))
  if not valid:reject('footprint_surface');continue
  z=min(tops)-.035;burial=co.z-z
  if burial>.65 or burial<-.08:reject('base_relief');continue
  o=bpy.data.objects.new('Island02_Grove_'+str(len(rows)).zfill(4),mesh);collection.objects.link(o);o.location=(x,-y,z);o.rotation_euler=(0,0,-yaw);o.scale=(sx,sy,sz);bpy.context.view_layer.update();assert not o.modifiers
  radius=min(span[0]*sx,span[1]*sy)*.35;crowns.append([x,y,radius]);rows.append(dict(name=o.name,native_prototype=native,source_prototype=mesh.name,position_m=[x,y,z],yaw_deg=math.degrees(yaw),scale=[sx,sy,sz],height_m=height_m,base_burial_m=burial,base_samples=len(base),highest_base_gap_m=max(z-a for a in tops),normal=[n.x,-n.y,n.z],terrain_material=terrain.data.polygons[face].material_index,custom_data=[0,0]))
 assert len(rows)>=160,len(rows);assert all(r['highest_base_gap_m']<=-.0349 for r in rows);assert fingerprint()==before
 counts={k:sum(r['native_prototype']==k for r in rows) for k in variants};summary=dict(seed=190927,added=len(rows),counts=counts,original_plants=822,total_plants=822+len(rows),rows=rows,rejected=rejected,measured_base_samples=sum(r['base_samples'] for r in rows),sampled_plantable_area_m2=len(sites)*9,approximate_crown_disc_coverage_before=float(covered_before.mean()),approximate_crown_disc_coverage_after=float(cover(crowns).mean()),coverage_scope='Planning proxy using 70% of projected bounds diameter at sampled plantable points; actual native views govern acceptance, not this proxy.')
 (H/'placements.json').write_text(json.dumps(summary,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert fingerprint()==before
 for row in rows:
  o=bpy.data.objects[row['name']];assert [o.location.x,-o.location.y,o.location.z]==[float(np.float32(v)) for v in row['position_m']] and list(o.scale)==[float(np.float32(v)) for v in row['scale']]
 r=dict(result='COVE_INTEGRATION_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=sha(P),original_6108_meshes_poses_exact=True,objects=len(bpy.context.scene.objects),added_plants=len(rows),placements_sha256=sha(H/'placements.json'),shared_approved_meshes=len(variants),new_geometry_assets=0,new_root_deformation=False,whole_goal_accepted=False);(H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;(H/'source-closed.json').write_text(json.dumps(dict(pid=os.getpid(),parent_restored=True,clean=True)))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='COVE_INTEGRATION_SOURCE_CLOSED',pid=os.getpid())
def verify_saved():
 target=H/'DriftwoodCove_CoveIntegration.blend';summary=json.loads((H/'placements.json').read_text());rows=summary['rows'];assert target.exists()
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);before=fingerprint();assert len(before)==6108
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert fingerprint()==before
 errors=[]
 for row in rows:
  o=bpy.data.objects[row['name']];want_pos=[row['position_m'][0],-row['position_m'][1],row['position_m'][2]];want_scale=row['scale'];want_rot=[0,0,-math.radians(row['yaw_deg'])]
  for actual,want in [(list(o.location),want_pos),(list(o.scale),want_scale),(list(o.rotation_euler),want_rot)]:
   assert actual==[float(np.float32(v)) for v in want],(row['name'],actual,want)
  errors.append(max(abs(a-b) for a,b in zip(o.location,want_pos)));assert not o.modifiers and o.data.name==row['source_prototype']
 assert len(rows)==340 and len(bpy.context.scene.objects)==6108+len(rows)
 r=dict(result='COVE_INTEGRATION_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=sha(P),original_6108_meshes_poses_exact=True,objects=len(bpy.context.scene.objects),added_plants=len(rows),placements_sha256=sha(H/'placements.json'),shared_approved_meshes=len(summary['counts']),new_geometry_assets=0,new_root_deformation=False,pose_validation='Every position, scale and rotation exactly equals the authored value converted to Blender float32 storage.',maximum_position_rounding_m=max(errors),initial_failure='The absolute 1e-5m reopen tolerance was smaller than float32 spacing above 256m. No object changed; exact float32 readback replaces that incorrect test.',whole_goal_accepted=False);(H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
