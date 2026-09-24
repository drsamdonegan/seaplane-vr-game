"""Bounded seabed inspection and reversible copies, preserving the delivered world."""
from pathlib import Path
import json,gzip,re,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('ocean-wave-detail-v001');KEY='_island02_shallow_colour1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa132-shallow-colour-native-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared material/diagnostic changes');saved=read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();canonical=H if (H/'production-manifest.json').exists() else P;V.C.equal(actual,norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current delivered625world exact')
   saved=read(canonical/'production-manifest.json')
   for name,digest in saved['packages'].items():assert N.sha(N.ROOT/name)==digest
   q=read(H.with_name('beach-remesh-integration-v001')/'water-inspection.json');sea=U.find_object(None,q['component']);assert sea.get_material(0).get_path_name()==saved['water'];assert W.graph_proof(N,sea.get_material(0).get_editor_property('parent'))[0]==saved['water_graph_signature']
   bed=read(H.with_name('beach-limestone-v001')/'contact-candidate.json');mi=U.load_asset(bed['material']);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);assert sig==bed['signature']
   bindings=[]
   for actor,a in actual['actors'].items():
    for comp,c in a['components'].items():
     for slot,mat in enumerate(c.get('materials',[])):
      if mat==mi.get_path_name():bindings.append(dict(actor=actor,component=comp,slot=slot,label=a['label']))
   assert (bindings or canonical==H) and all(b['label'].startswith('Island02_') for b in bindings)
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),bindings=bindings,sea_actor=q['actor'],sea_component=q['component']);setattr(U,KEY,s)
   r.update(result='SHALLOW_COLOUR_CURRENT_INSPECTED',actors=625,bindings=bindings,material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph,sea_material=saved['water']);N.write(H/('reopen-'+str(os.getpid())+'.json' if canonical==H else 'inspection.json'),r)
  elif mode=='RESTORE':
   assert s;assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world();r['result']='SHALLOW_COLOUR_ORIGINAL_RESTORED'
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='HIDE_WATER':
    assert s['selected']=='Original';c=U.find_object(None,s['sea_component']);assert c.is_visible();c.set_visibility(False,False);row=s['after']['actors'][s['sea_actor']]['components'][s['sea_component']];row.update(visible=False,observable_render_eligible=False);s['selected']='DiagnosticWaterHidden';r['result']='WATER_HIDDEN_DIAGNOSTIC_ONLY'
   elif mode=='HIDE_TERRAIN':
    assert s['selected']=='Original';b=read(H/'volume-inspection.json');c=U.find_object(None,b['component']);assert c.is_visible();c.set_visibility(False,False);row=s['after']['actors'][b['actor']]['components'][b['component']];row.update(visible=False,observable_render_eligible=False);s['selected']='DiagnosticTerrainHidden';r['result']='TERRAIN_HIDDEN_DIAGNOSTIC_ONLY'
   elif mode=='INSPECT_PARAMS':
    assert s['selected']=='Original';rows=[]
    for file in ('inspection.json','volume-inspection.json'):
     q=read(H/file);mi=U.load_asset(q['material']);values={}
     for n in q['graph']['nodes']:
      p=n.get('properties',{});name=p.get('parameter_name','')
      if name.startswith('Sand'):
       if n['class']=='MaterialExpressionVectorParameter':
        value=U.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi,name);values[name]=[value.r,value.g,value.b,value.a]
       elif n['class']=='MaterialExpressionScalarParameter':values[name]=U.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,name)
     rows.append(dict(material=q['material'],values=values))
    r.update(result='BED_PARAMETERS_INSPECTED',rows=rows);N.write(H/'effective-parameters.json',r)
   elif mode=='INSPECT_VOLUME':
    assert s['selected']=='Original';b=read(H/'volume-bindings.json')[0];c=U.find_object(None,b['component']);mi=c.get_material(4);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);r.update(result='BED_SLOT4_INSPECTED',actor=b['actor'],component=b['component'],slot=4,material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph);N.write(H/'volume-inspection.json',r)
   elif mode=='VERIFY_ASSETS':r.update(runpy.run_path(str(H/'verify-assets.py'))['run'](N,H))
   elif mode=='PROMOTE':r.update(runpy.run_path(str(H/'promote.py'))['run'](N,s,H,out,observe,verify))
   elif mode.startswith('MOTION_START_'):
    assert s['selected']=='Absorption01';s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PREPARE_ABSORPTION':r.update(runpy.run_path(str(H/'prepare-absorption.py'))['run'](N,H))
   elif mode=='SELECT_ABSORPTION':
    assert s['selected']=='Original';q=read(H/'Absorption01.json');b=read(H/'volume-inspection.json');c=U.find_object(None,b['component']);expected=copy.deepcopy(s['before']);row=expected['actors'][b['actor']]['components'][b['component']]
    for entry in q['rows']:
     mat=U.load_asset(entry['material']);assert W.graph_proof(N,mat.get_editor_property('parent'))[0]==entry['signature']
     for slot in entry['slots']:
      assert c.get_material(slot).get_path_name()==entry['original'];c.set_material(slot,mat);row['materials'][slot]=mat.get_path_name();row['override_materials'][slot]=mat.get_path_name()
    s.update(after=expected,selected='Absorption01');r.update(result='ABSORPTION_STUDY_SELECTED',slots=[1,3,4])
   elif mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,H,mode.removeprefix('PREPARE_')))
   elif mode.startswith('SELECT_'):
    assert s['selected']=='Original';name=mode.removeprefix('SELECT_');q=read(H/(name+'.json'));mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature'];expected=copy.deepcopy(s['before'])
    bindings=s['bindings']
    if q.get('source_inspection')=='volume-inspection.json':
     inspection=read(H/'volume-inspection.json');bindings=[{k:inspection[k] for k in ('actor','component','slot')}]
    for b in bindings:
     U.find_object(None,b['component']).set_material(b['slot'],mat);row=expected['actors'][b['actor']]['components'][b['component']];row['materials'][b['slot']]=mat.get_path_name();assert len(row['override_materials'])>b['slot'];row['override_materials'][b['slot']]=mat.get_path_name()
    s.update(after=expected,selected=name);r.update(result='SHALLOW_COLOUR_SELECTED',selected=name,bindings=bindings)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHALLOW_COLOUR_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='graph'})
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
