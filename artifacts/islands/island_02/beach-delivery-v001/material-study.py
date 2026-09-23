"""Explicit beach-output controls through serial Unreal MCP; never save scene overrides."""
from pathlib import Path
import json,copy,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BeachOutput_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def run(N,s,mode,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');params=runpy.run_path(str(H.with_name('shore-edge-analysis-v001')/'water-native.py'))['parameters']
 (out/'executed-material-study.py').write_bytes(Path(__file__).read_bytes())
 actor=next(a for a in s['before']['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'));c=U.find_object(None,cp);source=actor['components'][cp]['materials'][1];mi=U.load_asset(source);parent=mi.get_editor_property('parent');old=read(H.with_name('beach-bank-v001')/'beach-inspection-1588.json');sig,graph=W.graph_proof(N,parent)
 assert source==old['source'];assert sig==old['signature'];V.C.equal(graph,old['graph'],'Current beach complete graph');V.C.equal(params(U,R,mi),old['parameters'],'Current beach full parameters')
 def bindings(mat):return {n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(mat) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))}
 V.C.equal(bindings(parent),old['texture_bindings'],'Current beach explicit texture fields')
 if mode=='INSPECT_BEACH_PENDING':
  candidate=U.load_asset(DEST+'/MI_BaseOnly01');assert candidate
  record=dict(result='PARTIAL_CONTROL_INSPECTED',dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()],candidate=candidate.get_path_name(),parent=candidate.get_editor_property('parent').get_path_name(),source_overrides=mi.get_editor_property('base_property_overrides').export_text(),candidate_overrides=candidate.get_editor_property('base_property_overrides').export_text(),parameters=params(U,R,candidate),raw_parameters={k:[v.export_text() for v in candidate.get_editor_property(k)] for k in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values')});N.write(H/'pending-inspection.json',record);return record
 if mode=='INSPECT_BEACH_STATS':
  candidate=U.load_asset(read(H/'ShallowBlend01.json')['material']);statistics={}
  for material in (mi,candidate):
   stats=E.get_statistics(material);statistics[material.get_path_name()]={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
  record=dict(result='STATIC_SHADER_STATISTICS_ONLY',statistics=statistics,scope='Compiled instruction/sampler counts only, not measured GPU time or headset performance.');N.write(H/'shader-statistics.json',record);return record
 if mode=='INSPECT_BEACH':
  record=dict(result='CURRENT_BEACH_GRAPH_PARAMETERS_TEXTURES_VERIFIED',pid=__import__('os').getpid(),component=cp,source=source,signature=sig,graph=graph,parameters=params(U,R,mi),texture_bindings=bindings(parent));N.write(H/'inspection.json',record);return dict(result=record['result'],signature=sig)
 name=mode.split('_',1)[1];assert name in ('BaseOnly01','AmbientOnly01','NeutralLit01','ShallowBlend01');assert s['selected']=='Original'
 if mode.startswith('PREPARE_'):
  assert not (H/(name+'.json')).exists()
  recovering=U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
  if recovering:
   pending=read(H/'pending-inspection.json');assert name=='BaseOnly01';assert pending['dirty']==[DEST+'/MI_BaseOnly01'];mat=U.load_asset(DEST+'/M_'+name);assert mat.get_path_name()==pending['parent']
  else:mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_'+name)
  assert mat;nodes={n.get_name():n for n in E.get_material_expressions(mat)};expected=json.loads(json.dumps(graph).replace(parent.get_path_name(),mat.get_path_name()));changes={}
  if name in ('BaseOnly01','AmbientOnly01'):
   mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);expected['settings']['shading_model']=str(U.MaterialShadingModel.MSM_UNLIT)
   if name=='BaseOnly01':
    n=nodes['MaterialExpressionMultiply_16'];assert E.connect_material_property(n,'',U.MaterialProperty.MP_EMISSIVE_COLOR);expected['outputs']['MP_EMISSIVE_COLOR']=dict(node=n.get_path_name(),output='')
  else:
   changes=read(H/'ShallowBlend01-case.json')['changes'] if name=='ShallowBlend01' else dict(MaterialExpressionCustom_23='return float3(0.5,0.5,0.5);',MaterialExpressionCustom_27='return 1.0;',MaterialExpressionCustom_28='return float3(0.0,0.0,0.0);')
   for key,code in changes.items():
    nodes[key].set_editor_property('code',code)
    next(row for row in expected['nodes'] if row['node']==nodes[key].get_path_name())['properties']['code']=code
  sig2,graph2=W.graph_proof(N,mat);V.C.equal(graph2,expected,'Only declared shading/output/custom edits');V.C.equal(bindings(mat),old['texture_bindings'],'All texture fields exact');errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  candidate=U.load_asset(DEST+'/MI_'+name) if recovering else U.EditorAssetLibrary.duplicate_asset(source,DEST+'/MI_'+name);assert candidate;E.set_material_instance_parent(candidate,mat);E.update_material_instance(candidate);expected_overrides=mi.get_editor_property('base_property_overrides').export_text();expected_overrides=expected_overrides.replace('ShadingModel=MSM_DefaultLit','ShadingModel=MSM_Unlit') if name in ('BaseOnly01','AmbientOnly01') else expected_overrides;assert candidate.get_editor_property('base_property_overrides').export_text()==expected_overrides;V.C.equal(params(U,R,candidate),old['parameters'],'All effective instance parameters exact');assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
  files={}
  for a in (mat,candidate):
   f=N.ROOT/'unreal/SeaplaneVR/Content'/(a.get_path_name().split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
  record=dict(result='BEACH_OUTPUT_CONTROL_SAVED_UNASSIGNED',material=candidate.get_path_name(),parent=mat.get_path_name(),signature=sig2,graph=graph2,changes=changes,parameters=params(U,R,candidate),texture_bindings=bindings(mat),base_overrides=candidate.get_editor_property('base_property_overrides').export_text(),packages=files,compile_errors=errors,production_accepted=False);N.write(H/(name+'.json'),record);return {k:v for k,v in record.items() if k not in ('graph','parameters','texture_bindings','base_overrides')}
 assert mode.startswith('SELECT_');record=read(H/(name+'.json'));candidate=U.load_asset(record['material']);mat=candidate.get_editor_property('parent');assert mat.get_path_name()==record['parent'];assert W.graph_proof(N,mat)[0]==record['signature'];V.C.equal(W.graph_proof(N,mat)[1],record['graph'],'Saved control exact graph');V.C.equal(params(U,R,candidate),record['parameters'],'Saved control full parameters');V.C.equal(bindings(mat),record['texture_bindings'],'Saved control texture fields');assert candidate.get_editor_property('base_property_overrides').export_text()==record['base_overrides']
 for p,d in record['packages'].items():assert N.sha(N.ROOT/p)==d,p
 for slot in (1,3):
  assert actor['components'][cp]['materials'][slot]==source;c.set_material(slot,candidate);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp];row['materials'][slot]=candidate.get_path_name();row['override_materials'][slot]=candidate.get_path_name()
 for watercp in ([] if name=='ShallowBlend01' else s['targets'].values()):
  waterc=U.find_object(None,watercp);waterc.set_visibility(False,False);row=s['after']['actors'][waterc.get_owner().get_path_name()]['components'][watercp];row['visible']=False;row['observable_render_eligible']=False
 s['selected']=name;return dict(result='BEACH_OUTPUT_CONTROL_SELECTED',selected=name,component=cp,material=candidate.get_path_name(),signature=record['signature'])
