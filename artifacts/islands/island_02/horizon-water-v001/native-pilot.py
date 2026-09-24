"""Reversible native attribution of distant water speckles; controlled promotion after reviewed native evidence."""
from pathlib import Path
import copy,gzip,json,os,re,traceback,runpy
H=Path(__file__).parent;P=H.with_name('entrance-review-v001');KEY='_island02_horizon_water1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 assert read(N.ROOT/'gates/mcp/aaa115-horizon-water-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared transient horizon isolation');b=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==(s.get('map_sha',b[key]) if key=='map_sha256' else b[key])
 def restore():
  for name,value in s.get('console_restore',{}).items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),name+' '+str(value))
  s['console_restore']={}
  assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s.get('production',s['before'])),selected='SELECT_HorizonFiltered01' if s.get('saved') else 'ORIGINAL');verify();N.clean_world()
 def choose(name):
  a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.static_mesh_component
  path=read(H/'inspection.json')['sea_material'] if name=='ORIGINAL' else read(H/(name.removeprefix('SELECT_')+'.json'))['material']
  c.set_material(0,U.load_asset(path));expected=copy.deepcopy(s['before']);row=expected['actors'][a.get_path_name()]['components'][c.get_path_name()];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=expected,selected=name);verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();world=observe();V.C.equal(world,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical625actor production')
   s=dict(before=world,after=copy.deepcopy(world),selected='ORIGINAL',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   rows=[]
   for a in actors.get_all_level_actors():
    c=a.get_component_by_class(U.StaticMeshComponent)
    if not c or not c.static_mesh:continue
    if a.get_actor_label() not in ('GEN_Sea','GEN_DeepOcean','A_Island_Ocean','Island02_Continuous69_Diagnostic','Island02_CoastShelf03_TRIAL','Island02_EntranceApron01'):continue
    bb=c.static_mesh.get_bounding_box();origin,extent=a.get_actor_bounds(False)
    rows.append(dict(label=a.get_actor_label(),path=a.get_path_name(),mesh=c.static_mesh.get_path_name(),mesh_min=N.xyz(bb.min),mesh_max=N.xyz(bb.max),bounds_origin=N.xyz(origin),bounds_extent=N.xyz(extent),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]))
   sea=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');mi=sea.static_mesh_component.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   record=dict(actors=len(world['actors']),layers=rows,sea_material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph)
   if (H/'inspection.json').exists():V.C.equal(record,read(H/'inspection.json'),'Fresh production inspection exact')
   N.write(H/('fresh-inspection-%d.json'%os.getpid() if (H/'inspection.json').exists() else 'inspection.json'),record);r.update(result='HORIZON_PRODUCTION_INSPECTED',layers=len(rows))
  else:
   assert s;verify()
   if mode.startswith('HIDE_'):
    assert s['selected']=='ORIGINAL';label=mode.removeprefix('HIDE_');targets=[a for a in actors.get_all_level_actors() if a.get_actor_label()==label];assert len(targets)==1
    a=targets[0];a.set_is_temporarily_hidden_in_editor(True);a.set_actor_hidden_in_game(True);after=observe();expected=copy.deepcopy(s['before']);expected['actors'][a.get_path_name()]=after['actors'][a.get_path_name()];V.C.equal(after,expected,'Only target actor isolation');s.update(after=after,selected=mode);r.update(result='HORIZON_LAYER_HIDDEN',actor=a.get_path_name())
   elif mode=='BIND_ORIGINAL':
    assert s['selected'].startswith('SELECT_');choose('ORIGINAL');r['result']='HORIZON_ORIGINAL_BINDING_RESTORED'
   elif mode=='VERIFY_ASSETS':
    files={};checked=[]
    for name in ('NoNormals01','NoShoreNormals01','HorizonFiltered01'):
     record=read(H/(name+'.json'));mat=U.load_asset(record['parent']);assert W.graph_proof(N,mat)[0]==record['signature']
     textures={n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in U.MaterialEditingLibrary.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample))};V.C.equal(textures,record['texture_bindings'],'Fresh explicit texture object/sample bindings')
     assert U.load_asset(record['material']).get_editor_property('parent')==mat;files.update(record['packages']);checked.append(name)
    for name,digest in files.items():assert N.sha(N.ROOT/name)==digest,name
    r.update(result='HORIZON_SAVED_ASSETS_VERIFIED',packages=len(files),materials=checked);N.write(H/('asset-verification-%d.json'%os.getpid()),r)
   elif mode=='PERF_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,choose,True)
   elif mode=='MOTION_START_ENTRANCE':
    s['motion_kind']='entrance';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,H,mode.removeprefix('PREPARE_')))
   elif mode.startswith('SELECT_'):
    assert s['selected']=='ORIGINAL';name=mode.removeprefix('SELECT_');record=read(H/(name+'.json'));mat=U.load_asset(record['material']);assert mat
    assert W.graph_proof(N,U.load_asset(record['parent']))[0]==record['signature']
    a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.static_mesh_component;c.set_material(0,mat)
    after=observe();expected=copy.deepcopy(s['before']);row=expected['actors'][a.get_path_name()]['components'][c.get_path_name()];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();V.C.equal(after,expected,'Only copied variant sea binding');s.update(after=after,selected=mode);r.update(result='HORIZON_VARIANT_SELECTED',material=mat.get_path_name())
   elif mode=='REFRACTION_OFF':
    assert s['selected']=='ORIGINAL';name='r.RefractionQuality';value=U.SystemLibrary.get_console_variable_int_value(name);s['console_restore']={name:value};U.SystemLibrary.execute_console_command(ed.get_editor_world(),name+' 0');assert U.SystemLibrary.get_console_variable_int_value(name)==0;s['selected']=mode;r.update(result='HORIZON_REFRACTION_DIAGNOSTIC',before=value,after=0)
   elif mode.startswith('FIELD_'):
    assert s['selected']=='ORIGINAL';name=mode.removeprefix('FIELD_');record=read(H.with_name('entrance-fields-v001')/'diagnostics.json');mat=U.load_asset(record['instances'][name]);assert mat
    assert W.graph_proof(N,U.load_asset(record['parent']))[0]==record['signature']
    a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.static_mesh_component;c.set_material(0,mat)
    after=observe();expected=copy.deepcopy(s['before']);row=expected['actors'][a.get_path_name()]['components'][c.get_path_name()];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();V.C.equal(after,expected,'Only inspected diagnostic sea binding');s.update(after=after,selected=mode);r.update(result='HORIZON_FIELD_SELECTED',material=mat.get_path_name())
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected']=='SELECT_HorizonFiltered01' and not s.get('saved') and not (H/'production-manifest.json').exists()
    assert read(H/'visual-review.json')['result']=='HORIZON_FILTER_ACCEPTED_FOR_BOUNDED_INTEGRATION'
    record=read(H/'HorizonFiltered01.json');assert W.graph_proof(N,U.load_asset(record['parent']))[0]==record['signature']
    for name,digest in record['packages'].items():assert N.sha(N.ROOT/name)==digest
    file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeHorizonWater.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256']
    a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.static_mesh_component;a.modify();c.modify();c.set_material(0,U.load_asset(record['material']));verify();assert level.save_current_level()
    s.update(saved=True,map_sha=N.sha(file),production=copy.deepcopy(s['after']));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world()
    (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='HORIZON_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data_sha256=read(P/'production-manifest.json')['built_data_sha256'],built_data='/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData',actors=625,material=record['material'],package_pending=True);N.write(H/'production-manifest.json',r)
   elif mode=='RESTORE':restore();r['result']='HORIZON_PRODUCTION_RESTORED'
   elif mode=='CLOSE':
    restore();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='HORIZON_PRODUCTION_CLOSED' if s.get('saved') else 'HORIZON_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
