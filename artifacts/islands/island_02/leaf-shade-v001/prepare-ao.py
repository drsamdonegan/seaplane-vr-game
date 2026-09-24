"""Source-projected occlusion for the four mature-tree distant bough materials."""
from pathlib import Path
import json
H=Path(__file__).parent
def prepare(N,s,DEST,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');mapping={};proof={};source=H/'source-ao-01/BoughOcclusion01_Padded.png';pad=json.loads((source.parent/'padding.json').read_text());assert N.sha(source)==pad['sha256']
 path=DEST+'/T_BoughOcclusion01';assert not U.EditorAssetLibrary.does_asset_exist(path)
 task=U.AssetImportTask();task.set_editor_property('filename',str(source));task.set_editor_property('destination_path',DEST);task.set_editor_property('destination_name','T_BoughOcclusion01');task.set_editor_property('automated',True);task.set_editor_property('save',False);U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);t=U.load_asset(path);assert t
 t.set_editor_property('srgb',False);t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE);t.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert U.EditorAssetLibrary.save_loaded_asset(t,False)
 for src,row in s['materials'].items():
  textures=[x['properties'].get('texture','') for x in row['graph']['nodes']]
  if not any('/BoughCrown_V5/T_Island02_LeafCluster_Normal.' in x for x in textures):continue
  assert row['outputs']['MP_OPACITY_MASK']['output']=='A';path=DEST+'/'+U.load_asset(src).get_name()+'_Occlusion01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(src,path);assert m
  tex=E.create_material_expression(m,U.MaterialExpressionTextureSample);tex.set_editor_property('texture',t);tex.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
  ao=E.create_material_expression(m,U.MaterialExpressionLinearInterpolate);ao.set_editor_property('const_a',.35);ao.set_editor_property('const_b',1.0);assert E.connect_material_expressions(tex,'R',ao,'Alpha')
  added=[tex.get_name(),ao.get_name()]
  for prop in (U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_SUBSURFACE_COLOR):
   old=E.get_material_property_input_node(m,prop);port=E.get_material_property_input_node_output_name(m,prop);assert old;node=E.create_material_expression(m,U.MaterialExpressionMultiply);assert E.connect_material_expressions(old,port,node,'A');assert E.connect_material_expressions(ao,'',node,'B');assert E.connect_material_property(node,'',prop);added.append(node.get_name())
  errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);sig,graph=W.graph_proof(N,m);mapping[src]=m.get_path_name();proof[m.get_path_name()]=dict(signature=sig,graph=graph,compile_errors=errors,source=src,added_nodes=added)
 assert len(mapping)==4,mapping;s['candidate']=mapping;result=dict(result='LEAF_SHADE1_OCCLUSION_PREPARED',materials=mapping,proof=proof,texture=t.get_path_name(),source_sha256=pad['sha256'],strength=.65,scope='Four mature-tree far-bough materials with matching 16x16 UV atlas only. Source AO scales base and subsurface; near geometry, small plants, normal, roughness and original alpha untouched.');N.write(H/'ao-trial.json',result);return {k:v for k,v in result.items() if k!='proof'}
