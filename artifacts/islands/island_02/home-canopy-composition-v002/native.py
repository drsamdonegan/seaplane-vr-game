"""Bounded native preview of current rooted woodland; no automatic scene save."""
from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;KEY='_aaa224_canopy_composition'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for cp,row in s.get('controls',{}).items():
  c=w['actors'][row['actor']]['components'][cp];assert c['instance_local_transforms']==row['actual_poses']
  assert c['instance_custom_data_sha256']==row['custom_sha256']
  for key in ['instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256']:expected['actors'][row['actor']]['components'][cp][key]=c[key]
 for cp,row in s.get('ground_controls',{}).items():
  c=w['actors'][row['actor']]['components'][cp]
  for key in ['materials','override_materials']:
   assert c[key]==row[key];expected['actors'][row['actor']]['components'][cp][key]=row[key]
 for ap,row in s.get('outcrop_actors',{}).items():
  assert w['actors'][ap]==row;expected['actors'][ap]=row
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='INSPECT_GROUPS':
  rows=[]
  for g in read(H/'canopy-proposal02.json')['groups']:
   c=U.find_object(None,g['component']);m=c.get_editor_property('static_mesh');b=m.get_bounding_box()
   rows.append(dict(component=g['component'],label=g['label'],collision=str(c.get_collision_enabled()),custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')),mesh=m.get_path_name(),box_min=N.xyz(b.min),box_max=N.xyz(b.max)))
  N.write(H/'current-group-data.json',rows);r.update(result='CURRENT_GROUP_DATA_INSPECTED',groups=len(rows))
 elif mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));assert stable(w)==stable(expected),'Scene baseline changed; inspect/rebase explicitly before preview'
  cfg=read(H/'composition02.json');proposal=read(H/(cfg['proposal_stem']+'.json'));rows=[]
  for g in proposal['groups']:
   old=w['actors'][g['actor']]['components'][g['component']];c=U.find_object(None,g['component']);assert old['mesh']==g['mesh'] and old['materials']==g['materials'] and old['instance_local_transforms']==g['before'] and old['world_transform']==g['component_transform']
   root=next(x for x in read(H/'current-group-data.json') if x['component']==g['component'])
   assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and c.get_editor_property('num_custom_data_floats')==root['custom_floats']==2
   assert list(c.get_editor_property('per_instance_sm_custom_data'))==root['custom_data'] and V.C.digest(root['custom_data'])==old['instance_custom_data_sha256']
   m=c.get_editor_property('static_mesh');b=m.get_bounding_box();rows.append(dict(label=g['label'],component=g['component'],mesh=m.get_path_name(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],box_min=N.xyz(b.min),box_max=N.xyz(b.max),count=c.get_instance_count(),cull_start=c.get_editor_property('instance_start_cull_distance'),cull_end=c.get_editor_property('instance_end_cull_distance')))
  s=dict(before=w,proposal=proposal,roots={x['component']:x for x in read(H/'current-group-data.json')},camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));N.write(H/'native-inspection.json',dict(groups=rows,actors=len(w['actors'])));r.update(result='CURRENT_WOODLAND_INSPECTED',groups=len(rows),trees=sum(x['count'] for x in rows))
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='TOOLSET_REFRESH_REQUESTED_RECONNECT_CLIENT'
 elif mode=='APPLY':
  assert s and not s.get('controls');verify(s,O.observe(U,V));source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];s['controls']={}
  for g in s['proposal']['groups']:
   c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();c.clear_instances();ts=[U.Transform(U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator(),U.Vector(*p[7:])) for p in g['after']];c.add_instances(ts,False,False,False);assert c.get_instance_count()==len(ts)
   root=s['roots'][g['component']];expected=[]
   for i,old_index in enumerate(g['retained_source_indices']):
    values=root['custom_data'][old_index*2:old_index*2+2];expected.extend(values)
    for j,value in enumerate(values):assert c.set_custom_data_value(i,j,value,i==len(ts)-1 and j==1)
   actual=list(c.get_editor_property('per_instance_sm_custom_data'));assert actual==expected
  after=O.observe(U,V)
  for g in s['proposal']['groups']:
   c=after['actors'][g['actor']]['components'][g['component']];actual=c['instance_local_transforms'];assert len(actual)==len(g['after'])
   for p,q in zip(actual,g['after']):
    assert math.dist(p[:3],q[:3])<.02 and max(abs(a-b) for a,b in zip(p[3:],q[3:]))<1e-6
   s['controls'][g['component']]=dict(actor=g['actor'],actual_poses=actual,custom_sha256=c['instance_custom_data_sha256'])
  N.write(H/'canopy-actual.json',dict(result='UNSAVED_WOODLAND_COMPOSITION',groups=s['controls'],trees=s['proposal']['trees_after']));r.update(result='UNSAVED_WOODLAND_COMPOSITION',trees=s['proposal']['trees_after'])
 elif mode=='GROUND_IDENTITIES':
  rows=[]
  for suffix in ['Plateau_L','Plateau_R']:
   pair=[]
   for prefix in ['NavRuntime_COLQ_SM_NAV_','NavRuntime_SM_NAV_']:
    a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()==prefix+suffix);c=a.get_component_by_class(U.StaticMeshComponent)
    pair.append(dict(label=a.get_actor_label(),mesh=c.get_editor_property('static_mesh').get_path_name(),pose=N.pose(c.get_world_transform())))
   assert pair[0]['mesh']==pair[1]['mesh'] and pair[0]['pose']==pair[1]['pose']
   rows.append(pair)
  N.write(H/'plateau-ground-identity.json',dict(result='QUERY_AND_VISIBLE_PLATEAUS_SHARE_EXACT_MESH_AND_TRANSFORM',pairs=rows));r['result']='PLATEAU_SUPPORT_IDENTITIES_VERIFIED'
 elif mode=='PRESERVE_REJECTED_TRIAL':
  verify(s,O.observe(U,V));saved=[]
  for path in s['ground_assets']:
   assert path.startswith('/Game/SeaplaneVR/Islands/HomeWoodlandComposition_V2/')
   assert U.EditorAssetLibrary.save_asset(path,False);saved.append(path)
  N.write(H/'rejected-material-assets.json',dict(result='SAVED_UNASSIGNED_REJECTED_TRIAL_EVIDENCE_ONLY',assets=saved,never_bind=True));r['result']='REJECTED_MATERIAL_EVIDENCE_SAVED'
 elif mode=='RESTORE':
  assert s.get('controls');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['controls']={};s['ground_controls']={};s['outcrop_actors']={};r['result']='SAVED_JOURNEY_SCENE_RESTORED'
 elif mode in ['GROUND_INSPECT','GROUND_PREVIEW']:
  verify(s,O.observe(U,V));G=runpy.run_path(str(H/'ground.py'));r.update(G['inspect' if mode=='GROUND_INSPECT' else 'preview'](N,s))
 elif mode in ['ROCK_INSPECT','ROCK_INSPECT_SCANNED']:
  rows=[]
  paths=['/Game/SeaplaneVR/Islands/Island02/WeatheredStones_V1Trial/SM_WeatheredReef_'+str(i) for i in range(4)] if mode=='ROCK_INSPECT' else ['/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1/SM_ShoreBoulder_01','/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1/SM_ShoreLedge_01']
  for i,path in enumerate(paths,start=0 if mode=='ROCK_INSPECT' else 4):
   m=U.load_asset(path);assert m;b=m.get_bounding_box();sections=[]
   for j in range(m.get_num_sections(0)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
   file=H/('outcrop-mesh-%02d.json.gz'%i);file.write_bytes(gzip.compress(json.dumps(dict(mesh=m.get_path_name(),sections=sections)).encode(),mtime=0))
   rows.append(dict(mesh=m.get_path_name(),box_min=N.xyz(b.min),box_max=N.xyz(b.max),triangles=[m.get_num_triangles(j) for j in range(m.get_num_lods())],file=file.name,sha256=N.sha(file),materials=[m.get_material(j).get_path_name() if m.get_material(j) else None for j in range(len(m.get_editor_property('static_materials')))]))
  N.write(H/('outcrop-assets.json' if mode=='ROCK_INSPECT' else 'scanned-outcrop-assets.json'),rows);r.update(result='EXISTING_WEATHERED_LIMESTONE_ASSETS_INSPECTED',meshes=len(rows))
 elif mode=='ROCK_SUPPORT':
  Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COLQ_')];rows=[]
  for row in read(H/'outcrop-proposal.json')['items']:
   t=U.Transform(U.Vector(*row['position_cm']),U.Rotator(0,row['yaw_deg'],0),U.Vector(*row['scale']));hits=[]
   for x,y in [(0,0),(-.7,-.7),(-.7,.7),(.7,-.7),(.7,.7),(-1,0),(1,0),(0,-1),(0,1)]:
    lo=row['box_min'];hi=row['box_max'];p=t.transform_location(U.Vector((lo[0]+hi[0])*.5+x*(hi[0]-lo[0])*.5,(lo[1]+hi[1])*.5+y*(hi[1]-lo[1])*.5,0));hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,p+U.Vector(0,0,1800),p-U.Vector(0,0,2500),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));hits.append(hit)
   if not all(x['blocking_hit'] for x in hits):
    rows.append(dict(**row,support_hits=hits,reason='Incomplete underlying terrain support; omit this proposed mass',visible_height_estimate_cm=0));continue
   heights=[x['impact_point_cm'][2] for x in hits];variation=max(heights)-min(heights);height=row['desired_height_m']*100
   pos=list(row['position_cm']);pos[2]=min(heights)-row['box_min'][2]*row['scale'][2]-height*.12-20
   rows.append(dict(**row,support_hits=hits,ground_variation_cm=variation,fitted_position_cm=pos,visible_height_estimate_cm=height*.88-variation-20))
  N.write(H/'outcrop-support.json',dict(result='OUTCROP_GROUND_SUPPORT_INSPECTED',items=rows));r.update(result='OUTCROP_GROUND_SUPPORT_INSPECTED',masses=len(rows),buried=sum(x['visible_height_estimate_cm']<50 for x in rows))
 elif mode=='ROCK_PREVIEW':
  assert not s.get('outcrop_actors');verify(s,O.observe(U,V));added=[]
  for row in read(H/'outcrop-support.json')['items']:
   if row['visible_height_estimate_cm']<50:continue
   a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(*row['fitted_position_cm']),U.Rotator(0,row['yaw_deg'],0));a.set_actor_label(row['name']);a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Woodland'));c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(row['mesh']));c.set_material(0,U.load_asset(row['material']));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION);a.set_actor_scale3d(U.Vector(*row['scale']));added.append(a.get_path_name())
  after=O.observe(U,V);s['outcrop_actors']={ap:after['actors'][ap] for ap in added};N.write(H/'outcrop-preview.json',dict(result='UNSAVED_OUTCROP_PREVIEW',actors=s['outcrop_actors'],source_pending=True,collision_pending=True));r.update(result='UNSAVED_OUTCROP_PREVIEW',actors=len(added))
 elif mode=='GROUND_SURVEY':
  Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COL')];rows=[]
  # Exact removed roots identify the exposed areas. Native rays establish ground
  # before designing any supporting rock/scrub placement; no assumed terrain height.
  for row in s['proposal']['removed']:
   p=row['world_root_m'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0]*100,p[1]*100,p[2]*100+150),U.Vector(p[0]*100,p[1]*100,p[2]*100-250),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
   rows.append(dict(opening=row['opening'],source_component=row['component'],source_index=row['index'],root_m=p,hit=hit))
  N.write(H/'ground-survey.json',dict(rows=rows));r.update(result='EXPOSED_GROUND_SURVEYED',samples=len(rows),hits=sum(x['hit']['blocking_hit'] for x in rows))
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='WOODLAND_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('controls') and stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='WOODLAND_PREVIEW_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
