"""Inspect before any bounded water correction through serial official Unreal MCP."""
from pathlib import Path
import os,json,gzip,copy,traceback,runpy
H=Path(__file__).parent;KEY='_island02_lagoon_readability1';DEST='/Game/SeaplaneVR/Islands/Island02/LagoonReadability_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa44-lagoon-readability-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(O.observe(U,V),s['after'],'Only one declared sea material binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(s['parent']))[0]==s['signature']
 def select(name):
  assert name in ('Original','Frozen','Extinction','Live');path=s['material'] if name=='Original' else json.loads((H.with_name('water-radiance-v001')/'FrozenOriginal-prepared.json').read_text())['material'] if name=='Frozen' else json.loads((H/('live-prepared.json' if name=='Live' else 'extinction-prepared.json')).read_text())['material'];mi=U.load_asset(path);assert mi;c=U.find_object(None,s['component'])
  if c.get_material(0)!=mi:c.get_owner().modify();c.modify();c.set_material(0,mi)
  expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[mi.get_path_name()];s.update(after=expected,selected=name);verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=O.observe(U,V);V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Exact saved AAA43 world including Guns');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),component=c.get_path_name(),material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify()
   params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
   N.write(H/'inspection.json',dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph,parameters=params));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='LAGOON_READABILITY_INSPECTED',actors=593,material=s['material'],signature=sig)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());world=O.observe(U,V);before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved candidate including Guns');initial=json.loads((H/'inspection.json').read_text());live=json.loads((H/'live-prepared.json').read_text());c=U.load_object(None,W.recipe()['component']);assert c.get_material(0).get_path_name()==live['material'];expected=copy.deepcopy(before);row=expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];row['materials']=row['override_materials']=[live['material']];V.C.equal(world,expected,'Only sea material binding changed');assert saved['pid']!=os.getpid()
   check=runpy.run_path(str(H/'prepare-live.py'))['verify'](N,U.load_asset(initial['parent']),U.load_asset(initial['material']),U.load_asset(live['parent']),U.load_asset(live['material']));assert check['signature']==live['signature'];N.write(out/'reopened-material-proof.json',check)
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   s=dict(pid=os.getpid(),before=before,after=world,component=c.get_path_name(),material=initial['material'],parent=initial['parent'],signature=initial['signature'],selected='Live',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();r.update(saved,result='LAGOON_READABILITY_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='PREPARE_EXTINCTION':
    frozen=json.loads((H.with_name('water-radiance-v001')/'FrozenOriginal-prepared.json').read_text());src=U.load_asset(frozen['parent']);assert W.graph_proof(N,src)[0]==frozen['signature'];path=DEST+'/M_ColumnExtinction01';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),path);assert mat
    node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');before=node.get_editor_property('code');assert before=='float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));return lerp(A,1,smoothstep(1800,3200,Raw.x)*smoothstep(0,0.02,edge));'
    inputs=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Bed'));inputs.append(entry);node.set_editor_property('inputs',inputs);assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1'),'R',node,'Bed')
    node.set_editor_property('code','float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float mask=smoothstep(0,0.02,edge);float depth=lerp(Raw.x,max(Bed*Bed*5000,0),mask);return lerp(A,1,smoothstep(1800,3200,depth)*mask);')
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(frozen['material'],DEST+'/MI_ColumnExtinction01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
    sig,graph=W.graph_proof(N,mat);r.update(result='COLUMN_EXTINCTION_PREPARED_UNASSIGNED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,scope='Only Custom22 raw-depth opaque override uses actual destination column depth. Other depth, foam, refraction, reflection and home shader paths unchanged; 42-second comparison. Distinct from previous six-reroute DepthCoherence study.');N.write(H/'extinction-prepared.json',dict(r,graph=graph,original_custom22=before));verify()
   elif mode=='PREPARE_LIVE':r.update(runpy.run_path(str(H/'prepare-live.py'))['prepare'](N,s,DEST));verify()
   elif mode.startswith('SELECT_'):
    select(mode.removeprefix('SELECT_'));r.update(result='READABILITY_WATER_SELECTED',selected=s['selected'])
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V),lambda enabled:select('Live' if enabled else 'Original'),True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V))
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out));r['selected']=s['selected']
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]));name={'VIEW_ENTRANCE':'entrance_taxi','VIEW_OVERHEAD':'lagoon_overhead','VIEW_BACK':'beach_to_water','VIEW_WATER':'water_detail','VIEW_SHELF':'shelf_detail'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='READABILITY_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='Live' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';live=json.loads((H/'live-prepared.json').read_text());check=runpy.run_path(str(H/'prepare-live.py'))['verify'](N,U.load_asset(s['parent']),U.load_asset(s['material']),U.load_asset(live['parent']),U.load_asset(live['material']));assert check['signature']==live['signature'];N.write(out/'save-material-proof.json',check)
    mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLagoonReadability.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();saved={k:proof[k] for k in ('built_data_sha256','source_file','source_sha256','tree_source_sha256','tree_derivatives','grass_source_file','grass_source_sha256','actors','plants','pebbles','reef_stones','beach_grass','upper_grass')};saved.update(result='LAGOON_READABILITY_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],material=live['material'],parent=live['parent'],signature=live['signature'],material_bindings=1,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LagoonReadability_V1Trial').glob('*ColumnExtinction02.uasset')});assert len(saved['new_packages'])==2;s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(O.observe(U,V)).encode(),mtime=0));r.update(saved)
   elif mode=='CLOSE':
    assert s.get('saved') or s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_READABILITY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
