"""Serial camp geometry trial in the exact current production world."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,array,runpy
H=Path(__file__).parent;P=H.with_name('coastal-boulders-v001');KEY='_island02_camp_geometry2';DEST='/Game/SeaplaneVR/Islands/Island02/CampGeometry_V2Trial';STUDY=DEST+'/L_Island02CampGeometry02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);sm=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 assert read(N.ROOT/'gates/mcp/aaa89-camp-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only two declared camp mesh changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current AAA85 production exact');targets={};details={}
   for key,suffix in (('TENT','Tent01'),('BEDROLL','Bedroll01')):
    a=next(a for a in actual['actors'].values() if a['label']=='Island02_Camp_SM_CoveCamp_'+suffix);cp=next(k for k,c in a['components'].items() if c.get('mesh'));targets[key]=cp;details[key]=a
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,applied=False);setattr(U,KEY,s);N.write(H/'native-inspection.json',dict(actors=len(actual['actors']),targets=targets,details=details));r.update(result='CAMP02_NATIVE_OPENED',actors=len(actual['actors']),targets=targets)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('IMPORT_'):
    key=mode.removeprefix('IMPORT_');assert key in s['targets'];name='SM_CoveCamp_'+('Tent02' if key=='TENT' else 'Bedroll04');exp=read(H/'source-manifest.json')['exports'][name];path=DEST+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);assert N.sha(Path(exp['fbx']))==exp['sha256'];c=U.find_object(None,s['targets'][key]);old=c.static_mesh
    I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override);mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['material_slots'];assert mesh.get_num_triangles(0)==exp['triangles'],(mesh.get_num_triangles(0),exp['triangles']);sm.set_lod_build_settings(mesh,0,sm.get_lod_build_settings(old,0))
    for prop in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(prop,old.get_editor_property('body_setup').get_editor_property(prop))
    for i in range(len(exp['material_slots'])):mesh.set_material(i,old.get_material(i))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);sections=[]
    for i in range(mesh.get_num_sections(0)):
     vals=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);files={}
     for label,typ,items in [('positions','f',(x for v in vals[0] for x in (v.x,v.y,v.z))),('uv','f',(x for v in vals[3] for x in (v.x,v.y))),('indices','I',vals[1])]:
      p=out/(name+'-'+str(i)+'-'+label+'.bin');data=array.array(typ,items)
      with p.open('wb') as f:data.tofile(f)
      files[label]=dict(path=str(p),sha256=N.sha(p))
     sections.append(dict(section=i,files=files,triangles=len(vals[1])//3))
    r.update(result='CAMP02_IMPORTED_SAVED_UNASSIGNED',key=key,mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),sections=sections);N.write(H/('import-'+key+'.json'),r)
   elif mode in ('APPLY','RESTORE'):
    if mode=='APPLY':assert read(H/'native-fidelity.json')['result']=='CAMP02_GEOMETRY_UV_PASS'
    for key,cp in s['targets'].items():
     c=U.find_object(None,cp);before=s['before']['actors'][c.get_owner().get_path_name()]['components'][cp];path=read(H/('import-'+key+'.json'))['mesh'] if mode=='APPLY' else before['mesh'];mesh=U.load_asset(path);assert c.set_static_mesh(mesh) or c.static_mesh==mesh;s['after']['actors'][c.get_owner().get_path_name()]['components'][cp]['mesh']=mesh.get_path_name()
    s['applied']=mode=='APPLY';r.update(result='CAMP02_SELECTED',candidate=s['applied'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['candidate']=s['applied']
   elif mode=='CONTACT':
    assert s['applied'];r.update(runpy.run_path(str(H/'contact.py'))['run'](N,s,H))
   elif mode=='SAVE_STUDY':
    assert s['applied'] and read(H/'visual-review.json')['decision']=='retain_working_revision';assert not U.EditorAssetLibrary.does_asset_exist(STUDY);before=copy.deepcopy(s['after']);assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();normalized=json.loads(json.dumps(actual).replace(STUDY,N.MAP).replace('.L_Island02CampGeometry02:', '.L_IslandJourney_V1:'));V.C.equal(norm(normalized),norm(before),'Saved reopened full camp study exact');(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));r.update(result='CAMP02_STUDY_SAVED_REOPENED',map=STUDY,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(STUDY[6:]+'.umap')),actors=len(actual['actors']),production_promoted=False);N.write(H/'study-manifest.json',r);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);s['applied']=False
   elif mode=='CLOSE':
    assert not s['applied'];V.C.equal(norm(s['after']),norm(s['before']),'Full production restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CAMP02_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
