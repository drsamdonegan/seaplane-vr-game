"""One destination opacity correction on the original animated production parent."""
import json,copy
from pathlib import Path
H=Path(__file__).parent
CODE='float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float mask=smoothstep(0,0.02,edge);float depth=lerp(Raw.x,max(Bed*Bed*5000,0),mask);return lerp(A,1,smoothstep(1800,3200,depth)*mask);'

def verify(N,src,old,mat,mi):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');sig,graph=W.graph_proof(N,mat);_,origin=W.graph_proof(N,src)
 expected=json.loads(json.dumps(origin).replace(src.get_path_name(),mat.get_path_name()));node=next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_22'));node['properties']['code']=CODE;node['input_pin_names'].append('Bed');path=mat.get_path_name()+':MaterialExpressionTextureSample_1';node['input_nodes_in_native_order'].append(path);node['input_source_outputs'].append(dict(node=path,output='R',status='NATIVE_HELPER_RETURN'));assert graph==expected,'Only declared Custom22 edit permitted'
 time_edges=[dict(node=n['node'],source=p) for n in graph['nodes'] for p in n['input_nodes_in_native_order'] if p and ':MaterialExpressionTime_' in p];assert len(time_edges)==7
 flags={}
 for k in ('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','enable_responsive_aa'):
  a=R.encode(src.get_editor_property(k));b=R.encode(mat.get_editor_property(k));assert a==b,k;flags[k]=b
 params={}
 for kind in ('scalar','vector','texture'):
  getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');names=getattr(E,'get_'+kind+'_parameter_names');a={str(n):R.encode(getter(old,n)) for n in names(old)};b={str(n):R.encode(getter(mi,n)) for n in names(mi)};assert a==b,kind;params[kind]=b
 overrides={}
 for k in ('override_blend_mode','blend_mode','override_shading_model','shading_model','override_two_sided','two_sided','override_output_translucent_velocity','output_translucent_velocity'):
  a=R.encode(old.get_editor_property('base_property_overrides').get_editor_property(k));b=R.encode(mi.get_editor_property('base_property_overrides').get_editor_property(k));assert a==b,k;overrides[k]=b
 return dict(signature=sig,graph=graph,parameters=params,advanced_flags=flags,instance_overrides=overrides,time_bindings=time_edges,only_changed_node='MaterialExpressionCustom_22',material=mi.get_path_name(),parent=mat.get_path_name())

def prepare(N,s,dest):
 U=N.U;E=U.MaterialEditingLibrary;src=U.load_asset(s['parent']);old=U.load_asset(s['material']);path=dest+'/M_ColumnExtinction02';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),path);assert mat
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');assert node.get_editor_property('code')==json.loads((H/'extinction-prepared.json').read_text())['original_custom22'];inputs=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Bed'));inputs.append(entry);node.set_editor_property('inputs',inputs);assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1'),'R',node,'Bed');node.set_editor_property('code',CODE)
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),dest+'/MI_ColumnExtinction02');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 proof=verify(N,src,old,mat,mi);proof.update(result='ANIMATED_COLUMN_EXTINCTION_PREPARED',compile_errors=errors);N.write(H/'live-prepared.json',proof);return {k:v for k,v in proof.items() if k not in ('graph','parameters','time_bindings')}
