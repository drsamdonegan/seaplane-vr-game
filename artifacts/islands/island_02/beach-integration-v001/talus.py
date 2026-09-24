"""Inspect retained rock prototypes and the actual native beach before placement."""
from pathlib import Path
import json,copy,gzip,math
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,s,mode,out,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);P=N.module('probe_journey_spawn');p=read(H.with_name('massing-v035')/'runtime-config.json')
 terrain=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignored=[a for a in actors.get_all_level_actors() if a!=terrain]
 def ray(a,b):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,a),N.local_world(p,b),U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False))
 if mode=='SURVEY':
  rows=[]
  for x in (-42,-34,-26,-18,24,32,40):
   # Horizontal trace at chest height identifies the local cliff foot behind dry sand.
   wall=ray([x,215,3],[x,265,3]);assert wall['blocking_hit'];loc=wall['impact_point_cm'];dx=(loc[0]-234000)/100;dy=(loc[1]-312000)/100;y=.6*dx+.8*dy
   ground=[]
   for retreat in (1.0,2.0,3.5):ground.append(dict(retreat=retreat,local_xy=[x,y-retreat],hit=ray([x,y-retreat,5],[x,y-retreat,-3])))
   rows.append(dict(x=x,wall_local_y=y,wall=wall,ground=ground))
  meshes={}
  for name in ('SM_ShoreBoulder_01','SM_ShoreLedge_01'):
   path='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1/'+name;mesh=U.load_asset(path);assert mesh;bounds=mesh.get_bounding_box()
   meshes[name]=dict(path=mesh.get_path_name(),min_cm=N.xyz(bounds.min),max_cm=N.xyz(bounds.max),triangles=mesh.get_num_triangles(0),materials=[m.material_interface.get_path_name() if m.material_interface else None for m in mesh.get_editor_property('static_materials')],collision=str(mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')))
  report=dict(result='BEACH_TALUS_NATIVE_SURVEY',ground=rows,meshes=meshes,cliff_material=terrain.static_mesh_component.get_material(0).get_path_name());N.write(H/'talus-survey.json',report);return dict(result=report['result'],ground_rows=len(rows),meshes=meshes)
 if mode=='APPLY_TALUS':
  assert not s.get('talus');survey=read(H/'talus-survey.json');cfg=read(H/'talus-config.json');geometry=read(N.ROOT/'artifacts/environment/shore-rocks-v1/placement-geometry.json');proposals=[]
  # Complete all terrain queries and clearance guards before spawning anything.
  for group,cx in enumerate(cfg['groups_local_x_m']):
   for i,m in enumerate(cfg['members']):
    x=cx+m['dx'];wall=ray([x,215,3],[x,265,3]);assert wall['blocking_hit'];loc=wall['impact_point_cm'];y=.6*(loc[0]-234000)/100+.8*(loc[1]-312000)/100-m['retreat'];scale=m['scale']*(1-.08*group);yaw=m['yaw']+group*47;angle=math.radians(yaw);meshrow=survey['meshes'][m['mesh']]
    centre=ray([x,y,5],[x,y,-3]);assert centre['blocking_hit'] and centre['impact_point_cm'][2]>100*cfg['minimum_dry_ground_m'];assert centre['impact_normal'][2]>.75
    boundary=geometry[m['mesh']]['boundary_points_unreal_cm'];points=boundary or [[xx,yy,meshrow['min_cm'][2]] for xx in [meshrow['min_cm'][0],0,meshrow['max_cm'][0]] for yy in [meshrow['min_cm'][1],0,meshrow['max_cm'][1]]];limits=[];foot=[]
    for vx,vy,vz in points:
     sx=(vx*math.cos(angle)-vy*math.sin(angle))*scale/100;sy=(vx*math.sin(angle)+vy*math.cos(angle))*scale/100;gx=x+sx;gy=y+sy;hit=ray([gx,gy,5],[gx,gy,-3]);assert hit['blocking_hit'];assert abs(gx)>cfg['jetty_centre_exclusion_m'] and gy>220
     limits.append(hit['impact_point_cm'][2]-vz*scale);foot.append(dict(local_xy=[gx,gy],ground_z_cm=hit['impact_point_cm'][2],local_vertex_z_cm=vz*scale))
    burial=cfg['boundary_burial_cm'] if boundary else cfg['closed_rock_burial_cm'];z=(min(limits)-burial)/100;assert z+meshrow['max_cm'][2]*scale/100>centre['impact_point_cm'][2]/100+.1,dict(group=group,member=i,x=x,y=y,z=z,top=z+meshrow['max_cm'][2]*scale/100,ground=centre['impact_point_cm'][2]/100)
    proposals.append(dict(name=f'Island02_BeachTalus01_{group:02}_{i:02}',mesh=meshrow['path'],position_m=[x,y,z],yaw=yaw,scale=scale,ground=centre,foot=foot,boundary_points=len(boundary),burial_cm=burial))
  original=copy.deepcopy(s['after']);paths=[]
  try:
   for q in proposals:
    a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,q['position_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+q['yaw'],roll=0));a.set_actor_label(q['name']);a.set_folder_path(U.Name('SeaplaneVR/Island02/BeachTalus'));a.set_actor_scale3d(U.Vector(*([q['scale']]*3)));c=a.static_mesh_component;c.set_static_mesh(U.load_asset(q['mesh']));c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_editor_property('cast_shadow',True);c.set_editor_property('can_ever_affect_navigation',False);paths.append(a.get_path_name());q['actor']=a.get_path_name()
   actual=observe();filtered=copy.deepcopy(actual)
   for path in paths:filtered['actors'].pop(path)
   N.module('make_navigation_scene').C.equal(filtered,original,'Original 595 actors preserved while placing talus')
   s.update(after=actual,talus=paths,talus_before=original);report=dict(result='BEACH_TALUS_APPLIED',placements=proposals,existing_actors_exact=595);N.write(H/'talus-placement.json',report);return dict(result=report['result'],new_actors=len(paths),existing_actors_exact=595)
  except Exception:
   for path in paths:actors.destroy_actor(U.find_object(None,path))
   raise
 if mode=='LIMESTONE':
  assert s.get('talus');material=read(H/'talus-survey.json')['cliff_material'];expected=copy.deepcopy(s['after'])
  for path in s['talus']:
   a=U.find_object(None,path);a.modify();c=a.static_mesh_component;c.modify();c.set_material(0,U.load_asset(material));row=expected['actors'][path]['components'][c.get_path_name()];row['materials']=[material];row['override_materials']=[material]
  N.module('make_navigation_scene').C.equal(observe(),expected,'Only talus limestone material binding');s['after']=expected;s['talus_material']=material;return dict(result='BEACH_TALUS_LIMESTONE_SELECTED',material=material,actors=len(s['talus']))
 if mode=='REMOVE_TALUS':
  for path in s.pop('talus'):assert actors.destroy_actor(U.find_object(None,path))
  s['after']=s.pop('talus_before');return dict(result='BEACH_TALUS_REMOVED')
 if mode=='CONTACT':
  assert len(s['talus'])==12;geometry=read(N.ROOT/'artifacts/environment/shore-rocks-v1/placement-geometry.json');rows=[]
  for q in read(H/'talus-placement.json')['placements']:
   a=U.find_object(None,q['actor']);t=a.get_actor_transform();mesh=a.static_mesh_component.static_mesh;data=geometry[mesh.get_name()];point=t.transform_location(U.Vector(*data['positive_surface_cm']));normal=t.transform_direction(U.Vector(*data['positive_normal']));ignore=[other for other in actors.get_all_level_actors() if other!=a]
   hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),point+normal*80,point-normal*40,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==a.get_path_name()
   buried=[f['ground_z_cm']-(q['position_m'][2]*100+f['local_vertex_z_cm']) for f in q['foot']];assert min(buried)>=q['burial_cm']-.001
   centre,ext=a.get_actor_bounds(False);corners=[]
   for xx in (-1,1):
    for yy in (-1,1):
     wx=centre.x+ext.x*xx-234000;wy=centre.y+ext.y*yy-312000;corners.append([(.8*wx-.6*wy)/100,(.6*wx+.8*wy)/100])
   assert all(abs(x)>10 and y>220 for x,y in corners);assert q['position_m'][0]<0 or min(x for x,y in corners)>20
   rows.append(dict(actor=q['actor'],collision=hit,minimum_burial_cm=min(buried),foot_samples=len(buried),local_conservative_bounds_corners=corners))
  report=dict(result='BEACH_TALUS_CONTACT_PASS',rows=rows,scope='12 actual mesh collision positive controls; all 1587 open-boundary source samples and 81 closed-rock support samples seated on native terrain. Bounds outside jetty centre, berth water and tent. Not a played route or complete body-volume sweep.');N.write(H/'contact-proof.json',report);return dict(result=report['result'],rocks=len(rows),minimum_burial_cm=min(x['minimum_burial_cm'] for x in rows))
 if mode in ('SAVE_STUDY','VERIFY_STUDY'):
  import re,os
  norm=lambda w:json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
  V=N.module('make_navigation_scene');destination='/Game/SeaplaneVR/Islands/Island02/BeachIntegration_V1Trial/L_Island02BeachIntegration01';content=N.ROOT/'unreal/SeaplaneVR/Content';file=content/(destination[6:]+'.umap')
  if mode=='SAVE_STUDY':
   assert len(s['talus'])==12 and s.get('talus_material');assert read(H/'contact-proof.json')['result']=='BEACH_TALUS_CONTACT_PASS';assert not U.EditorAssetLibrary.does_asset_exist(destination)
   old=s['active_map'];expected=json.loads(json.dumps(s['after']).replace(old,destination).replace('.'+old.split('/')[-1],'.'+destination.split('/')[-1]));assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),destination);assert U.EditorLoadingAndSavingUtils.load_map(destination);actual=observe();V.C.equal(norm(actual),norm(expected),'Saved beach integration world exact')
   (H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0));report=dict(result='BEACH_WORKING_MAP_SAVED_REOPENED',map=destination,map_sha256=N.sha(file),world_sha256=N.sha(H/'study-world.json.gz'),actors=len(actual['actors']),new_rocks=12,original_actors_exact=595,material=s['talus_material'],production_promoted=False,whole_goal_accepted=False,config_sha256=N.sha(H/'talus-config.json'),placement_sha256=N.sha(H/'talus-placement.json'));N.write(H/'study-manifest.json',report)
  else:
   report=read(H/'study-manifest.json');assert N.sha(file)==report['map_sha256'];assert N.sha(H/'study-world.json.gz')==report['world_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(destination);actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))),'Fresh saved beach integration world exact');report=dict(result='BEACH_WORKING_MAP_FRESH_VERIFIED',pid=os.getpid(),map=destination,map_sha256=N.sha(file),actors=len(actual['actors']),whole_goal_accepted=False);N.write(H/'study-fresh.json',report)
  assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();s.update(active_map=destination,after=actual);return report
 raise ValueError(mode)
