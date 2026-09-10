"""Reproduce the selected coherent limestone graph through Unreal MCP."""
import unreal as U

def main(p,S,F):
    dest=p['destination'];S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_CliffFront'),'Fresh selected material destination')
    report=F.module('_bedded_source','build_continuous_bedded_material.py').main(dest,S,F,3)
    mat=U.EditorAssetLibrary.duplicate_asset(dest+'/M_Bedded3',dest+'/M_CliffFront');S.require(mat,'Copy coherent bedding graph')
    errors=U.MaterialEditingLibrary.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile selected graph');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save selected graph')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_CliffFront',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());U.MaterialEditingLibrary.set_material_instance_parent(mi,mat);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save selected instance')
    S.require(U.EditorAssetLibrary.delete_asset(dest+'/MI_Bedded3'),'Remove unbound staging instance');S.require(U.EditorAssetLibrary.delete_asset(dest+'/M_Bedded3'),'Remove unbound staging graph')
    report.update(material=mi.get_path_name(),compile_errors=list(errors),tile_cm=400,normal_strength=.55,albedo_gain=1.25)
    return report
