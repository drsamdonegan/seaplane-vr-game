"""Controlled small-shrub detail diagnostic in the complete current island."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,runpy,array,hashlib
H=Path(__file__).parent;P=H.with_name('cliffside-growth-delivery-v001');KEY='_island02_shrub_detail1';TARGET='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.BP_VegHISM_C_131.HISM'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 assert read(N.ROOT/'gates/mcp/aaa104-shrub-detail-1/editor-process.json')['pid']==os.getpid();out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def settings():
  return {g['component']:dict(forced=int(U.find_object(None,g['component']).get_editor_property('forced_lod_model')),scale=float(U.find_object(None,g['component']).get_lod_distance_scale())) for g in s['groups']}
 def verify():
  N.clean_world(False);assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();V.C.equal(observe(),s.get('after',s['before']),'Only declared shrub mesh changes in full625actor world');V.C.equal(settings(),s['settings'],'Only explicit diagnostic LOD settings');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def select(wanted):
  expected=copy.deepcopy(s['before'])
  for g in s['groups']:
   index=g['mesh'].split('.')[-1][-2:];assert read(H/('native-verification-'+index+'.json'))['result']=='SHRUB_SOURCE_NATIVE_PASS';mesh=U.load_asset(read(H/('native-import-'+index+'.json'))['mesh'] if wanted else g['mesh']);c=U.find_object(None,g['component'])
   if c.static_mesh!=mesh:c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
   for a in expected['actors'].values():
    if g['component'] in a['components']:a['components'][g['component']]['mesh']=mesh.get_path_name()
  s.update(after=expected,selected=wanted);verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current delivered world exact');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);groups=[]
   for a in w['actors'].values():
    for cp,row in a['components'].items():
     if 'SmallPlant' not in str(row.get('mesh','')):continue
     c=U.find_object(None,cp);m=c.static_mesh;groups.append(dict(label=a['label'],component=cp,instances=c.get_instance_count(),mesh=m.get_path_name(),materials=row['materials'],lods=m.get_num_lods(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),forced=int(c.get_editor_property('forced_lod_model')),scale=float(c.get_lod_distance_scale()),setter_available=hasattr(c,'set_forced_lod_model')))
   assert len(groups)==6 and sum(g['instances'] for g in groups)==1009;s=dict(before=w,groups=groups,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);s['settings']=settings();s['original_settings']=settings();r.update(result='SMALL_SHRUBS_INSPECTED',groups=groups,target=TARGET,target_index=122,target_transform=N.pose(U.find_object(None,TARGET).get_instance_transform(122,True)));N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['settings']=settings()
   elif mode in ('FORCE_MODEL_1','FORCE_MODEL_2','FORCE_MODEL_3','AUTO'):
    c=U.find_object(None,TARGET);wanted=0 if mode=='AUTO' else int(mode[-1]);assert hasattr(c,'set_forced_lod_model');c.set_forced_lod_model(wanted);s['settings'][TARGET]['forced']=wanted;r.update(result='ONE_SHRUB_GROUP_LOD_DIAGNOSTIC',component=TARGET,forced_lod_model=wanted,instances=c.get_instance_count(),saved=False)
   elif mode.startswith('IMPORT_'):
    r.update(runpy.run_path(str(H/'native-import.py'))['main'](N,mode[-2:],out))
   elif mode=='VERIFY_SAVED_ASSETS':
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);R=N.module('probe_production_water');stable=lambda v:re.sub(r'0x[0-9A-Fa-f]+','ADDR',R.encode(v));rows=[]
    for index in ('00','01','02'):
     record=read(H/('native-import-'+index+'.json'));mesh=U.load_asset(record['mesh']);meta=record['metadata_before'];assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShrubDetail_V1Trial'/('SM_Island02_ShrubSprays01_'+index+'.uasset'))==record['asset_sha256'];assert mesh.get_num_lods()==4
     assert stable(mesh.get_bounds())==meta['bounds'];assert list(sub.get_lod_screen_sizes(mesh))==meta['screens'];assert [stable(sub.get_lod_build_settings(mesh,i)) for i in range(4)]==meta['build'];assert [mesh.get_material(i).get_path_name() for i in range(3)]==meta['materials']
     for old in meta['unchanged_lods']+[record['lod2']]:
      lod=old['lod'];assert mesh.get_num_sections(lod)==len(old['sections'])
      for section in old['sections']:
       i=section['section'];data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);assert sub.get_lod_material_slot(mesh,lod,i)==section['slot'];assert sub.is_section_collision_enabled(mesh,lod,i)==section['collision']
       for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:assert hashlib.sha256(array.array(typ,values).tobytes()).hexdigest()==section['files'][key]['sha256']
     rows.append(dict(mesh=record['mesh'],all_native_buffers_exact=True,asset_sha256=record['asset_sha256']))
    r.update(result='SHRUB_SAVED_ASSETS_FRESH_VERIFIED',rows=rows);N.write(H/'fresh-native-verification.json',r)
   elif mode=='SELECT_ALL':
    select(True);r.update(result='SHRUB_ALL_CANDIDATE_SELECTED',plants=1009,groups=6,saved=False)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_WALL':
    assert s.get('selected');s['motion_kind']='wall';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode in ('RESTORE','CLOSE'):
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=s['before'];s['settings']=s['original_settings'];verify();N.clean_world();r['result']='SHRUB_DIAGNOSTIC_RESTORED'
    if mode=='CLOSE':
     ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHRUB_DIAGNOSTIC_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
