from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('home-rim-geology-v001');KEY='_aaa217_shore'
LABELS=['GEN_Sea','Island02_Continuous69_Diagnostic']+['NavRuntime_SM_NAV_'+n for n in ['Beach','LagoonFloor','EntranceSeabed','OuterShelf','DeepSeabed']]
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreNatural_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('applied'):
  row=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');c=a['actors'][row['actor']]['components'][row['component']];assert c['mesh']==s['candidate'];c['mesh']=row['facts']['mesh']
 for cp,row in s.get('stone_controls',{}).items():
  now=a['actors'][row['actor']]['components'][cp];old=s['before']['actors'][row['actor']]['components'][cp];assert now['instance_transforms_sha256']==row['transforms_sha256']
  for idx,pose in row['poses'].items():
   assert now['instance_local_transforms'][idx]==pose;now['instance_local_transforms'][idx]=old['instance_local_transforms'][idx]
  assert now['instance_local_transforms']==old['instance_local_transforms'];now['instance_transforms_sha256']=old['instance_transforms_sha256']
 if s.get('water_applied'):
  row=next(x for x in s['rows'] if x['label']=='GEN_Sea');c=a['actors'][row['actor']]['components'][row['component']];assert c['materials']==[s['water_candidate']] and c['override_materials']==[s['water_candidate']];c['materials']=row['facts']['materials'];c['override_materials']=row['facts']['override_materials']
 assert stable(a)==stable(s['before']),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()));assert stable(w)==stable(expected)
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),rows=[],forced=False,water_hidden=False);setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0))
  originals=read(P/'original-assets.json');originals.update(read(P/'saved-manifest.json')['packages'])
  for ap,a in w['actors'].items():
   if a['label'] not in LABELS:continue
   cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));comp=U.find_object(None,cp);m=comp.static_mesh;b=m.get_bounding_box()
   row=dict(actor=ap,label=a['label'],component=cp,facts=c,lods=m.get_num_lods(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],sections=m.get_num_sections(0),bounds=[N.xyz(b.min),N.xyz(b.max)],forced_lod_model=comp.get_editor_property('forced_lod_model'));s['rows'].append(row)
   for path in [c['mesh']]+c['materials']:
    if path and path.startswith('/Game/'):
     p='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
  assert len(s['rows'])==len(LABELS)
  for p,d in originals.items():assert N.sha(N.ROOT/p)==d,p
  N.write(H/'original-assets.json',originals);N.write(H/'inspection.json',s['rows']);r.update(result='BOTH_ISLAND_SHORE_COMPONENTS_INSPECTED',rows=[dict(label=x['label'],lods=x['lods'],triangles=x['triangles'],sections=x['sections']) for x in s['rows']])
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='TOOLSET_REFRESH_REQUESTED_RECONNECT_CLIENT'
 elif mode=='IMPORT':
  assert not s.get('candidate') and not s.get('applied');exp=read(H/'export-manifest.json');assert N.sha(Path(exp['fbx']))==exp['fbx_sha256'];asset=DEST+'/'+exp['mesh'];assert not U.EditorAssetLibrary.does_asset_exist(asset)
  row=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');old=U.load_asset(row['facts']['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;old_set=I.set_property
  def setting(obj,key,value,applied):return old_set(obj,key,True if key=='use_source_name_for_asset' else value,applied)
  I.set_property=setting
  try:override,pipeline=I.get_fbx_pipeline();N.write(H/'import-pipeline.json',pipeline);I.import_fbx(override)
  finally:I.set_property=old_set
  mesh=U.load_asset(asset);assert mesh and mesh.get_num_triangles(0)==exp['triangles'];assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['source_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));mesh.set_editor_property('static_materials',old.get_editor_property('static_materials'))
  for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
  s['candidate']=mesh.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='UNASSIGNED_SHORE_TRIAL_IMPORTED',candidate=s['candidate'],triangles=mesh.get_num_triangles(0),lods=mesh.get_num_lods());N.write(H/'import01.json',r)
 elif mode=='APPLY':
  assert s.get('candidate') and not s.get('applied');row=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['candidate']));s['applied']=True;r['result']='UNSAVED_SHORE_TRIAL_PREVIEW'
 elif mode=='RESTORE':
  assert s.get('applied');verify(s,O.observe(U,V));row=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');c=U.find_object(None,row['component']);c.set_static_mesh(U.load_asset(row['facts']['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in row['facts']['override_materials']]);s['applied']=False;s['stone_controls']={};s['water_applied']=False;assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify(s,O.observe(U,V));r['result']='SHORE_PREVIEW_RESTORED_AND_MAP_RELOADED'
 elif mode=='DRESSING':
  terrain=U.find_object(None,next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic')['component']);inverse=terrain.get_world_transform();items=[];meshes={}
  for ap,a in s['before']['actors'].items():
   for cp,c in a['components'].items():
    if not c.get('observable_render_eligible') or not c.get('mesh') or a['label']=='Island02_Continuous69_Diagnostic':continue
    comp=U.find_object(None,cp)
    for index in range(comp.get_instance_count()) if isinstance(comp,U.InstancedStaticMeshComponent) else [-1]:
     tr=comp.get_instance_transform(index,True) if index>=0 else comp.get_world_transform();p=inverse.inverse_transform_location(tr.translation)
     if not (-3400<p.x<3700 and 21400<p.y<24300 and -750<p.z<200):continue
     mesh=comp.static_mesh;b=mesh.get_bounding_box();corners=[N.xyz(inverse.inverse_transform_location(tr.transform_location(U.Vector(x,y,z)))) for x in [b.min.x,b.max.x] for y in [b.min.y,b.max.y] for z in [b.min.z,b.max.z]]
     items.append(dict(actor=ap,label=a['label'],component=cp,instance=index,local_position_cm=N.xyz(p),world_transform=V.A.transform(tr),local_transform=c['instance_local_transforms'][index] if index>=0 else c['relative_transform'],mesh=c['mesh'],bounds_local_cm=corners))
     if c['mesh'] not in meshes:
      meshes[c['mesh']]=dict(bounds=[N.xyz(b.min),N.xyz(b.max)],vertices=[N.xyz(v) for i in range(mesh.get_num_sections(0)) for v in U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)[0]])
  N.write(H/'dressing-inspection.json',dict(items=items,meshes=meshes));r.update(result='SHORE_DRESSING_INSPECTED',items=len(items),meshes=len(meshes))
 elif mode=='STONE_APPLY':
  assert s.get('applied') and not s.get('stone_controls');proposal=read(H/'stone-proposal.json');verify(s,O.observe(U,V));controls={};actual=[]
  for row in proposal['rows']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['instance'],False);t.translation=U.Vector(*row['new_transform'][:3]);assert c.update_instance_transform(row['instance'],t,False,True,True)
  after=O.observe(U,V)
  for row in proposal['rows']:
   c=after['actors'][row['actor']]['components'][row['component']];pose=c['instance_local_transforms'][row['instance']];assert math.dist(pose[:3],row['new_transform'][:3])<.02;controls.setdefault(row['component'],dict(actor=row['actor'],transforms_sha256=c['instance_transforms_sha256'],poses={}));controls[row['component']]['poses'][row['instance']]=pose;actual.append(dict(row,actual_transform=pose))
  s['stone_controls']=controls;N.write(H/'stone-actual.json',dict(result='STONES_RESEATED_READ_BACK',rows=actual));r.update(result='SUBMERGED_STONES_RESEATED',moved=len(actual))
 elif mode in ['LOD_INSPECT','LOD_BUILD','DUMP','DUMP_COLORS']:
  r.update(runpy.run_path(str(H/'qualification-native.py'))['main'](N,s,mode))
 elif mode=='HOME_EDGE_INSPECT':
  rows=[]
  for ap,a in s['before']['actors'].items():
   for cp,c in a['components'].items():
    if not c.get('observable_render_eligible') or not c.get('mesh') or c.get('instance_count') or a['label']=='GEN_Sea':continue
    comp=U.find_object(None,cp);centre,extent,_=U.SystemLibrary.get_component_bounds(comp);mn=centre-extent;mx=centre+extent
    if mn.x>-3500 or mx.x<-6000 or mn.y>-14500 or mx.y<-18000 or mn.z>400 or mx.z<-800:continue
    rows.append(dict(actor=ap,label=a['label'],component=cp,facts=c,bounds=[N.xyz(mn),N.xyz(mx)]))
  N.write(H/'home-edge-inspection.json',rows);r.update(result='HOME_EDGE_RECEIVERS_INSPECTED',targets=[dict(label=x['label'],bounds=x['bounds']) for x in rows])
 elif mode=='CONTACTS':
  assert s.get('applied');r.update(runpy.run_path(str(H/'contacts-native.py'))['main'](N,s,world))
 elif mode=='WATER_IMPORT':
  assert not s.get('water_candidate');r.update(runpy.run_path(str(H/'water-native.py'))['main'](N,s,world))
 elif mode=='WATER_APPLY':
  assert s.get('water_candidate') and not s.get('water_applied');row=next(x for x in s['rows'] if x['label']=='GEN_Sea');c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(s['water_candidate']));s['water_applied']=True;r['result']='MATCHED_SHORE_OPTICS_PREVIEW'
 elif mode=='EXPORT_SHORE':
  for row in s['rows']:
   if row['label']=='GEN_Sea':continue
   comp=U.find_object(None,row['component']);m=comp.static_mesh;sections=[]
   for i in range(m.get_num_sections(0)):
    if row['label']=='Island02_Continuous69_Diagnostic' and i not in [1,3,4,6]:continue
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(section=i,vertices_cm=[N.xyz(comp.get_world_transform().transform_location(v)) for v in d[0]],local_vertices_cm=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals_local=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
   (H/(row['label']+'-geometry.json.gz')).write_bytes(gzip.compress(json.dumps(dict(metadata=row,sections=sections)).encode(),mtime=0))
  r['result']='CURRENT_SHORE_GEOMETRY_EXPORTED_READONLY'
 elif mode=='MATERIALS':
  E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');Q=N.module('probe_production_water');graphs={}
  for row in s['rows']:
   for path in row['facts']['materials']:
    if path in graphs:continue
    mi=U.load_asset(path);mat=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstanceConstant) else mi
    sig,g=W.graph_proof(N,mat);entry=dict(parent=mat.get_path_name(),signature=sig,graph=g,parameters={})
    if isinstance(mi,U.MaterialInstanceConstant):
     for kind in ['scalar','vector','texture']:
      getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');entry['parameters'][kind]={str(n):Q.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
    graphs[path]=entry
  N.write(H/'materials.json',graphs);r.update(result='SHORE_MATERIALS_INSPECTED',materials=len(graphs))
 elif mode in ['FORCE_LOD0','RESTORE_LOD']:
  assert s['forced']==(mode=='RESTORE_LOD')
  for row in s['rows']:
   if row['label']=='GEN_Sea':continue
   U.find_object(None,row['component']).set_forced_lod_model(1 if mode=='FORCE_LOD0' else row['forced_lod_model'])
  s['forced']=mode=='FORCE_LOD0';r['result']='SHORE_LOD_DIAGNOSTIC_SET'
 elif mode in ['HIDE_WATER','SHOW_WATER']:
  assert s['water_hidden']==(mode=='SHOW_WATER');row=next(x for x in s['rows'] if x['label']=='GEN_Sea');a=U.find_object(None,row['actor']);a.set_is_temporarily_hidden_in_editor(mode=='HIDE_WATER');s['water_hidden']=mode=='HIDE_WATER';r['result']='EDITOR_WATER_VISIBILITY_DIAGNOSTIC_SET'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SHORE_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('applied') and not s['water_hidden'] and not s['forced'];verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SHORE_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='SAVE':
  assert s.get('applied') and s.get('water_applied') and s.get('stone_controls') and not s.get('saved');assert not s['water_hidden'] and not s['forced'];proof=read(H/'visual-review.json');assert proof['reviewed'] and proof['native_accepted_for_delivery'];assert read(H/'contacts-final.json')['failed']==0;assert read(H/'native-fidelity.json')['result']=='SHORE_RENDER_SOURCE_FIDELITY_PASS';source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];assert U.load_asset(s['candidate']).get_num_lods()==3
  before=O.observe(U,V);verify(s,before);assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(s['candidate']),False);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));packages=read(H/'water-import.json')['packages'];p='unreal/SeaplaneVR/Content/'+s['candidate'][6:].split('.')[0]+'.uasset';packages[p]=N.sha(N.ROOT/p)
  for p,d in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==d,p
  r.update(result='NATURAL_SHORE_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages=packages,source_blends={Path(source['source']).name:source['sha256']},stone_source_pending=True,stone_instances=sum(len(x['poses']) for x in s['stone_controls'].values()),actor_count=len(after['actors']));N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_SHORE_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
