"""Single-output water diagnostics; never a playable material selection."""
from pathlib import Path
import json
H=Path(__file__).parent;C=H.with_name('coast-shelf-v001');DEST='/Game/SeaplaneVR/Islands/Island02/CoastOptics_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');base=read(C/'water-manifest.json')['candidates']['RayCoast02'];record=dict(candidates={'RayCoast02':base},purpose='Single-output diagnostics, not playable improvements')
 for label,index,code in [('NoRefraction','10','return 1;'),('Opaque','7','return 1;'),('NoEmissive','30','return float3(0,0,0);'),('NoBase','23','return float3(0,0,0);')]:
  assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
  mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index);node.set_editor_property('code',code)
  errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
  for row in expected['nodes']:
   if row['node'].endswith(':MaterialExpressionCustom_'+index):row['properties']['code']=code
  V.C.equal(graph,expected,'Exactly one diagnostic custom output differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,changed_custom=index)
 N.write(H/'water-manifest.json',record);return dict(result='COAST_SINGLE_OUTPUT_DIAGNOSTICS_SAVED',candidates=list(record['candidates']))

def specular(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='NoSpecular';assert label not in record['candidates']
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_29');node.set_editor_property('code','return 0;');errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_29'):row['properties']['code']='return 0;'
 V.C.equal(graph,expected,'Only final specular output differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,changed_custom='29');N.write(H/'water-manifest.json',record);return dict(result='COAST_SPECULAR_DIAGNOSTIC_SAVED')

def depth(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');sources=read(C/'water-manifest.json')['candidates']
 for label,key,code in [('RawDepth','RayCoast02','return float3(saturate(D.x/5000),saturate(D.y/15000),0);'),('CappedDepth','DeepClamp03','return float3(saturate(D.x/5000),saturate(D.y/15000),0);'),('Solid','RayCoast02','return float3(.12,.12,.12);')]:
  assert label not in record['candidates'];base=sources[key];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);changes={'24':code,'7':'return 1;','10':'return 1;'}
  for index,new in changes.items():U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index).set_editor_property('code',new)
  mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_24');assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
  errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
  for row in expected['nodes']:
   index=row['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
   if index in changes:row['properties']['code']=changes[index]
  expected['settings']['shading_model']=str(U.MaterialShadingModel.MSM_UNLIT);expected['outputs']['MP_EMISSIVE_COLOR']=dict(node=node.get_path_name(),output='')
  V.C.equal(graph,expected,'Declared unlit depth diagnostic only');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,scope='Unlit fully opaque output diagnostic, never a playable water material.')
 N.write(H/'water-manifest.json',record);return dict(result='COAST_DEPTH_DIAGNOSTICS_SAVED')

def terminal(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='Terminal04'
 assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code')
 # Deep optical response must converge before finite submerged geometry ends.
 # Leave lagoon/passage and the distant/home region on their previous branches.
 code=original.replace('return lerp(raw,','raw=lerp(raw,float2(4500,4500/cosine),smoothstep(1200,2200,raw.x)*smoothstep(0,0.02,edge)*(1-coverage));return lerp(raw,')
 assert code!=original;node.set_editor_property('code',code);errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
 V.C.equal(graph,expected,'Only exterior terminal-depth response differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=False,production_accepted=False,changed_custom='3',scope='Converge exterior optical response at 12-22m; unchanged lagoon/passage mask and atlas boundary.')
 N.write(H/'water-manifest.json',record);return dict(result='COAST_TERMINAL_RESPONSE_TRIAL_SAVED',candidate=label)

def lighting(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02']
 for label,changes,unlit in [('UnlitWater',{},True),('LitSolid',{'23':'return float3(.12,.12,.12);','30':'return float3(0,0,0);','7':'return 1;','10':'return 1;'},False)]:
  assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label);mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label)
  for index,code in changes.items():U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index).set_editor_property('code',code)
  if unlit:mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
  errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
  for row in expected['nodes']:
   index=row['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
   if index in changes:row['properties']['code']=changes[index]
  if unlit:expected['settings']['shading_model']=str(U.MaterialShadingModel.MSM_UNLIT)
  V.C.equal(graph,expected,'Lighting isolation diagnostic only');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True)
 N.write(H/'water-manifest.json',record);return dict(result='COAST_LIGHTING_DIAGNOSTICS_SAVED')

def masks(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['Terminal04'];label='Masks'
 assert label not in record['candidates'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label)
 code='float2 d=P.xy-float2(234000,312000);float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);float2 uv=(local-float2(-25000,-8000))/50000;float edge=min(min(uv.x,uv.y),min(1-uv.x,1-uv.y));return float3(step(2200,D.x),smoothstep(0,.02,edge),step(2200,D.y));'
 changes={'24':code,'7':'return 1;','10':'return 1;'}
 for index,new in changes.items():U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index).set_editor_property('code',new)
 mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_24');assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  index=row['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
  if index in changes:row['properties']['code']=changes[index]
 expected['settings']['shading_model']=str(U.MaterialShadingModel.MSM_UNLIT);expected['outputs']['MP_EMISSIVE_COLOR']=dict(node=node.get_path_name(),output='');V.C.equal(graph,expected,'Threshold diagnostic only');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True);N.write(H/'water-manifest.json',record);return dict(result='COAST_MASK_DIAGNOSTIC_SAVED')

def fields(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['Terminal04']
 for label,index in [('FieldOpacity','7'),('FieldColour','23'),('FieldEmission','30')]:
  assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label);mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label)
  mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);constant=E.create_material_expression(mat,U.MaterialExpressionConstant);constant.set_editor_property('r',1.)
  assert E.connect_material_property(constant,'',U.MaterialProperty.MP_OPACITY);assert E.connect_material_property(constant,'',U.MaterialProperty.MP_REFRACTION)
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index);assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
  errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);assert graph['outputs']['MP_EMISSIVE_COLOR']['node']==node.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,scope='Unlit opaque raw output visualization; one new constant and three output connections.')
 N.write(H/'water-manifest.json',record);return dict(result='COAST_FIELD_DIAGNOSTICS_SAVED')

def column(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='CoastColumn05'
 assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label);mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code');needle='smoothstep(0,0.02,edge)*coverage*smoothstep(20,150,raw.x)';assert original.count(needle)==1
 code=original.replace(needle,'smoothstep(0,0.02,edge)*smoothstep(20,150,raw.x)');node.set_editor_property('code',code);errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
 V.C.equal(graph,expected,'Only extend measured water-column correction to exterior coast');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=False,production_accepted=False,changed_custom='3',scope='Use measured atlas column across exterior, retaining intersection guard and atlas edge fade. Interior values unchanged where prior coverage equals1.');N.write(H/'water-manifest.json',record);return dict(result='COAST_COLUMN_TRIAL_SAVED')

def clear(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['Solid'];label='Clear';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label)
 for index,code in {'7':'return 0;','24':'return float3(0,0,0);'}.items():U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+index).set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,scope='Zero opacity/emission unlit water to inspect submerged geometry.');N.write(H/'water-manifest.json',record);return dict(result='COAST_CLEAR_DIAGNOSTIC_SAVED')

def stable_column(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='StableColumn06';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code');needle='smoothstep(0,0.02,edge)*coverage*smoothstep(20,150,raw.x)';assert original.count(needle)==1
 code=original.replace(needle,'smoothstep(0,0.02,edge)*lerp(1,smoothstep(20,150,raw.x),coverage)');node.set_editor_property('code',code);errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
 V.C.equal(graph,expected,'Only exterior water column independent of screen-depth intersection guard');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=False,production_accepted=False,changed_custom='3');N.write(H/'water-manifest.json',record);return dict(result='COAST_STABLE_COLUMN_TRIAL_SAVED')

def rough(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['Terminal04'];label='FullyRough';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 parent=U.load_asset(base['parent']);before={k:parent.get_editor_property(k) for k in ('fully_rough','use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections')};N.write(out/'inspected-reflection-settings.json',before);assert not before['fully_rough'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);mat.set_editor_property('fully_rough',True)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,extra_properties={'fully_rough':True},before_properties=before);N.write(H/'water-manifest.json',record);return dict(result='COAST_FULLY_ROUGH_DIAGNOSTIC_SAVED',before=before)

def constant_depth(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='ConstantDepth';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3').set_editor_property('code','return float2(4500,4500);');errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True,scope='Raw water depth fixed45m and ray45m everywhere, optical diagnostic only.');N.write(H/'water-manifest.json',record);return dict(result='COAST_CONSTANT_DEPTH_DIAGNOSTIC_SAVED')
