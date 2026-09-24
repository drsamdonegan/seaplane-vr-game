"""Inspect current coastal geometry serially; transient isolation is always restored."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('camp-detail-v003');KEY='_island02_beach_grading2'
DEST='/Game/SeaplaneVR/Islands/Island02/BeachGrading_V2Trial'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa124-beach-grading-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared transient geometry/visibility changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def visibility(names):
  for key,cp in s['targets'].items():
   c=U.find_object(None,cp);visible=key not in names;c.set_visibility(visible,False);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp]
   row['visible']=visible;row['observable_render_eligible']=visible
  s['hidden']=sorted(names)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA122 full625actor world exact')
   labels={'shelf':'Island02_CoastShelf03_TRIAL','apron':'Island02_EntranceApron01','water':'GEN_Sea','deep':'GEN_DeepOcean','cliff':'Island02_Continuous69_Diagnostic'};targets={};details={}
   for key,label in labels.items():
    actor=next(a for a in actual['actors'].values() if a['label']==label);cp=next(k for k,c in actor['components'].items() if c.get('mesh'));targets[key]=cp;assert actor['components'][cp]['visible'];details[key]=actor
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,hidden=[],selected='Original');setattr(U,KEY,s)
   r.update(result='COAST_CONTINUITY_OPENED',actors=len(actual['actors']),targets=targets,details=details);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('IMPORT','VERIFY_ASSET'):
    exp=read(H/'export-manifest.json');asset=DEST+'/'+exp['mesh'];c=U.find_object(None,s['targets']['cliff']);old=U.load_asset(s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    if mode=='IMPORT':
     assert s['selected']=='Original' and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(exp['fbx']))==exp['fbx_sha256'];assert read(H/'source-manifest.json')['all_xy_topology_materials_uv_colors_exact']
     I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
     mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
     for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
     for i in range(5):mesh.set_material(i,old.get_material(i))
     U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
     r.update(result='BEACH_GRADING_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0));N.write(H/'native-import.json',r)
    else:
     mesh=U.load_asset(asset);assert mesh.get_num_triangles(0)==exp['triangles'];assert sub.get_lod_build_settings(mesh,0).export_text()==sub.get_lod_build_settings(old,0).export_text()
     for key in ('collision_trace_flag','double_sided_geometry'):assert mesh.get_editor_property('body_setup').get_editor_property(key)==old.get_editor_property('body_setup').get_editor_property(key)
     assert all(mesh.get_material(i)==old.get_material(i) for i in range(5));assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==exp['fbx_sha256'];file=N.ROOT/'unreal/SeaplaneVR/Content'/(asset[6:]+'.uasset');row=dict(asset=asset,sha256=N.sha(file),triangles=mesh.get_num_triangles(0))
     if (H/'asset-hash.json').exists():V.C.equal(row,read(H/'asset-hash.json'),'Saved native asset exact')
     else:N.write(H/'asset-hash.json',row)
     r.update(result='BEACH_GRADING_ASSET_VERIFIED',asset=row);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode in ('DUMP_CANDIDATE','DUMP_COLORS'):r.update(runpy.run_path(str(H/'dump-native.py'))['run'](N,s,H,mode,out,verify))
   elif mode in ('APPLY_GEOMETRY','RESTORE_GEOMETRY'):
    candidate=mode=='APPLY_GEOMETRY'
    if candidate:assert read(H/'native-fidelity-review.json')['result']=='SHORELINE_FORM1_NATIVE_FIDELITY_PASS'
    c=U.find_object(None,s['targets']['cliff']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];path=DEST+'/'+read(H/'export-manifest.json')['mesh'] if candidate else s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh'];mesh=U.load_asset(path);assert c.set_static_mesh(mesh) or c.static_mesh==mesh;row['mesh']=mesh.get_path_name();s['selected']='Candidate' if candidate else 'Original';r.update(result='BEACH_GRADING_GEOMETRY_ONLY_SELECTED',selected=s['selected'],scope='Geometry-only preview with water hidden; atlas and prop shifts still pending. Not production.')
   elif mode.startswith('HIDE_'):
    names=set(mode.removeprefix('HIDE_').lower().split('_'));names.discard('none');assert names.issubset(s['targets']);visibility(names);r.update(result='TRANSIENT_LAYERS_SET',hidden=s['hidden'])
   elif mode in ('NEUTRAL','ORIGINAL'):
    c=U.find_object(None,s['targets']['cliff']);original=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
    overrides=[U.load_asset(p) if p else None for p in original['override_materials']]
    if mode=='NEUTRAL':
     m=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ArchShadingStudy_V1Trial/M_ArchNeutral01');assert m
     while len(overrides)<5:overrides.append(None)
     for i in (1,3):overrides[i]=m
    c.set_editor_property('override_materials',overrides);row['override_materials']=[m.get_path_name() if m else None for m in overrides];row['materials']=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())];s['selected']='Original' if mode=='ORIGINAL' else mode;r.update(result='TEMPORARY_SEDIMENT_SHADING',selected=s['selected'])
   elif mode=='SURVEY':
    Probe=N.module('probe_journey_spawn');p=read(H.with_name('massing-v035')/'runtime-config.json');c=U.find_object(None,s['targets']['cliff']);world=ed.get_editor_world();ignore=[a for a in U.GameplayStatics.get_all_actors_of_class(world,U.Actor) if a!=c.get_owner()];rows=[]
    for x in (-30,-20,-15,-10,-7,0,7,10,15,20,30):
     for yi in range(420,487):
      y=yi/2;h=Probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,8]),N.local_world(p,[x,y,-12]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
      if h['blocking_hit']:assert h['component']==c.get_path_name()
      rows.append(dict(x=x,y=y,hit=h))
    N.write(H/'native-profiles.json',dict(result='TERRAIN_ONLY_PROFILES',rows=rows,scope='737 native complex vertical terrain-only traces; ignores props and water. Current saved terrain, no mutation.'))
    r.update(result='TERRAIN_ONLY_PROFILES',rays=len(rows),hits=sum(q['hit']['blocking_hit'] for q in rows))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['hidden']=s['hidden'];r['selected']=s['selected']
   elif mode=='RELOAD_BASELINE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'All transients restored before reload');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();r['result']='COAST_CONTINUITY_BASELINE_RELOADED'
   elif mode=='CLOSE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'Full production world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_CONTINUITY_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
