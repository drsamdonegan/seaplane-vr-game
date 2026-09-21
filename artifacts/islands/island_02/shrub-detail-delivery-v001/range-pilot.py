"""Review an earlier far-LOD transition without changing any shrub geometry."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,hashlib,array,runpy
H=Path(__file__).parent;KEY='_island02_shrub_range02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active');assert read(N.ROOT/'gates/mcp/aaa105-shrub-delivery-1/editor-process.json')['pid']==os.getpid();out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 stable=lambda v:re.sub(r'0x[0-9A-Fa-f]+','ADDR',R.encode(v))
 def signature(mesh):
  rows=[]
  for lod in range(4):
   sections=[]
   for i in range(mesh.get_num_sections(lod)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);sig={}
    for key,typ,values in [('positions','f',(v for p in d[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in d[2] for v in (p.x,p.y,p.z))),('uvs','f',(v for p in d[3] for v in (p.x,p.y))),('indices','I',d[1])]:sig[key]=hashlib.sha256(array.array(typ,values).tobytes()).hexdigest()
    sections.append(dict(slot=sub.get_lod_material_slot(mesh,lod,i),collision=sub.is_section_collision_enabled(mesh,lod,i),buffers=sig))
   rows.append(dict(lod=lod,triangles=mesh.get_num_triangles(lod),build=stable(sub.get_lod_build_settings(mesh,lod)),sections=sections))
  return dict(lods=rows,bounds=stable(mesh.get_bounds()),materials=[mesh.get_material(i).get_path_name() for i in range(3)])
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only shrub range mesh references changed');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha']
  for row in read(H/'candidate.json')['changes']:
   c=U.find_object(None,row['component']);assert c.get_lod_distance_scale()==row['lod_distance_scale'] and c.get_editor_property('forced_lod_model')==0 and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
 def select(wanted):
  assert not s.get('saved')
  expected=copy.deepcopy(s['before'])
  for row in read(H/'candidate.json')['changes']:
   c=U.find_object(None,row['component']);old=row['new_mesh'];index=old.split('.')[-1][-2:];path=read(H/('range-asset-'+index+'.json'))['mesh'] if wanted else old;mesh=U.load_asset(path)
   if c.static_mesh!=mesh:c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
   for a in expected['actors'].values():
    if row['component'] in a['components']:a['components'][row['component']]['mesh']=mesh.get_path_name()
  s.update(after=expected,selected=wanted);verify()
 def select_targeted(wanted):
  assert not s.get('saved');expected=copy.deepcopy(s['before'])
  for row in read(H/'candidate.json')['changes']:
   c=U.find_object(None,row['component']);path=row['new_mesh'] if wanted and row['lod_distance_scale']<.3 else row['old_mesh'];mesh=U.load_asset(path)
   if c.static_mesh!=mesh:c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
   for a in expected['actors'].values():
    if row['component'] in a['components']:a['components'][row['component']]['mesh']=mesh.get_path_name()
  s.update(after=expected,selected=wanted,profile='fine_understorey_only' if wanted else 'original_all');verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))),'Saved first shrub delivery exact');s=dict(before=w,after=w,selected=False,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),map_sha=read(H/'production-manifest.json')['map_sha256']);setattr(U,KEY,s);r.update(result='SHRUB_RANGE_BASELINE_INSPECTED',assets=[])
   for index in ('00','01','02'):
    old=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShrubDetail_V1Trial/SM_Island02_ShrubSprays01_'+index);r['assets'].append(dict(index=index,mesh=old.get_path_name(),screens=list(sub.get_lod_screen_sizes(old)),signature=signature(old)))
   N.write(H/'range-inspection.json',r)
  else:
   assert s;verify()
   if mode.startswith('PREPARE_'):
    index=mode[-2:];meta=next(x for x in read(H/'range-inspection.json')['assets'] if x['index']==index);old=U.load_asset(meta['mesh']);assert signature(old)==meta['signature'];dest='/Game/SeaplaneVR/Islands/Island02/ShrubDetail_V2Trial/SM_Island02_ShrubSprays02_'+index;assert not U.EditorAssetLibrary.does_asset_exist(dest);mesh=U.EditorAssetLibrary.duplicate_asset(meta['mesh'],dest);screens=list(meta['screens']);screens[3]=.03;assert sub.set_lod_screen_sizes(mesh,screens);assert signature(mesh)==meta['signature'];assert max(abs(a-b) for a,b in zip(sub.get_lod_screen_sizes(mesh),screens))<1e-7;assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='SHRUB_RANGE_ASSET_SAVED',mesh=mesh.get_path_name(),index=index,source=meta['mesh'],screens=list(sub.get_lod_screen_sizes(mesh)),all_native_buffers_exact=True,asset_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')));N.write(H/('range-asset-'+index+'.json'),r)
   elif mode=='SELECT':select(True);r.update(result='SHRUB_RANGE_PREVIEW_SELECTED',saved=False)
   elif mode=='TARGETED_SELECT':select_targeted(True);r.update(result='FINE_UNDERSTOREY_PREVIEW_SELECTED',fine_instances=420,original_large_instances=589,saved=False)
   elif mode=='TARGETED_TIMING_START':
    assert s.get('profile')=='fine_understorey_only';return runpy.run_path(str(H.with_name('shrub-detail-review-v001')/'perf.py'))['start'](N,s,out,run_id,observe,select_targeted,True)
   elif mode=='LOG_LODS_CURRENT':
    p,q=ed.get_level_viewport_camera_info();U.log('AAA105_FOLIAGE_DIAGNOSTIC '+run_id);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.LogFoliageFrame');level.editor_invalidate_viewports();r.update(result='FOLIAGE_FRAME_LOG_REQUESTED',profile=s.get('profile'),camera=dict(position_cm=N.xyz(p),rotation_deg=[q.pitch,q.yaw,q.roll]))
   elif mode in ('LOG_LODS_V1','LOG_LODS_V2'):
    select(mode=='LOG_LODS_V2');p,q=ed.get_level_viewport_camera_info();U.log('AAA105_FOLIAGE_DIAGNOSTIC '+run_id);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.LogFoliageFrame');level.editor_invalidate_viewports();r.update(result='FOLIAGE_FRAME_LOG_REQUESTED',selected_v2=s['selected'],camera=dict(position_cm=N.xyz(p),rotation_deg=[q.pitch,q.yaw,q.roll]),log='gates/mcp/aaa105-shrub-delivery-3/editor.log')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='TIMING_START':return runpy.run_path(str(H.with_name('shrub-detail-review-v001')/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_WALL':
    assert s['selected'];s['motion_kind']='wall';return runpy.run_path(str(H.with_name('shrub-detail-review-v001')/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PROMOTE_TARGETED':
    assert s.get('profile')=='fine_understorey_only' and s['selected'] and not s.get('saved');assert read(H/'targeted-visual-review.json')['result']=='RETAIN_FINE_UNDERSTOREY_FOR_DELIVERY';assert not (H/'production-v1-manifest.json').exists()
    for src,dest in [('production-manifest.json','production-v1-manifest.json'),('production-world.json.gz','production-v1-world.json.gz'),('candidate.json','candidate-v1.json'),('scope-verification.json','scope-v1-verification.json'),('island-cook-verification.json','island-cook-v1-verification.json'),('fresh-production.json','fresh-v1-production.json')]: (H/dest).write_bytes((H/src).read_bytes())
    candidate=read(H/'candidate.json');candidate['changes']=[r for r in candidate['changes'] if r['lod_distance_scale']<.3];assert len(candidate['changes'])==3 and sum(r['instances'] for r in candidate['changes'])==420;candidate['selection_scope']='Finer LOD2 leaves on420small understorey plants only;589larger shrubs retain their original meshes and all original LODs.'
    file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeTargetedShrubs.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha'];assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();N.write(H/'candidate.json',candidate);(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='FINE_UNDERSTOREY_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,groups=3,plants=420,unchanged_larger_shrubs=589,package_pending=True);assert r['built_data_sha256']==read(H/'production-v1-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='PROMOTE':
    assert s['selected'] and not s.get('saved');assert read(H/'range-visual-review.json')['result']=='RETAIN_RANGE02_FOR_DELIVERY';assert not (H/'production-v1-manifest.json').exists()
    for src,dest in [('production-manifest.json','production-v1-manifest.json'),('production-world.json.gz','production-v1-world.json.gz'),('candidate.json','candidate-v1.json')]: (H/dest).write_bytes((H/src).read_bytes())
    candidate=read(H/'candidate.json');candidate['new_assets']=[read(H/('range-asset-'+i+'.json')) for i in ('00','01','02')]
    for row in candidate['changes']:row['new_mesh']=next(a['mesh'] for a in candidate['new_assets'] if a['index']==row['new_mesh'].split('.')[-1][-2:])
    candidate['range_change']=dict(far_screen_before=.02,far_screen_after=.03,all_geometry_materials_build_bounds_exact=True);file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeShrubRange02.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha'];assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();N.write(H/'candidate.json',candidate);(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='SHRUB_RANGE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,groups=6,plants=1009,far_screen_size=.03,package_pending=True);assert r['built_data_sha256']==read(H/'production-v1-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
    if not s.get('saved'):s.update(after=s['before'],selected=False)
    verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHRUB_RANGE_SAVED_CLOSED' if s.get('saved') else 'SHRUB_RANGE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
