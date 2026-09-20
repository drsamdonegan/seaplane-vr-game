import json
def verify(N,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');P=N.module('probe_production_water');q=json.loads((H/'prepared2.json').read_text());mi=U.load_asset(q['material']);m=mi.get_editor_property('parent');assert m.get_path_name()==q['parent'];sig,g=W.graph_proof(N,m);assert sig==q['signature'] and g==q['graph'];params={kind:{str(n):P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};assert params==q['parameters'];original=json.loads((H/'materials.json').read_text())[q['original']];src=U.load_asset(original['parent']);assert W.graph_proof(N,src)[0]==original['signature'];flags={}
 for key in ('blend_mode','two_sided','tangent_space_normal','disable_depth_test','use_material_attributes','shading_model'):
  a=P.encode(m.get_editor_property(key));b=P.encode(src.get_editor_property(key));assert a==b;flags[key]=a
 textures={}
 for role,row in q['textures'].items():
  t=U.load_asset(row['path']);settings={k:P.encode(t.get_editor_property(k)) for k in ('srgb','compression_settings','max_texture_size','address_x','address_y')};assert settings['srgb']==(role=='Base') and settings['max_texture_size']==2048;assert t.blueprint_get_size_x()==2048 and t.blueprint_get_size_y()==2048;textures[role]=dict(path=t.get_path_name(),settings=settings)
 return dict(result='MINERAL_BEACH02_GRAPH_PARAMETERS_FLAGS_TEXTURES_PASS',signature=sig,flags=flags,textures=textures,original_material_unchanged=True,whole_goal_accepted=False)
