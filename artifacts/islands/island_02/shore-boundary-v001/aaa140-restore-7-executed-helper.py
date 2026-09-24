"""Separate water and bed shading at the exact current beach-back camera."""
from pathlib import Path
import json,gzip,re,os,copy,traceback
H=Path(__file__).parent;P=H.with_name('canopy-distance-delivery-v001');KEY='_island02_shore_boundary1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa140-shore-boundary-native-1/editor-process.json')['pid']
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 saved=read(P/'production-manifest.json')
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared transient render diagnostics')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current canonical625world exact')
   for path,digest in saved['packages'].items():assert N.sha(N.ROOT/path)==digest
   sea=read(H.with_name('beach-remesh-integration-v001')/'water-inspection.json');bed=read(H.with_name('shallow-colour-v001')/'volume-inspection.json');c=U.find_object(None,bed['component']);assert c.static_mesh.get_path_name()==saved['mesh'];assert U.find_object(None,sea['component']).get_material(0).get_path_name()==saved['water']
   neutral=U.load_asset('/Engine/BasicShapes/BasicShapeMaterial');assert neutral
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),sea=sea,bed=bed,neutral=neutral.get_path_name());setattr(U,KEY,s)
   r.update(result='SHORE_BOUNDARY_CURRENT_VERIFIED',actors=625,bed_actor=bed['actor'],bed_component=bed['component'],bed_materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],neutral=s['neutral'],scope='Current native assets inspected. No source or saved asset changes.');N.write(H/'inspection.json',r)
  elif mode=='RESTORE':
   assert s;assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world();r['result']='SHORE_BOUNDARY_ORIGINAL_RESTORED'
  else:
   assert s;verify()
   if mode=='INSPECT_DEPTH':
    assert s['selected']=='Original';q=s['bed'];c=U.find_object(None,q['component']);rows=[]
    for slot in (1,3,4):
     mi=c.get_material(slot);values={name:U.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,name) for name in ('SandAbsorbDepth','SandDeepDepth','SandDeepCurve')};rows.append(dict(slot=slot,material=mi.get_path_name(),values=values))
    r.update(result='CURRENT_DEPTH_PARAMETERS_INSPECTED',rows=rows,api=str(c.create_dynamic_material_instance.__doc__),dynamic_api=str(U.MaterialInstanceDynamic.set_scalar_parameter_value.__doc__));N.write(H/'depth-inspection.json',r)
   elif mode.startswith('SELECT_'):
    assert s['selected']=='Original';kind=mode.removeprefix('SELECT_');assert kind in ('WATER_HIDDEN','BED_NEUTRAL','BOTH','NO_DEPTH','SOFT_DEPTH','BEACH_ONLY','VOLUME_ONLY')
    if kind in ('WATER_HIDDEN','BOTH'):
     q=s['sea'];c=U.find_object(None,q['component']);assert c.is_visible();c.set_visibility(False,False);s['after']['actors'][q['actor']]['components'][q['component']].update(visible=False,observable_render_eligible=False)
    if kind in ('BED_NEUTRAL','BOTH','BEACH_ONLY','VOLUME_ONLY'):
     q=s['bed'];c=U.find_object(None,q['component']);row=s['after']['actors'][q['actor']]['components'][q['component']]
     slots=(1,3) if kind=='BEACH_ONLY' else (4,) if kind=='VOLUME_ONLY' else (1,3,4)
     for slot in slots:c.set_material(slot,U.load_asset(s['neutral']));row['materials'][slot]=s['neutral'];row['override_materials'][slot]=s['neutral']
    if kind in ('NO_DEPTH','SOFT_DEPTH'):
     q=s['bed'];c=U.find_object(None,q['component']);row=s['after']['actors'][q['actor']]['components'][q['component']];s['mids']=[]
     for slot in (1,3,4):
      mid=c.create_dynamic_material_instance(slot,c.get_material(slot),U.Name('ShoreBoundaryDepthDiagnostic'+str(slot)));assert mid;mid.set_scalar_parameter_value('SandAbsorbDepth',1000000000.0 if kind=='NO_DEPTH' else 600.0)
      if kind=='NO_DEPTH':mid.set_scalar_parameter_value('SandDeepDepth',1000000000.0)
      s['mids'].append(mid);row['materials'][slot]=mid.get_path_name();row['override_materials'][slot]=mid.get_path_name()
     r['scope']='Transient inherited materials only; existing bed textures/normals/geometry retained. Other custom depth branches remain active. Not a production revision.';r['requested_scalar_overrides']={'SandAbsorbDepth':1000000000.0,'SandDeepDepth':1000000000.0} if kind=='NO_DEPTH' else {'SandAbsorbDepth':600.0}
    s['selected']=kind;r.update(result='SHORE_BOUNDARY_DIAGNOSTIC_SELECTED',selected=kind)
   elif mode=='VIEW':
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,'beach_to_water'));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHORE_BOUNDARY_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
