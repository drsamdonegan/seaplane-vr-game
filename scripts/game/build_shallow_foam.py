"""Replace only the inspected shoreline froth pattern in an isolated water copy."""
from pathlib import Path
import json,hashlib
import unreal as U
E=U.MaterialEditingLibrary;ROOT=Path(__file__).resolve().parents[2]

def foam(mat,S):
 nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Broken shallow shoreline froth']
 S.require(len(nodes)==1,'Exact inspected froth expression');return nodes[0]

def inspect(p,S,F):
 S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Single production water component')
 mi=U.load_asset(p['source']);mat=mi.get_editor_property('parent');S.require(mat.get_path_name()==p['parent'],'Current reduced-ripple parent')
 node=foam(mat,S);code=node.get_editor_property('code');S.require('float flecks=' in code and 'float footprint=' in code and 'return band*flecks*breaks*' in code,'Current refined value-noise froth')
 return dict(material=mi.get_path_name(),parent=mat.get_path_name(),code=code,scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)})

def refine(p,S,F,rebuild=False):
 if p['refinement'].get('rounded_source'):
  mat=U.load_asset(p['destination']+'/M_ShallowWater');texture=U.load_asset(p['destination']+'/T_ShallowFroth');paths=texture.get_editor_property('asset_import_data').extract_filenames()
  S.require(len(paths)==1 and Path(paths[0]).resolve()==(ROOT/p['source_directory' if rebuild else 'previous_source_directory']/'T_ShallowFroth.png').resolve(),'Exact declared froth source')
  src=ROOT/p['source_directory'];proof=json.loads((src/'manifest.json').read_text());file=src/'T_ShallowFroth.png';S.require(hashlib.sha256(file.read_bytes()).hexdigest()==proof['sha256'] and proof['configuration']==p['texture'],'Pinned rounded source')
  task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name='T_ShallowFroth';task.automated=True;task.save=False;task.replace_existing=True;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
  texture=U.load_asset(p['destination']+'/T_ShallowFroth');texture.set_editor_property('srgb',False);texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS);texture.set_virtual_texture_streaming(False)
  U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(texture,False),'Save rounded froth')
  node=foam(mat,S);old=node.get_editor_property('code');S.require(old.endswith('return band*flecks*breaks*0.38;'),'Exact original froth amplitude')
  extra=f'float patches=smoothstep({p["settings"]["patch_threshold"][0]},{p["settings"]["patch_threshold"][1]},field.n(P.xy/{p["settings"]["patch_cm"]}+float2(T*.05,T*.02)));\n'
  code=old[:old.index('return band*flecks*breaks*')]+extra+f'return band*flecks*breaks*patches*{p["settings"]["strength"]};';node.set_editor_property('code',code)
  errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile rounded patchy froth');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save rounded froth parent')
  p['rounded_applied']=True;return dict(source=proof,before=old,code=code,compile_errors=list(errors))
 S.require(p['refinement']=={'coverage_composite':True},'Declared foam coverage compositing')
 mat=U.load_asset(p['destination']+'/M_ShallowWater');node=foam(mat,S)
 colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);opacity=E.get_material_property_input_node(mat,U.MaterialProperty.MP_OPACITY)
 S.require(isinstance(colour,U.MaterialExpressionLinearInterpolate) and isinstance(opacity,U.MaterialExpressionCustom) and opacity.get_editor_property('code')=='return max(A,F*.9);','Exact prior linear colour blend and maximum opacity')
 ci=E.get_inputs_for_material_expression(mat,colour);oi=E.get_inputs_for_material_expression(mat,opacity)
 S.require(len(ci)==3 and len(oi)==2 and ci[2]==node and oi[1]==node,'Inspected original colour and opacity connections')
 S.require(isinstance(ci[0],U.MaterialExpressionCustom) and ci[0].get_editor_property('description')=='Depth colour with underwater path absorption' and isinstance(oi[0],U.MaterialExpressionCustom) and oi[0].get_editor_property('description')=='Clear shallow transmission with restrained grazing opacity','Original clear-water inputs')
 before=dict(colour=colour.get_name(),opacity_code=opacity.get_editor_property('code'),inputs=[n.get_name() for n in ci],water_opacity=oi[0].get_name())
 g=F.module('_froth_composite','build_forest_floor_materials.py').Graph(mat)
 out=g.custom('Coverage-weighted water and foam colour','float a=saturate(A),f=saturate(F);float combined=a+f*(1-a);return (Water*a*(1-f)+Foam*f)/max(combined,0.0001);',dict(Water=ci[0],Foam=ci[1],A=oi[0],F=node),3);g.out(out,'BASE_COLOR')
 opacity.set_editor_property('code','return saturate(A)+saturate(F)*(1-saturate(A));')
 errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile coverage-composited froth');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save foam composite')
 return dict(before=before,colour_code=out.get_editor_property('code'),opacity_code=opacity.get_editor_property('code'),compile_errors=list(errors),scope='Coverage composition preserves the original clear water when foam is zero; thin filtered foam contributes its coverage instead of being multiplied by water opacity twice.')

def main(p,S,F):
 before=inspect(p,S,F);dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh foam assets')
 src=ROOT/p['source_directory'];proof=json.loads((src/'manifest.json').read_text());file=src/'T_ShallowFroth.png';S.require(hashlib.sha256(file.read_bytes()).hexdigest()==proof['sha256'] and proof['configuration']==p['texture'],'Pinned original texture')
 task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.destination_name='T_ShallowFroth';task.automated=True;task.save=False
 U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);texture=U.load_asset(dest+'/T_ShallowFroth');S.require(isinstance(texture,U.Texture2D),'Imported froth texture')
 texture.set_editor_property('srgb',False);texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS);texture.set_virtual_texture_streaming(False)
 U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(texture,False),'Save froth texture')
 mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy selected water graph');node=foam(mat,S);original=node.get_editor_property('code');S.require(original==before['code'],'Exact original pattern')
 g=F.module('_froth_graph','build_forest_floor_materials.py').Graph(mat);tex=g.node('TextureObject',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS)
 inputs=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Froth'));inputs.append(entry);node.set_editor_property('inputs',inputs);g.link(tex,node,'Froth')
 start=original.index('float flecks=');end=original.index('float breaks=',start);cfg=p['texture'];settings=p['settings']
 replacement=f'float2 uv=P.xy/{cfg["tile_cm"]}.0+float2(T*{settings["drift_uv_per_second"][0]},T*{settings["drift_uv_per_second"][1]});float flecks=Texture2DSampleGrad(Froth,FrothSampler,uv,ddx(uv),ddy(uv)).r;\n'
 code=original[:start]+replacement+original[end:];code=code[:code.index('return band*flecks*breaks*')]+f'return band*flecks*breaks*{settings["strength"]};';node.set_editor_property('code',code)
 errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile cellular froth');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save foam parent')
 mi=U.EditorAssetLibrary.duplicate_asset(p['source'],dest+'/MI_ShallowWater');S.require(mi,'Copy reduced-ripple instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
 after={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)};S.require(after==before['scalars'],'All optical/ripple scalar values unchanged');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save foam instance')
 result=dict(before=before,code=code,compile_errors=list(errors),texture=proof,scope='Froth pattern input and amplitude; existing depth band/surge/breaks preserved. Optional coverage composite makes thin froth readable over clear water.')
 if p.get('refinement'):
  if p['refinement'].get('rounded_source'):
   result['coverage_composite']=refine({**p,'refinement':{'coverage_composite':True}},S,F)
   result['refinement']=refine(p,S,F,rebuild=True)
  else:result['refinement']=refine(p,S,F)
 stats=E.get_statistics(mat);result['statistics']={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']};return result
