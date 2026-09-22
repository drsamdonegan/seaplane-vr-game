"""Inspect current coastal geometry serially; transient isolation is always restored."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('shore-release-v001');KEY='_island02_bedrock_surface1'
DEST='/Game/SeaplaneVR/Islands/Island02/BedrockSurface_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa149-bedrock-native-1/editor-process.json')['pid']==os.getpid()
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
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA145 full625actor world exact')
   labels={'shelf':'Island02_CoastShelf03_TRIAL','apron':'Island02_EntranceApron01','water':'GEN_Sea','deep':'GEN_DeepOcean','cliff':'Island02_Continuous69_Diagnostic'};targets={};details={}
   for key,label in labels.items():
    actor=next(a for a in actual['actors'].values() if a['label']==label);cp=next(k for k,c in actor['components'].items() if c.get('mesh'));targets[key]=cp;assert actor['components'][cp]['visible'];details[key]=actor
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,hidden=[],selected='Original');setattr(U,KEY,s)
   r.update(result='COAST_CONTINUITY_OPENED',actors=len(actual['actors']),targets=targets,details=details);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='INSPECT_IMPORT':
    rows=[]
    for path in U.EditorAssetLibrary.list_assets(DEST,True,False):
     obj=U.load_asset(path);row=dict(path=path,kind=obj.get_class().get_name())
     if isinstance(obj,U.StaticMesh):row.update(slots=[str(x.material_slot_name) for x in obj.get_editor_property('static_materials')],triangles=obj.get_num_triangles(0),source=list(obj.get_editor_property('asset_import_data').extract_filenames()))
     rows.append(row)
    r.update(result='STUDY_ASSETS_INSPECTED',assets=rows);N.write(H/'import-inspection.json',r)
   elif mode=='IMPORT':r.update(runpy.run_path(str(H/'native-import.py'))['run'](N,s,H))
   elif mode in ('CONTROL','ERODED','ORIGINAL'):
    c=U.find_object(None,s['targets']['cliff']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];path=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh'] if mode=='ORIGINAL' else DEST+('/SM_Bedrock_Control02' if mode=='CONTROL' else '/SM_Bedrock_Fractured02');mesh=U.load_asset(path);assert mesh;assert c.set_static_mesh(mesh) or c.static_mesh==mesh;row['mesh']=mesh.get_path_name();c.set_editor_property('override_materials',[U.load_asset(q) if q else None for q in s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['override_materials']] if mode=='ORIGINAL' else []);row['override_materials']=s['before']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['override_materials'] if mode=='ORIGINAL' else [];row['materials']=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())];s['selected']='Original' if mode=='ORIGINAL' else mode;r.update(result='COARSE_SHAPE_SELECTED',selected=s['selected'])
   elif mode.startswith('HIDE_'):
    names=set(mode.removeprefix('HIDE_').lower().split('_'));names.discard('none');assert names.issubset(s['targets']);visibility(names);r.update(result='TRANSIENT_LAYERS_SET',hidden=s['hidden'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['hidden']=s['hidden']
   elif mode=='RELOAD_BASELINE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'All transients restored before reload');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();r['result']='COAST_CONTINUITY_BASELINE_RELOADED'
   elif mode=='CLOSE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'Full production world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_CONTINUITY_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
