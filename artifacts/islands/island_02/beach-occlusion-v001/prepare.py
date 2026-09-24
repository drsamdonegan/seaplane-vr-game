"""Append measured local contact response to copied sand shaders only."""
import json
from pathlib import Path
UV_CODE='''float2 d=P.xy-float2(234000,312000);
float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y)*.01;
return float2((local.x+46.0)/90.0,(252.0-local.y)/46.0);'''
FACTOR_CODE='''float inside=step(0.0,UV.x)*step(UV.x,1.0)*step(0.0,UV.y)*step(UV.y,1.0);
float surface=smoothstep(.6,.9,N.z)*smoothstep(0.0,20.0,P.z);
return 1.0-saturate(Strength)*(1.0-saturate(AO))*inside*surface;'''
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');source=json.loads((H/'source-manifest.json').read_text());assert source['result']=='BEACH_CONTACT_OCCLUSION_BAKED' and source['device']=='CUDA';assert N.sha(Path(source['texture']))==source['texture_sha256'];assert N.sha(Path(source['source']))==source['sha256'];assert N.sha(Path(source['parent']))==source['parent_sha256']
 path=DEST+'/T_BeachContactOcclusion02'
 if not U.EditorAssetLibrary.does_asset_exist(path):
  task=U.AssetImportTask();task.set_editor_property('filename',source['texture']);task.set_editor_property('destination_path',DEST);task.set_editor_property('destination_name','T_BeachContactOcclusion02');task.set_editor_property('automated',True);task.set_editor_property('save',False);U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 else:assert s.get('partial_recovered') or s.get('reuse_texture_verified'), 'Existing texture requires inspected recovery'
 t=U.load_asset(path);assert t
 t.set_editor_property('srgb',False);t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE);t.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 for axis in ('address_x','address_y'):t.set_editor_property(axis,U.TextureAddress.TA_CLAMP)
 assert U.EditorAssetLibrary.save_loaded_asset(t,False)
 terrain=next(g for g in s['groups'] if g['label']=='Island02_Continuous69_Diagnostic');mapping={};proof={}
 for src in dict.fromkeys(terrain['materials'][i] for i in (1,3,4)):
  row=s['materials'][src];original=U.load_asset(row['parent']);assert W.graph_proof(N,original)[0]==row['signature'];path=DEST+'/'+original.get_name()+'_ContactAO01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(row['parent'],path);assert m;sampler_changes={}
  for oldnode in row['graph']['nodes']:
   if oldnode['class']!='MaterialExpressionTextureSample' or oldnode['properties']['sampler_source']!='<SamplerSourceMode.SSM_FROM_TEXTURE_ASSET: 0>':continue
   texture=U.load_asset(oldnode['properties']['texture']);assert texture.get_editor_property('address_x')==U.TextureAddress.TA_WRAP and texture.get_editor_property('address_y')==U.TextureAddress.TA_WRAP
   assert texture.get_editor_property('filter')==U.TextureFilter.TF_DEFAULT
   n=U.find_object(None,m.get_path_name()+':'+oldnode['node'].split(':')[-1]);n.set_editor_property('sampler_source',U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);sampler_changes[oldnode['node']]=oldnode['properties']['sampler_source']
  def node(cls,x,y):return E.create_material_expression(m,cls,x,y)
  def custom(code,pins,kind,x,y):
   n=node(U.MaterialExpressionCustom,x,y);n.set_editor_property('code',code);n.set_editor_property('output_type',kind);inputs=[]
   for name in pins:
    item=U.CustomInput();item.set_editor_property('input_name',U.Name(name));inputs.append(item)
   n.set_editor_property('inputs',inputs);return n
  pos=node(U.MaterialExpressionWorldPosition,-1800,3800);normal=node(U.MaterialExpressionVertexNormalWS,-1800,4000);uv=custom(UV_CODE,('P',),U.CustomMaterialOutputType.CMOT_FLOAT2,-1500,3800);assert E.connect_material_expressions(pos,'',uv,'P')
  tex=node(U.MaterialExpressionTextureSample,-1200,3800);tex.set_editor_property('texture',t);tex.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);tex.set_editor_property('sampler_source',U.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS);assert E.connect_material_expressions(uv,'',tex,'UVs')
  strength=node(U.MaterialExpressionScalarParameter,-1200,4200);strength.set_editor_property('parameter_name',U.Name('BeachContactAO'));strength.set_editor_property('default_value',.70)
  factor=custom(FACTOR_CODE,('UV','P','N','AO','Strength'),U.CustomMaterialOutputType.CMOT_FLOAT1,-800,3800)
  for n,port,pin in ((uv,'','UV'),(pos,'','P'),(normal,'','N'),(tex,'R','AO'),(strength,'','Strength')):assert E.connect_material_expressions(n,port,factor,pin)
  old=E.get_material_property_input_node(m,U.MaterialProperty.MP_BASE_COLOR);port=E.get_material_property_input_node_output_name(m,U.MaterialProperty.MP_BASE_COLOR);assert old
  mult=node(U.MaterialExpressionMultiply,-400,3800);assert E.connect_material_expressions(old,port,mult,'A');assert E.connect_material_expressions(factor,'',mult,'B');assert E.connect_material_property(mult,'',U.MaterialProperty.MP_BASE_COLOR)
  N.write(H/'compile-progress.json',dict(material=m.get_path_name(),status='compiling',shared_wrap_nodes=len(sampler_changes)))
  errors=list(E.recompile_material(m));N.write(H/'compile-progress.json',dict(material=m.get_path_name(),status='compile_returned',errors=errors));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False)
  mipath=DEST+'/'+U.load_asset(src).get_name()+'_ContactAO01';assert not U.EditorAssetLibrary.does_asset_exist(mipath);mi=U.EditorAssetLibrary.duplicate_asset(src,mipath);assert mi;E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  for kind,params in row['parameters'].items():
   for name,value in params.items():V.C.equal(R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,name)),value,'Original instance parameters preserved')
  sig,g=W.graph_proof(N,m);norm=json.loads(json.dumps(g).replace(m.get_path_name(),row['parent']));nodes={n['node']:n for n in norm['nodes']}
  for path,before in sampler_changes.items():
   assert nodes[path]['properties']['sampler_source']=='<SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS: 1>';nodes[path]['properties']['sampler_source']=before
  for n in row['graph']['nodes']:V.C.equal(nodes[n['node']],n,'Original graph nodes preserved except declared shared-wrap sampler routing')
  V.C.equal(norm['settings'],row['graph']['settings'],'Material settings exact')
  for prop,value in row['graph']['outputs'].items():
   if prop!='MP_BASE_COLOR':V.C.equal(norm['outputs'][prop],value,'All other outputs exact')
  assert W.graph_proof(N,original)[0]==row['signature'];mapping[src]=mi.get_path_name();proof[src]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,compile_errors=errors,old_base_color=old.get_name(),old_base_color_port=port,shared_wrap_nodes=sampler_changes)
 s['candidates']=mapping;result=dict(result='BEACH_CONTACT_AO_PREPARED_UNASSIGNED',materials=mapping,proof=proof,texture=t.get_path_name(),source=source,strength=.70,uv_code=UV_CODE,factor_code=FACTOR_CODE);N.write(H/'prepared.json',result);return {k:v for k,v in result.items() if k not in ('proof','source')}
