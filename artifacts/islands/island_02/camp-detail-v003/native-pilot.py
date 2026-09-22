"""Serial native tent study; production is restored on close."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,array,runpy
H=Path(__file__).parent;P=H.with_name('horizon-water-v001');KEY='_island02_camp_detail3';DEST='/Game/SeaplaneVR/Islands/Island02/CampDetail_V3Trial';STUDY=DEST+'/L_Island02CampDetail03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);sm=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 assert any(read(p)['pid']==os.getpid() for p in [N.ROOT/'gates/mcp/aaa122-camp-detail-native-1/editor-process.json',N.ROOT/'gates/mcp/aaa122-camp-detail-native-2/editor-process.json'] if p.exists())
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['pid']==os.getpid()
  if mode=='MOTION_CANCEL' and s.get('motion',{}).get('active'):s['motion']['finish']('Cancelled by caller')
  return json.dumps(s['motion']['record'])
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared tent mesh and canvas bindings');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==(s.get('map_sha') or read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')['map_sha256'])
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();canonical=H if (H/'production-world.json.gz').exists() else P;V.C.equal(norm(actual),norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current canonical625actor world exact')
   a=next(a for a in actual['actors'].values() if a['label']=='Island02_Camp_SM_CoveCamp_Tent01');cp=next(k for k,c in a['components'].items() if c.get('mesh'));W=N.module('new_island_water_native');mat=U.load_asset(a['components'][cp]['materials'][0]);sig,graph=W.graph_proof(N,mat)
   if canonical==H:
    saved=read(H/'production-manifest.json');prepared=read(H/'prepared2.json')
    for file,digest in saved['packages'].items():assert N.sha(N.ROOT/file)==digest
    for role,path in prepared['materials'].items():assert W.graph_proof(N,U.load_asset(path))[0]==prepared['proof'][role]['signature']
    assert U.load_asset(saved['mesh']).get_num_triangles(0)==31664
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),cp=cp,applied=False,cloth=dict(path=mat.get_path_name(),signature=sig,graph=graph));setattr(U,KEY,s)
   r.update(result='CAMP03_NATIVE_OPENED',actors=len(actual['actors']),target=cp,details=a,cloth=s['cloth']);N.write(H/('fresh-inspection-'+str(os.getpid())+'.json' if canonical==H else 'native-inspection.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify();c=U.find_object(None,s['cp']);ap=c.get_owner().get_path_name();before=s['before']['actors'][ap]['components'][s['cp']]
   if mode=='IMPORT':
    exp=read(H/'source-manifest.json');name='SM_CoveCamp_Tent03';path=DEST+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);assert N.sha(Path(exp['fbx']))==exp['fbx_sha256'];old=c.static_mesh
    I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override);mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh)
    assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['material_slots'];assert mesh.get_num_triangles(0)==exp['triangles'];sm.set_lod_build_settings(mesh,0,sm.get_lod_build_settings(old,0))
    for prop in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(prop,old.get_editor_property('body_setup').get_editor_property(prop))
    for i in range(6):mesh.set_material(i,old.get_material(i))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);sections=[]
    for i in range(mesh.get_num_sections(0)):
     vals=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);files={}
     for label,typ,items in [('positions','f',(x for v in vals[0] for x in (v.x,v.y,v.z))),('uv','f',(x for v in vals[3] for x in (v.x,v.y))),('normals','f',(x for v in vals[2] for x in (v.x,v.y,v.z))),('indices','I',vals[1])]:
      p=out/(name+'-'+str(i)+'-'+label+'.bin');data=array.array(typ,items)
      with p.open('wb') as f:data.tofile(f)
      files[label]=dict(path=str(p),sha256=N.sha(p))
     sections.append(dict(section=i,files=files,triangles=len(vals[1])//3))
    r.update(result='CAMP03_IMPORTED_SAVED_UNASSIGNED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),sections=sections);N.write(H/'import-TENT.json',r)
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'materials.py'))['run'](N,s,H,DEST))
   elif mode=='REFINE_PATCH':r.update(runpy.run_path(str(H/'materials.py'))['refine_patch'](N,s,H,DEST))
   elif mode in ('APPLY','RESTORE'):
    applying=mode=='APPLY'
    if applying:assert read(H/'native-fidelity.json')['result']=='CAMP03_GEOMETRY_UV_PASS'
    mesh=U.load_asset(read(H/'import-TENT.json')['mesh'] if applying else before['mesh']);assert c.set_static_mesh(mesh) or c.static_mesh==mesh
    mats=read(H/('prepared2.json' if (H/'prepared2.json').exists() else 'prepared.json'))['materials'] if applying else None
    overrides=[U.load_asset(mats['canvas']),None,None,None,None,None,U.load_asset(mats['repair'])] if applying else [U.load_asset(x) if x else None for x in before['override_materials']]
    c.set_editor_property('override_materials',overrides)
    expect=copy.deepcopy(before);expect['mesh']=mesh.get_path_name();expect['override_materials']=[x.get_path_name() if x else None for x in overrides];expect['materials']=[mats['canvas']]+before['materials'][1:]+[mats['repair']] if applying else before['materials'];s['after']['actors'][ap]['components'][s['cp']]=expect;s['applied']=applying;r.update(result='CAMP03_SELECTED',candidate=applying)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['candidate']=s['applied']
   elif mode=='CONTACT':
    assert s['applied'];r.update(runpy.run_path(str(H/'contact.py'))['run'](N,s,H))
   elif mode=='PERF_START':
    assert not s.get('motion',{}).get('active');s['selected']=s['applied'];seq=[0]
    def select(value):
     seq[0]+=1;main(N,'APPLY' if value else 'RESTORE',run_id+'-select-'+str(seq[0]));s['selected']=value
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:norm(observe()),select,True)
   elif mode.startswith('MOTION_START_'):
    assert s['applied'] and not s.get('motion',{}).get('active');s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode in ('MOTION_STATUS','MOTION_CANCEL'):
    if mode=='MOTION_CANCEL' and s.get('motion',{}).get('active'):s['motion']['finish']('Cancelled by caller')
    return json.dumps(s['motion']['record'])
   elif mode=='PROMOTE':
    assert s['applied'] and not (H/'production-manifest.json').exists();assert read(H/'visual-review.json')['decision']=='retain_working_revision';assert read(H/'contact-check.json')['result']=='CAMP03_FOCUSED_CONTACT_PASS';assert read(H/'cost-summary.json')['result']=='CAMP03_MONO_ABAB_COST_RECORDED'
    file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCampDetail.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256']
    c.get_owner().modify();c.modify();assert level.save_current_level();s['map_sha']=N.sha(file);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world()
    (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));packages={str(f.relative_to(N.ROOT)).replace('\\','/'):N.sha(f) for f in (N.ROOT/'unreal/SeaplaneVR/Content'/DEST[6:]).glob('*.uasset')}
    r.update(result='CAMP03_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data_sha256=read(P/'production-manifest.json')['built_data_sha256'],built_data='/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData',actors=625,mesh=read(H/'import-TENT.json')['mesh'],materials=read(H/'prepared2.json')['materials'],packages=packages,package_pending=True);N.write(H/'production-manifest.json',r);s['before']=copy.deepcopy(s['after']);s['applied']=False
   elif mode=='SAVE_STUDY':
    assert s['applied'] and read(H/'visual-review.json')['decision']=='retain_working_revision';assert not U.EditorAssetLibrary.does_asset_exist(STUDY);expected=copy.deepcopy(s['after']);assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();normalized=json.loads(json.dumps(actual).replace(STUDY,N.MAP).replace('.L_Island02CampDetail03:', '.L_IslandJourney_V1:'));V.C.equal(norm(normalized),norm(expected),'Saved reopened full tent study exact');(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));r.update(result='CAMP03_STUDY_SAVED_REOPENED',map=STUDY,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(STUDY[6:]+'.umap')),actors=len(actual['actors']),production_promoted=False);N.write(H/'study-manifest.json',r);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);s['applied']=False
   elif mode=='CLOSE':
    assert not s['applied'];V.C.equal(norm(s['after']),norm(s['before']),'Full production restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CAMP03_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
