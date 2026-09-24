"""Serial native transfer and unsaved full-scene comparison of the arch recess."""
from pathlib import Path
import json,gzip,copy,re,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('coast-finish-v001');KEY='_island02_arch_recess1';DEST='/Game/SeaplaneVR/Islands/Island02/ArchRecess_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa78-arch-recess-native-*/editor-process.json'))==1
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared arch mesh/water comparison differs');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def mesh_select(candidate):
  c=U.find_object(None,s['terrain']);path=DEST+'/'+read(H/'export-manifest.json')['mesh'];mesh=U.load_asset(path) if candidate else U.load_asset(s['original_mesh']);assert c.set_static_mesh(mesh) or c.static_mesh==mesh
  s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']=mesh.get_path_name();s['selected']='Candidate' if candidate else 'Original'
 def water_select(candidate):
  c=U.find_object(None,s['water']);row=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];paths=[read(H/'water-manifest.json')['material']] if candidate else row['override_materials'];c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in paths]);target=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
  target['override_materials']=paths;target['materials']=paths if candidate else row['materials']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA75 exact')
   targets={}
   for label in ('Island02_Continuous69_Diagnostic','GEN_Sea'):
    a=next(a for a in actual['actors'].values() if a['label']==label);targets[label]=next(k for k,c in a['components'].items() if c.get('mesh'))
   c=U.find_object(None,targets['Island02_Continuous69_Diagnostic']);s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=c.get_path_name(),water=targets['GEN_Sea'],original_mesh=c.static_mesh.get_path_name(),selected='Original');setattr(U,KEY,s)
   N.write(H/'native-inspection.json',dict(pid=os.getpid(),targets=targets,original_mesh=s['original_mesh']));r.update(result='ARCH_RECESS_NATIVE_OPENED',actors=len(actual['actors']))
  else:
   assert s and s['pid']==os.getpid();verify();c=U.find_object(None,s['terrain']);exp=read(H/'export-manifest.json');asset=DEST+'/'+exp['mesh'];old=U.load_asset(s['original_mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
   if mode=='IMPORT':
    assert s['selected']=='Original' and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(exp['fbx']))==exp['fbx_sha256'];I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
    mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
    for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
    for i in range(5):mesh.set_material(i,old.get_material(i))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='ARCH_RECESS_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0));N.write(H/'native-import.json',r)
   elif mode in ('DUMP_CANDIDATE','DUMP_COLORS'):r.update(runpy.run_path(str(H/'dump-native.py'))['run'](N,s,H,mode,out,verify))
   elif mode=='PREPARE_WATER':r.update(runpy.run_path(str(H/'water.py'))['prepare'](N))
   elif mode in ('APPLY','RESTORE'):
    if mode=='APPLY':assert read(H/'native-fidelity-review.json')['result']=='SHORELINE_FORM1_NATIVE_FIDELITY_PASS';assert read(H/'color-fidelity.json')['result']=='SHORELINE_FORM1_RENDER_COLORS_PASS'
    mesh_select(mode=='APPLY');water_select(mode=='APPLY');r.update(result='ARCH_RECESS_MESH_AND_ATLAS_SELECTED',selected=s['selected'])
   elif mode=='VERIFY_ASSET':
    mesh=U.load_asset(asset);assert mesh.get_num_triangles(0)==exp['triangles'];assert sub.get_lod_build_settings(mesh,0).export_text()==sub.get_lod_build_settings(old,0).export_text()
    for key in ('collision_trace_flag','double_sided_geometry'):assert mesh.get_editor_property('body_setup').get_editor_property(key)==old.get_editor_property('body_setup').get_editor_property(key)
    assert all(mesh.get_material(i)==old.get_material(i) for i in range(5));assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==exp['fbx_sha256']
    file=N.ROOT/'unreal/SeaplaneVR/Content'/(asset[6:]+'.uasset');row=dict(asset=asset,sha256=N.sha(file),triangles=mesh.get_num_triangles(0))
    if (H/'asset-hash.json').exists():V.C.equal(row,read(H/'asset-hash.json'),'Fresh native bytes and shape exact')
    else:N.write(H/'asset-hash.json',row)
    r.update(result='ARCH_RECESS_ASSET_VERIFIED',asset=row);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='VERIFY_WATER':
    row=read(H/'water-manifest.json');sig,graph=N.module('new_island_water_native').graph_proof(N,U.load_asset(row['parent']));assert sig==row['signature'];V.C.equal(graph,row['graph'],'Saved water graph exact');assert U.load_asset(row['material']).get_editor_property('parent').get_path_name()==row['parent'];assets=[]
    for key in ('parent','material','texture'):
     path=row[key];file=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');assets.append(dict(path=path,sha256=N.sha(file)))
    if (H/'water-hashes.json').exists():V.C.equal(assets,read(H/'water-hashes.json'),'Fresh water packages exact')
    else:N.write(H/'water-hashes.json',assets)
    r.update(result='ARCH_RECESS_WATER_VERIFIED',assets=assets);N.write(H/('water-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='COLLISION':r.update(runpy.run_path(str(H/'collision.py'))['run'](N,s,H,observe,mesh_select))
   elif mode in ('HIDE_WATER','SHOW_WATER'):
    wc=U.find_object(None,s['water']);visible=mode=='SHOW_WATER';wc.set_visibility(visible,False);row=s['after']['actors'][wc.get_owner().get_path_name()]['components'][wc.get_path_name()];row['visible']=visible;row['observable_render_eligible']=visible;r.update(result='WATER_VISIBILITY_SET',visible=visible)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(center=dict(position=[0,37,2.6],target=[0,220,12]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),inner=dict(position=[0,140,3],target=[0,233,18]));r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';V.C.equal(norm(s['after']),norm(s['before']),'All transient changes restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ARCH_RECESS_NATIVE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
