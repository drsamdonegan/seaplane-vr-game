"""Serial attribution of entrance water fields; with guarded in-place promotion after actual visual review."""
from pathlib import Path
import copy,gzip,json,os,re,runpy,traceback
H=Path(__file__).parent;S=H.with_name('entrance-fields-v001');P=H.with_name('compact-shrub-delivery-v001');KEY='_island02_entrance_review1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 assert mode not in ('PREPARE','PREPARE_LAYERS','PREPARE_SHADOW','PREPARE_VOLUME','RECOVER_VOLUME') and not mode.startswith('SAMPLE_ARCH_'),'This review reuses existing assets only'
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 assert read(N.ROOT/'gates/mcp/aaa111-entrance-review-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared water diagnostic binding');b=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==(s.get('map_sha',b[key]) if key=='map_sha256' else b[key])
 def select(name):
  c=U.find_object(None,s['target']);s['after']=copy.deepcopy(s['before']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  if name=='ORIGINAL':values=row['override_materials']
  else:
   choices=read(S/'diagnostics.json')['instances'].copy()
   if (S/'diagnostics-layers.json').exists():choices.update(read(S/'diagnostics-layers.json')['instances'])
   if (S/'volume-candidate.json').exists():choices['VOLUME_CANDIDATE']=read(S/'volume-candidate.json')['material']
   if (S/'shadow-candidate.json').exists():choices['SHADOW_CANDIDATE']=read(S/'shadow-candidate.json')['material']
   path=choices[name];row['materials'][0]=path;row['override_materials'][0]=path;values=row['override_materials'];E.get_statistics(U.load_asset(path))
  c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in values]);s['selected']=name;verify()
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();world=observe();baseline=norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes())));wanted=norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))) if mode=='OPEN_PRODUCTION' else baseline;V.C.equal(world,wanted,'Current production625actors exact')
   a=next(a for a in world['actors'].values() if a['label']=='GEN_Sea');cp=next(k for k,c in a['components'].items() if c.get('mesh'));mi=U.find_object(None,cp).get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);known=read(S/'shadow-candidate.json') if mode=='OPEN_PRODUCTION' else read(H.with_name('lagoon-sunlight-v001')/'candidate.json');assert mi.get_path_name()==known['material'] and sig==known['signature']
   s=dict(before=baseline,after=copy.deepcopy(world),target=cp,original=read(H.with_name('lagoon-sunlight-v001')/'candidate.json')['material'],selected='SHADOW_CANDIDATE' if mode=='OPEN_PRODUCTION' else 'ORIGINAL',saved=mode=='OPEN_PRODUCTION',map_sha=read((H if mode=='OPEN_PRODUCTION' else P)/'production-manifest.json')['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);E.get_statistics(mi)
   N.write(H/('fresh-production.json' if mode=='OPEN_PRODUCTION' else 'inspection.json'),dict(material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph,actors=625));r['result']='ENTRANCE_CURRENT_FIELDS_INSPECTED'
  else:
   assert s
   if mode=='INITIALIZE_SAVE_STATE':
    assert 'saved' not in s and not (H/'production-manifest.json').exists() and not (H/'JourneyBeforeEntranceLight.umap.rollback').exists()
    verify();s.update(saved=False,map_sha=read(P/'production-manifest.json')['map_sha256']);r['result']='ENTRANCE_EXISTING_REVIEW_STATE_ADOPTED';N.write(out/'result.json',r);return json.dumps(r)
   if mode=='RECOVER_VOLUME':
    V.C.equal(observe(),s['after'],'World exact during owned shader repair');r.update(runpy.run_path(str(H/'prepare-volume.py'))['run'](N,H,True));verify();N.write(out/'result.json',r);return json.dumps(r)
   verify()
   if mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,H))
   elif mode=='PREPARE_LAYERS':r.update(runpy.run_path(str(H/'prepare-layers.py'))['run'](N,H))
   elif mode.startswith('SAMPLE_ARCH_'):
    first=int(mode.split('_')[-1]);assert first in (0,32,64,96);file=H/('arch-rays-%03d.json'%first);assert not file.exists()
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a.get_actor_label()!='Island02_Continuous69_Diagnostic'];assert len(actors)-len(ignore)==1
    sun=next(a for a in actors if a.get_actor_label()=='Sun');light=sun.get_component_by_class(U.DirectionalLightComponent);direction=-light.get_forward_vector();p=read(H.with_name('massing-v035')/'runtime-config.json');probe=N.module('probe_journey_spawn');rows=[]
    for y in range(first,first+32):
     for x in range(128):
      point=N.local_world(p,[-60+(x+.5)*120/128,-20+(y+.5)*165/128,.02]);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),point,point+direction*200000,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));rows.append(dict(x=x,y=y,visible=not hit['blocking_hit'],distance_cm=hit.get('distance_cm'),actor=hit.get('actor')))
    N.write(file,rows);r.update(result='ARCH_SUNLIGHT_RAYS_SAMPLED',first_row=first,rays=len(rows),occluded=sum(not x['visible'] for x in rows),sun_to_light=N.xyz(direction))
   elif mode=='PREPARE_SHADOW':r.update(runpy.run_path(str(H/'prepare-shadow.py'))['run'](N,H))
   elif mode=='PREPARE_VOLUME':r.update(runpy.run_path(str(H/'prepare-volume.py'))['run'](N,H))
   elif mode=='VERIFY_ASSETS':
    files={}
    for name in ('diagnostics.json','diagnostics-layers.json','volume-candidate.json','shadow-candidate.json'):
     record=read(S/name);assert W.graph_proof(N,U.load_asset(record['parent']))[0]==record['signature'];files.update(record['packages'])
    for name,digest in files.items():assert N.sha(N.ROOT/name)==digest,name
    E.get_statistics(U.load_asset(read(S/'shadow-candidate.json')['material']));r.update(result='ENTRANCE_SAVED_ASSETS_VERIFIED',packages=len(files));N.write(H/('asset-verification-%d.json'%os.getpid()),r)
   elif mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_'));r.update(result='ENTRANCE_FIELD_SELECTED',selected=s['selected'])
   elif mode=='PERF_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_ENTRANCE':
    s['motion_kind']='entrance';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected']=='SHADOW_CANDIDATE' and not s['saved'] and not (H/'production-manifest.json').exists()
    assert read(H/'visual-review.json')['result']=='ENTRANCE_VOLUME02_ACCEPTED_FOR_BOUNDED_INTEGRATION'
    candidate=read(S/'shadow-candidate.json');assert W.graph_proof(N,U.load_asset(candidate['parent']))[0]==candidate['signature']
    for name,digest in candidate['packages'].items():assert N.sha(N.ROOT/name)==digest
    file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeEntranceLight.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha']
    component=U.find_object(None,s['target']);component.get_owner().modify();component.modify();component.set_material(0,U.load_asset(candidate['material']));verify();assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world()
    (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='ENTRANCE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data_sha256=read(P/'production-manifest.json')['built_data_sha256'],actors=625,material=candidate['material'],package_pending=True);N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    if not s.get('saved') and s['selected']!='ORIGINAL':select('ORIGINAL')
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ENTRANCE_PRODUCTION_CLOSED' if s.get('saved') else 'ENTRANCE_FIELDS_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
