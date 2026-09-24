"""Exterior limestone boulders, authored through serial Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,math
H=Path(__file__).parent;P=H.with_name('coastal-envelope-delivery-v001');KEY='_island02_coastal_boulders1'
MESH='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1/SM_ShoreBoulder_01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);p=read(H.with_name('massing-v035')/'runtime-config.json');out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared exterior boulders changed');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('map_sha',read(P/'production-manifest.json')['map_sha256'])
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();baseline=H if (H/'production-manifest.json').exists() else P;V.C.equal(norm(actual),norm(json.loads(gzip.decompress((baseline/'production-world.json.gz').read_bytes()))),'Canonical saved actor scene');s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),rocks=[path for path,row in actual['actors'].items() if row['label'].startswith('Island02_CoastalBoulder01_')],map_sha=read(baseline/'production-manifest.json')['map_sha256']);setattr(U,KEY,s);r.update(result='COASTAL_BOULDERS_OPENED',actors=len(actual['actors']));N.write(H/('native-open-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='SURVEY':
    terrain=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');allowed=[a for a in actors.get_all_level_actors() if a.get_actor_label() in ('Island02_Continuous69_Diagnostic','Island02_CoastShelf03_TRIAL','Island02_EntranceApron01')];ignore=[a for a in actors.get_all_level_actors() if a not in allowed];probe=N.module('probe_journey_spawn')
    def ray(a,b):return probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,a),N.local_world(p,b),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
    rows=[]
    for angle in (4,21,43,67,84,109,126,151,169,193,210,230,315,333,351):
     t=math.radians(angle);dx,dy=math.cos(t),math.sin(t);hit=ray([400*dx,165+400*dy,1],[0,165,1]);assert hit['blocking_hit'];wx,wy,_=hit['impact_point_cm'];x=(.8*(wx-234000)-.6*(wy-312000))/100;y=(.6*(wx-234000)+.8*(wy-312000))/100;ground=[]
     for offset in (4,10,18):
      gx,gy=x+dx*offset,y+dy*offset;ground.append(dict(offset_m=offset,xy_m=[gx,gy],hit=ray([gx,gy,2],[gx,gy,-60])))
     rows.append(dict(angle=angle,wall_xy_m=[x,y],wall=hit,ground=ground))
    mesh=U.load_asset(MESH);assert mesh;bounds=mesh.get_bounding_box();report=dict(result='COASTAL_BOULDERS_SURVEY',rows=rows,mesh=dict(path=mesh.get_path_name(),min_cm=N.xyz(bounds.min),max_cm=N.xyz(bounds.max),triangles=mesh.get_num_triangles(0),lods=mesh.get_num_lods(),collision=str(mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))),material=terrain.static_mesh_component.get_material(0).get_path_name());N.write(H/'survey.json',report);r.update(result=report['result'],sites=len(rows),mesh=report['mesh'],depths=[dict(angle=x['angle'],depths_m=[-g['hit']['impact_point_cm'][2]/100 if g['hit']['blocking_hit'] else None for g in x['ground']]) for x in rows])
   elif mode=='APPLY':
    assert not s['rocks'];survey=read(H/'survey.json');cfg=read(H/'layout.json');mesh=U.load_asset(MESH);bounds=mesh.get_bounding_box();mn=N.xyz(bounds.min);mx=N.xyz(bounds.max);proposals=[];probe=N.module('probe_journey_spawn');allowed=[a for a in actors.get_all_level_actors() if a.get_actor_label() in ('Island02_Continuous69_Diagnostic','Island02_CoastShelf03_TRIAL','Island02_EntranceApron01')];ignore=[a for a in actors.get_all_level_actors() if a not in allowed]
    def ground(x,y):return probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,120]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
    for i,m in enumerate(cfg['members']):
     row=next(x for x in survey['rows'] if x['angle']==m['angle']);t=math.radians(m['angle']);x=row['wall_xy_m'][0]+math.cos(t)*m['offset'];y=row['wall_xy_m'][1]+math.sin(t)*m['offset'];yaw=math.radians(m['yaw']);sx,sy=[m['size_xy_m'][j]*100/(mx[j]-mn[j]) for j in range(2)];support=[]
     for dx,dy in ((0,0),(.25,0),(-.25,0),(0,.25),(0,-.25)):
      gx=x+dx*m['size_xy_m'][0]*math.cos(yaw)-dy*m['size_xy_m'][1]*math.sin(yaw);gy=y+dx*m['size_xy_m'][0]*math.sin(yaw)+dy*m['size_xy_m'][1]*math.cos(yaw);h=ground(gx,gy);assert h['blocking_hit'];support.append(dict(xy_m=[gx,gy],z_m=h['impact_point_cm'][2]/100,component=h['component']))
     bottom=min(x['z_m'] for x in support)-cfg['burial_m'];assert -45<bottom<0,dict(member=m,bottom=bottom,support=support);sz=(m['top_m']-bottom)*100/(mx[2]-mn[2]);ox=(mn[0]+mx[0])*.5*sx/100;oy=(mn[1]+mx[1])*.5*sy/100;pos=[x-ox*math.cos(yaw)+oy*math.sin(yaw),y-ox*math.sin(yaw)-oy*math.cos(yaw),bottom-mn[2]*sz/100];radius=.5*math.hypot(*m['size_xy_m']);assert y-radius>125 or abs(x)-radius>cfg['arch_exclusion_half_width_m'];proposals.append(dict(name=f'Island02_CoastalBoulder01_{i:02}',position_m=pos,scale=[sx,sy,sz],yaw=m['yaw'],centre_xy_m=[x,y],size_xy_m=m['size_xy_m'],bottom_m=bottom,top_m=m['top_m'],support=support))
    original=copy.deepcopy(s['after']);paths=[]
    try:
     for q in proposals:
      a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,q['position_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+q['yaw'],roll=0));paths.append(a.get_path_name());a.set_actor_label(q['name']);a.set_folder_path(U.Name('SeaplaneVR/Island02/CoastalBoulders'));a.set_actor_scale3d(U.Vector(*q['scale']));c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,U.load_asset(survey['material']));c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_editor_property('cast_shadow',True);c.set_editor_property('can_ever_affect_navigation',False);q['actor']=a.get_path_name()
     actual=observe();filtered=copy.deepcopy(actual)
     for path in paths:filtered['actors'].pop(path)
     V.C.equal(norm(filtered),norm(original),'607 preexisting actors preserved');s.update(after=actual,rocks=paths);report=dict(result='COASTAL_BOULDERS_APPLIED',placements=proposals,mesh=survey['mesh'],material=survey['material'],existing_actors_exact=607);N.write(H/'placements.json',report);r.update(result=report['result'],rocks=len(paths),actors=len(actual['actors']))
    except Exception:
     for path in paths:actors.destroy_actor(U.find_object(None,path))
     raise
   elif mode=='CHECK':
    assert len(s['rocks'])==15;probe=N.module('probe_journey_spawn');new=[U.find_object(None,x) for x in s['rocks']];geometry=read(N.ROOT/'artifacts/environment/shore-rocks-v1/placement-geometry.json')['SM_ShoreBoulder_01'];controls=[([x,y,12],[x,y,-38]) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[([x,y,12],[x,y,-38]) for x in (-5,0,5) for y in (215,220,225,230,235,240)];paired=[];hits=[]
    def ray(a,b,ignore):return probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
    def stable(h):return {k:v for k,v in h.items() if k not in ('serialized_hit_result','face_index','element_index')}
    for a,b in controls:
     before=ray(N.local_world(p,a),N.local_world(p,b),new);after=ray(N.local_world(p,a),N.local_world(p,b),[]);V.C.equal(stable(before),stable(after),'Entry/lagoon/jetty collision unaffected');paired.append(dict(before=before,after=after))
    for a in new:
     t=a.get_actor_transform();point=t.transform_location(U.Vector(*geometry['positive_surface_cm']));normal=t.transform_direction(U.Vector(*geometry['positive_normal']));ignore=[o for o in actors.get_all_level_actors() if o!=a];hit=ray(point+normal*80,point-normal*80,ignore);assert hit['blocking_hit'] and hit['actor']==a.get_path_name();centre,extent=a.get_actor_bounds(False);assert centre.z-extent.z<0 and centre.z+extent.z>400;hits.append(dict(actor=a.get_path_name(),hit=hit,centre_cm=N.xyz(centre),extent_cm=N.xyz(extent)))
    report=dict(result='COASTAL_BOULDERS_COLLISION_PASS',route_pairs=len(paired),rock_positive_controls=len(hits),paired=paired,rocks=hits,scope='Complex ray positive controls and matched45 route rays; source bounds and five terrain samples per rock establish buried base placement. Not a played arrival or full body sweep.');N.write(H/'collision-proof.json',report);r.update(result=report['result'],route_pairs=len(paired),rock_positive_controls=len(hits))
   elif mode=='SAVE':
    assert len(s['rocks'])==15 and read(H/'collision-proof.json')['result']=='COASTAL_BOULDERS_COLLISION_PASS';assert read(H/'visual-review.json')['decision']=='retain';content=N.ROOT/'unreal/SeaplaneVR/Content';file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';backup=H/'JourneyBeforeCoastalBoulders.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256'];assert level.save_current_level();s['map_sha']=N.sha(file);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();assert N.sha(built)==read(P/'production-manifest.json')['built_data_sha256'];(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));report=dict(result='COASTAL_BOULDERS_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],prior_map_sha256=N.sha(backup),built_data_sha256=N.sha(built),actors=622,new_rocks=15,layout_sha256=N.sha(H/'layout.json'),placements_sha256=N.sha(H/'placements.json'),whole_goal_accepted=False);N.write(H/'production-manifest.json',report);r.update(report)
   elif mode=='CLOSE':
    assert (H/'production-manifest.json').exists() or not s['rocks'];verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COASTAL_BOULDERS_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   elif mode=='RESTORE':
    for path in s['rocks']:assert actors.destroy_actor(U.find_object(None,path))
    s.update(rocks=[],after=copy.deepcopy(s['before']));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();r['result']='COASTAL_BOULDERS_BASELINE_RESTORED'
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p['review_cameras_local_m']=read(H.with_name('coast-continuity-v001')/'views.json');r.update(N.capture_view(p,out,name))
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
