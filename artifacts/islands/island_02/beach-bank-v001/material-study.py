from pathlib import Path
import json,copy,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BeachBank_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def run(N,s,mode,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');params=runpy.run_path(str(H.with_name('shore-edge-analysis-v001')/'water-native.py'))['parameters'];V=N.module('make_navigation_scene')
 actor=next(a for a in s['before']['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'));c=U.find_object(None,cp);source=s['before']['actors'][c.get_owner().get_path_name()]['components'][cp]['materials'][1];mi=U.load_asset(source);parent=mi.get_editor_property('parent');prior=read(H.with_name('shore-edge-analysis-v001')/'depth-balance-manifest.json')['records'][0];assert mi.get_path_name()==prior['candidate'];assert params(U,R,mi)==prior['after'];q=read(H.with_name('beach-limestone-v001')/'contact-candidate.json');sig,graph=W.graph_proof(N,parent);assert sig==q['signature'];V.C.equal(graph,q['graph'],'Unchanged beach parent graph')
 bindings={n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(parent) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))}
 if mode=='INSPECT_BEACH':
  r=dict(result='CURRENT_BEACH_PARENT_AND_PARAMETERS_VERIFIED',pid=__import__('os').getpid(),component=cp,source=source,parent=parent.get_path_name(),signature=sig,graph=graph,parameters=params(U,R,mi),texture_bindings=bindings,base_overrides=mi.get_editor_property('base_property_overrides').export_text());N.write(H/('beach-inspection-'+str(r['pid'])+'.json'),r);return dict(result=r['result'],component=cp,parameters=r['parameters'])
 if mode=='PREPARE_ShoreWash01':
  path=DEST+'/MI_ShoreWash01';assert not U.EditorAssetLibrary.does_asset_exist(path);assert not (H/'ShoreWash01.json').exists();candidate=U.EditorAssetLibrary.duplicate_asset(source,path);changes=dict(CoastWetTop=26.,CoastWetFade=56.,CoastWetBrightness=.82,CoastWetRoughness=.50);expected=copy.deepcopy(params(U,R,mi))
  for k,v in changes.items():E.set_material_instance_scalar_parameter_value(candidate,k,v);expected['scalar'][k]=v
  E.update_material_instance(candidate);after=params(U,R,candidate)
  for kind in expected:
   for key,value in expected[kind].items():
    if kind=='scalar' and key in changes:assert abs(after[kind][key]-value)<1e-6
    else:assert after[kind][key]==value,(kind,key)
  assert candidate.get_editor_property('parent')==parent;assert candidate.get_editor_property('base_property_overrides').export_text()==mi.get_editor_property('base_property_overrides').export_text();assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
  file=N.ROOT/'unreal/SeaplaneVR/Content'/(candidate.get_path_name().split('.')[0][6:]+'.uasset');r=dict(result='SHORE_WASH_CANDIDATE_SAVED_UNASSIGNED',source=source,material=candidate.get_path_name(),parent=parent.get_path_name(),signature=sig,changes=changes,before=params(U,R,mi),after=after,texture_bindings=bindings,packages={file.relative_to(N.ROOT).as_posix():N.sha(file)},scope='Only four wet-sand scalar parameters. Narrower softer emergent wet strip; no geometry, depth/absorption, texture, normal, water or cliff change. No new shader graph compilation required; inherited parent unchanged.',production_accepted=False);N.write(H/'ShoreWash01.json',r);return r
 assert mode in ('SELECT_NoWet','SELECT_ShoreWash01','SELECT_NoCavity','SELECT_NoContactAO');assert s['selected']=='Original'
 if mode=='SELECT_ShoreWash01':
  record=read(H/'ShoreWash01.json');candidate=U.load_asset(record['material']);assert params(U,R,candidate)==record['after'];assert candidate.get_editor_property('parent')==parent
  for p,d in record['packages'].items():assert N.sha(N.ROOT/p)==d
 else:
  candidate=c.create_dynamic_material_instance(1,mi,U.Name('BeachBank'+mode.removeprefix('SELECT_')));assert candidate
  changes={'SELECT_NoWet':dict(CoastWetBrightness=1.,CoastWetRoughness=prior['after']['scalar']['CoastDryRoughness']),'SELECT_NoCavity':dict(SandCavityAmount=0.),'SELECT_NoContactAO':dict(BeachContactAO=0.)}[mode]
  for k,v in changes.items():
   candidate.set_scalar_parameter_value(k,v);assert abs(candidate.get_scalar_parameter_value(k)-v)<1e-6
  s['diagnostic_mid']=candidate;N.write(out/'diagnostic-parameters.json',dict(mode=mode,source=source,changes=changes,parent=parent.get_path_name(),signature=sig))
 for slot in (1,3):
  assert s['before']['actors'][c.get_owner().get_path_name()]['components'][cp]['materials'][slot]==source;c.set_material(slot,candidate);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp];row['materials'][slot]=candidate.get_path_name();row['override_materials'][slot]=candidate.get_path_name()
 s['selected']=mode.removeprefix('SELECT_');return dict(result='BEACH_MATERIAL_SELECTED',selected=s['selected'],component=cp,material=candidate.get_path_name())
