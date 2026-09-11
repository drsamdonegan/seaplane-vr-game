"""Retain the selected dry limestone and add submerged wetting/light loss."""
import unreal as U
E=U.MaterialEditingLibrary
def inspect(p,S,F):
    rows=[]
    for name in ['CliffFront','PlateauLimestone']:
        mi=U.load_asset(p['source']+'/MI_'+name);mat=mi.get_editor_property('parent')
        outputs={key:dict(node=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)).get_name(),output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR']}
        rows.append(dict(material=mi.get_path_name(),parent=mat.get_path_name(),outputs=outputs))
    return rows
def main(p,S,F):
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'New scoped material destination');G=F.module('_submerged_rock_graph','build_forest_floor_materials.py');rows=[]
    for name in ['CliffFront','PlateauLimestone']:
        original=U.load_asset(p['source']+'/MI_'+name);source=original.get_editor_property('parent');mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),p['destination']+'/M_'+name);S.require(mat,'Copy selected limestone parent')
        g=G.Graph(mat);pos=g.node('WorldPosition');old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
        S.require(E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_BASE_COLOR)=='','Inspected full RGB output')
        depth=p['attenuation_cm'];code=f'float d=max(-P.z,0);float wet=lerp(1,{p["wet_brightness"]},smoothstep(0,55,d));return C*wet*exp(-d/float3({depth[0]},{depth[1]},{depth[2]}));'
        colour=g.custom('Submerged limestone irradiance',code,dict(C=old,P=pos),3);g.out(colour,'BASE_COLOR')
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile submerged limestone');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save parent')
        mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),p['destination']+'/MI_'+name);S.require(mi,'Copy selected instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
        stats=E.get_statistics(mat);rows.append(dict(material=mi.get_path_name(),code=code,compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return rows
