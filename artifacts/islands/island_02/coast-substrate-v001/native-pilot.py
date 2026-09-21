"""Serial native layer isolation, with restoration and no saved scene mutations."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('coast-finish-v001');KEY='_island02_coast_substrate1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa77-coast-substrate-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared transient visibility/material change');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def visibility(name):
  for key,cpath in s['targets'].items():
   c=U.find_object(None,cpath);visible=key!=name;c.set_visibility(visible,False);s['after']['actors'][c.get_owner().get_path_name()]['components'][cpath]['visible']=visible;s['after']['actors'][c.get_owner().get_path_name()]['components'][cpath]['observable_render_eligible']=visible
  s['selected']=name
 def select(label):
  c=U.find_object(None,s['targets']['water']);old=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['materials'][0];fields=read(H.with_name('coast-diagnostic-v001')/'fields-manifest.json')['candidates']
  if (H/'trials-manifest.json').exists():fields.update(read(H/'trials-manifest.json')['candidates'])
  path=old if label=='RESTORE' else fields[label]['material'];c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
  for k in ('materials','override_materials'):row[k]=[path]
  s['field']=label;return dict(result='DIAGNOSTIC_FIELD_SELECTED',field=label,material=path)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA75 full world exact')
   labels={'shelf':'Island02_CoastShelf03_TRIAL','apron':'Island02_EntranceApron01','water':'GEN_Sea','deep':'GEN_DeepOcean'};targets={}
   for key,label in labels.items():
    actor=next(a for a in actual['actors'].values() if a['label']==label);targets[key]=next(k for k,c in actor['components'].items() if c.get('mesh'));assert actor['components'][targets[key]]['visible']
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,selected='none');setattr(U,KEY,s);r.update(result='COAST_DIAGNOSTIC_OPENED',actors=len(actual['actors']),targets=targets);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid()
   if mode=='RECOVER_RESTORE':
    actual=observe();expected=copy.deepcopy(s['after'])
    for a in expected['actors'].values():
     if a['label'] not in ('Island02_Continuous69_Diagnostic','Island02_EntranceApron01','Island02_CoastShelf03_TRIAL'):continue
     for cp,crow in a['components'].items():
      if crow.get('mesh'):crow['override_materials']=crow['materials']
    V.C.equal(norm(actual),norm(expected),'Restore failure is only expanded default material overrides')
    for a in s['after']['actors'].values():
     if a['label'] not in ('Island02_Continuous69_Diagnostic','Island02_EntranceApron01','Island02_CoastShelf03_TRIAL'):continue
     for cp,crow in a['components'].items():
      if crow.get('mesh'):U.find_object(None,cp).set_editor_property('override_materials',[U.load_asset(p) if p else None for p in crow['override_materials']])
   verify()
   if mode=='RECOVER_RESTORE':r['result']='EXACT_DEFAULT_OVERRIDES_RESTORED'
   elif mode=='INSPECT':
    rows=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     if not a.get_actor_label().startswith('Island02'):continue
     for c in a.get_components_by_class(U.MeshComponent):
      rows.append(dict(label=a.get_actor_label(),component=c.get_path_name(),type=c.get_class().get_name(),materials=[m.get_path_name() if m else None for m in c.get_materials()],bounds=str(c.get_local_bounds()) if hasattr(c,'get_local_bounds') else None))
    N.write(H/'substrate-inspection.json',rows);r.update(result='SUBSTRATE_INSPECTED',components=len(rows))
   elif mode=='VERIFY_NEW':
    W=N.module('new_island_water_native');rows=[];neutral=read(H/'neutral-manifest.json');sources=[(neutral['path'],neutral)]
    for item in read(H/'trials-manifest.json')['candidates'].values():sources.append((item['parent'],item))
    for path,item in sources:
     sig,graph=W.graph_proof(N,U.load_asset(path));assert sig==item['signature'];V.C.equal(graph,item['graph'],'Saved new graph exact');assert not item['compile_errors']
     paths=[path]
     if item.get('material'):
      assert U.load_asset(item['material']).get_editor_property('parent').get_path_name()==path;paths.append(item['material'])
     for asset in paths:
      file=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.split('.')[0][6:]+'.uasset');rows.append(dict(path=asset,sha256=N.sha(file)))
    if (H/'asset-hashes.json').exists():V.C.equal(rows,read(H/'asset-hashes.json'),'Fresh new packages exact')
    else:N.write(H/'asset-hashes.json',rows)
    r.update(result='NEW_ASSETS_VERIFIED',packages=rows);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='PREPARE_REFRACTED':r.update(runpy.run_path(str(H/'trials.py'))['prepare'](N))
   elif mode=='PREPARE_NEUTRAL':
    path='/Game/SeaplaneVR/Islands/Island02/CoastSubstrate_V1Trial/M_NeutralSubstrate';assert not U.EditorAssetLibrary.does_asset_exist(path)
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_NeutralSubstrate',path.rsplit('/',1)[0],U.Material,U.MaterialFactoryNew());mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
    node=U.MaterialEditingLibrary.create_material_expression(mat,U.MaterialExpressionConstant3Vector);node.set_editor_property('constant',U.LinearColor(.18,.18,.18,1));assert U.MaterialEditingLibrary.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
    errors=list(U.MaterialEditingLibrary.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    sig,graph=N.module('new_island_water_native').graph_proof(N,mat);N.write(H/'neutral-manifest.json',dict(path=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors));r['result']='NEUTRAL_DIAGNOSTIC_SAVED'
   elif mode in ('SUBSTRATE_NEUTRAL','SUBSTRATE_RESTORE'):
    labels=['Island02_Continuous69_Diagnostic','Island02_EntranceApron01','Island02_CoastShelf03_TRIAL'];paths=[]
    for a in s['before']['actors'].values():
     if a['label'] not in labels:continue
     for cp,crow in a['components'].items():
      if not crow.get('mesh'):continue
      c=U.find_object(None,cp);original=crow['materials'];selected=original if mode.endswith('RESTORE') else [read(H/'neutral-manifest.json')['path']]*len(original)
      if mode.endswith('RESTORE'):c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in crow['override_materials']])
      else:
       for i,path in enumerate(selected):c.set_material(i,U.load_asset(path))
      row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp]
      for k in ('materials','override_materials'):row[k]=selected if mode.endswith('NEUTRAL') else crow[k]
      paths.append(cp)
    s['substrate']=mode;r.update(result='TRANSIENT_SUBSTRATE_BINDINGS_SET',components=paths)
   elif mode.startswith('HIDE_'):
    name=mode.removeprefix('HIDE_').lower();assert name in s['targets'] or name=='none';visibility(name);r.update(result='TRANSIENT_LAYER_VISIBILITY_SET',hidden=name)
   elif mode=='PREPARE_FIELDS':r.update(runpy.run_path(str(H/'fields.py'))['prepare'](N))
   elif mode=='PREPARE_COHERENT':r.update(runpy.run_path(str(H/'fields.py'))['coherent'](N))
   elif mode=='PREPARE_HIT_BOUND':r.update(runpy.run_path(str(H/'fields.py'))['hit_bound'](N))
   elif mode=='PREPARE_PASSAGE_HIT':r.update(runpy.run_path(str(H/'fields.py'))['hit_bound'](N,True))
   elif mode=='VERIFY_FIELDS':
    W=N.module('new_island_water_native');rows=[]
    for label,row in read(H.with_name('coast-diagnostic-v001')/'fields-manifest.json')['candidates'].items():
     sig,graph=W.graph_proof(N,U.load_asset(row['parent']));assert sig==row['signature'];V.C.equal(graph,row['graph'],'Saved field graph exact');assert U.load_asset(row['material']).get_editor_property('parent').get_path_name()==row['parent'];assert not row['compile_errors']
     for path in (row['parent'],row['material']):
      file=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');rows.append(dict(path=path,sha256=N.sha(file)))
    if (H/'asset-hashes.json').exists():V.C.equal(rows,read(H/'asset-hashes.json'),'Fresh package bytes exact')
    else:N.write(H/'asset-hashes.json',rows)
    r.update(result='DIAGNOSTIC_ASSETS_VERIFIED',packages=rows);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='MOTION_APPROACH':
    s['review_config']=read(H/'motion-configs.json')['approach'];s['review_name']='coast-diagnostic-'+s.get('field','RESTORE');return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_ABAB':
    assert s.get('field')=='PassageHit10';return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,lambda name:select('RESTORE' if name=='Baseline' else 'PassageHit10'),True)
   elif mode.startswith('FIELD_'):
    r.update(select(mode.removeprefix('FIELD_')))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(center=dict(position=[0,37,2.6],target=[0,220,12]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),aerial=dict(position=[230,-110,160],target=[0,165,20]),west=dict(position=[-255,150,65],target=[-120,145,-3]),inner=dict(position=[0,140,3],target=[0,233,18]));r.update(N.capture_view(p,out,name));r['hidden']=s['selected'];r['field']=s.get('field','RESTORE')
   elif mode=='CLOSE':
    visibility('none');V.C.equal(norm(s['after']),norm(s['before']),'All visibility/materials restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_DIAGNOSTIC_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
