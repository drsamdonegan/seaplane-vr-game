"""Serial native layer isolation, with restoration and no saved scene mutations."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('coast-finish-v001');KEY='_island02_water_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 P=H.with_name('coast-finish-v001')
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa81-water-delivery-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared transient visibility/material change');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha']
 def visibility(name):
  for key,cpath in s['targets'].items():
   c=U.find_object(None,cpath);visible=key!=name;c.set_visibility(visible,False);s['after']['actors'][c.get_owner().get_path_name()]['components'][cpath]['visible']=visible;s['after']['actors'][c.get_owner().get_path_name()]['components'][cpath]['observable_render_eligible']=visible
  s['selected']=name
 def select(label):
  c=U.find_object(None,s['targets']['water']);old=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['materials'][0];path=old if label=='RESTORE' else read(H.with_name('shallow-transmission-v001')/'fields-manifest.json')['candidates'][label]['material'];c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
  for k in ('materials','override_materials'):row[k]=[path]
  s['field']=label;return dict(result='DIAGNOSTIC_FIELD_SELECTED',field=label,material=path)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();P=H if (H/'production-manifest.json').exists() and not (H/'rollback-manifest.json').exists() else P;actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA75 full world exact')
   labels={'shelf':'Island02_CoastShelf03_TRIAL','apron':'Island02_EntranceApron01','water':'GEN_Sea','deep':'GEN_DeepOcean'};targets={}
   for key,label in labels.items():
    actor=next(a for a in actual['actors'].values() if a['label']==label);targets[key]=next(k for k,c in actor['components'].items() if c.get('mesh'));assert actor['components'][targets[key]]['visible']
   s=dict(map_sha=read(P/'production-manifest.json')['map_sha256'],pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,selected='none');setattr(U,KEY,s);r.update(result='COAST_DIAGNOSTIC_OPENED',actors=len(actual['actors']),targets=targets);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='ROLLBACK_REJECTED':
    r.update(runpy.run_path(str(H/'rollback.py'))['main'](N,s,observe))
   elif mode=='PROMOTE':
    r.update(runpy.run_path(str(H/'promote.py'))['main'](N,s,observe))
   elif mode.startswith('HIDE_'):
    name=mode.removeprefix('HIDE_').lower();assert name in s['targets'] or name=='none';visibility(name);r.update(result='TRANSIENT_LAYER_VISIBILITY_SET',hidden=name)
   elif mode=='TRACE_SHALLOWS':r.update(runpy.run_path(str(H/'shallow-probes.py'))['run'](N,s,H,out))
   elif mode=='TRACE_BOUNDARY':r.update(runpy.run_path(str(H/'traces.py'))['run'](N,s,H,out))
   elif mode=='PREPARE_FIELDS':r.update(runpy.run_path(str(H/'fields.py'))['prepare'](N))
   elif mode.startswith('PREPARE_TRIAL_'):r.update(runpy.run_path(str(H/'trials.py'))['prepare'](N,mode.removeprefix('PREPARE_TRIAL_')))
   elif mode=='PREPARE_HIT_BOUND':r.update(runpy.run_path(str(H/'fields.py'))['hit_bound'](N))
   elif mode=='PREPARE_PASSAGE_HIT':r.update(runpy.run_path(str(H/'fields.py'))['hit_bound'](N,True))
   elif mode=='VERIFY_FIELDS':
    W=N.module('new_island_water_native');rows=[]
    for label,row in read(H.with_name('shallow-transmission-v001')/'fields-manifest.json')['candidates'].items():
     sig,graph=W.graph_proof(N,U.load_asset(row['parent']));assert sig==row['signature'];V.C.equal(graph,row['graph'],'Saved field graph exact');assert U.load_asset(row['material']).get_editor_property('parent').get_path_name()==row['parent'];assert not row['compile_errors']
     for path in (row['parent'],row['material']):
      file=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');rows.append(dict(path=path,sha256=N.sha(file)))
    if (H.with_name('shallow-transmission-v001')/'asset-hashes-expanded.json').exists():V.C.equal(rows,read(H.with_name('shallow-transmission-v001')/'asset-hashes-expanded.json'),'Fresh package bytes exact')
    else:N.write(H/'asset-hashes-expanded.json',rows)
    r.update(result='DIAGNOSTIC_ASSETS_VERIFIED',packages=rows);N.write(H/('asset-verification-expanded-'+str(os.getpid())+'.json'),r)
   elif mode=='MOTION_APPROACH':
    s['review_config']=read(H/'motion-configs.json')['approach'];s['review_name']='coast-diagnostic-'+s.get('field','RESTORE');return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_ABAB':
    assert s.get('field')=='CoherentShallows18';return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,lambda name:select('RESTORE' if name=='Baseline' else 'CoherentShallows18'),True)
   elif mode.startswith('FIELD_'):
    r.update(select(mode.removeprefix('FIELD_')))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(center=dict(position=[0,37,2.6],target=[0,220,12]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),aerial=dict(position=[230,-110,160],target=[0,165,20]),west=dict(position=[-255,150,65],target=[-120,145,-3]),inner=dict(position=[0,140,3],target=[0,233,18]));p['review_cameras_local_m'].update(read(H/'extra-views.json'));r.update(N.capture_view(p,out,name));r['hidden']=s['selected'];r['field']=s.get('field','RESTORE')
   elif mode=='CLOSE':
    visibility('none');V.C.equal(norm(s['after']),norm(s['before']),'All visibility/materials restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_DIAGNOSTIC_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
