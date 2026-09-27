"""Serial Unreal MCP connected-cliff preview. Art acceptance precedes delivery."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa228_connected_cliff';DEST='/Game/SeaplaneVR/Islands/HomeCoastConnected_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 if s.get('applied'):
  for row in s['bindings']:expected['actors'][row['actor']]['components'][row['component']]['mesh']=s['candidates'][row['key']]
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));proof=read(H/'connected-source-manifest.json');assert N.sha(Path(proof['source']))==proof['sha256'];bindings=read(H/'connected-bindings.json');assert len(bindings)==6;facts=[];originals={}
  for b in bindings:
   c=w['actors'][b['actor']]['components'][b['component']];assert c['mesh']==b['mesh'] and c['world_transform']==b['transform'] and c['materials']==b['materials'];p=N.ROOT/('unreal/SeaplaneVR/Content/'+b['mesh'][6:].split('.')[0]+'.uasset');originals[str(p)]=N.sha(p)
  for key in ['coast','upper']:
   m=U.load_asset(next(b['mesh'] for b in bindings if b['key']==key));facts.append(dict(key=key,triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),sections=m.get_num_sections(0),collision=str(m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))))
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),bindings=bindings,candidates={},originals=originals);setattr(U,KEY,s);r.update(result='H227_CONNECTED_CLIFF_INSPECTED',actors=len(w['actors']),meshes=facts);N.write(H/'connected-native-inspection.json',r)
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='IMPORT':
  verify(s,O.observe(U,V));assert not s['candidates'];out=[]
  for e in read(H/'connected-export-manifest.json')['meshes']:
   assert N.sha(Path(e['fbx']))==e['sha256'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+e['mesh']);I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(Path(e['fbx']));task=U.AssetImportTask();task.filename=e['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);assert mesh.get_name()==e['mesh'] and mesh.get_num_triangles(0)==e['triangles'];old=U.load_asset(next(b['mesh'] for b in s['bindings'] if b['key']==e['key']));sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));mesh.set_editor_property('static_materials',old.get_editor_property('static_materials'))
   for k in ['collision_trace_flag','double_sided_geometry']:mesh.get_editor_property('body_setup').set_editor_property(k,old.get_editor_property('body_setup').get_editor_property(k))
   for j in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,j)
   mesh.set_editor_property('lod_for_collision',old.get_editor_property('lod_for_collision'));s['candidates'][e['key']]=mesh.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);out.append(dict(key=e['key'],mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0)))
  r.update(result='CONNECTED_CLIFFS_IMPORTED_UNASSIGNED',meshes=out);N.write(H/'connected-import.json',r)
 elif mode=='APPLY':
  assert len(s['candidates'])==2 and not s.get('applied');verify(s,O.observe(U,V))
  for b in s['bindings']:
   c=U.find_object(None,b['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['candidates'][b['key']]))
  s['applied']=True;r.update(result='UNSAVED_CONNECTED_CLIFF_PREVIEW',changed_bindings=6,all_dressing_unchanged=True)
 elif mode=='DUMP':
  verify(s,O.observe(U,V));rows=[]
  for key,path in s['candidates'].items():
   m=U.load_asset(path)
   for j in range(m.get_num_sections(0)):
    q=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);p=H/('connected-native-'+key+'-%d.json.gz'%j);p.write_bytes(gzip.compress(json.dumps(dict(vertices=[N.xyz(v) for v in q[0]],triangles=list(q[1]),normals=[N.xyz(v) for v in q[2]],uvs=[[v.x,v.y] for v in q[3]])).encode(),mtime=0));rows.append(dict(key=key,section=j,file=p.name,sha256=N.sha(p),triangles=len(q[1])//3))
  N.write(H/'connected-native-dump.json',dict(rows=rows));r.update(result='CONNECTED_NATIVE_GEOMETRY_EXPORTED',triangles=sum(q['triangles'] for q in rows))
 elif mode=='RESTORE':
  assert s.get('applied');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['applied']=False;r['result']='SAVED_H227_RESTORED'
 elif mode=='DISCARD_TRIAL_ASSETS':
  assert not s.get('applied') and len(s['candidates'])==2;verify(s,O.observe(U,V));expected={e['key']:DEST+'/'+e['mesh']+'.'+e['mesh'] for e in read(H/'connected-export-manifest.json')['meshes']};assert s['candidates']==expected
  for p,digest in s['originals'].items():assert N.sha(Path(p))==digest
  removed=[]
  for key,path in s['candidates'].items():
   assert not any(c.get('mesh')==path for a in s['before']['actors'].values() for c in a.get('components',{}).values());assert U.EditorAssetLibrary.does_asset_exist(path);assert U.EditorAssetLibrary.delete_asset(path);assert not U.EditorAssetLibrary.does_asset_exist(path);removed.append(path)
  s['candidates']={};r.update(result='UNASSIGNED_OWNED_TRIAL_ASSETS_REMOVED',removed=removed);N.write(H/'connected-trial-assets-removed.json',r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='CONNECTED_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('applied');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CONNECTED_PREVIEW_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
