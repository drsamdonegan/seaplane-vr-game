"""Unreal MCP: original scan UV colour and tangent normals for a continuous cliff."""
from pathlib import Path
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary

def main(dest,S,F):
    folder=ROOT/'artifacts/environment/coastal-cliff-04-source';proof=S.read(folder/'provenance.json');textures={};reports=[]
    for role,filename in [('Base','textures/coastal_cliff_04_diff_8k.jpg'),('Normal','textures/coastal_cliff_04_nor_gl_8k.exr')]:
        source=folder/filename;S.require(S.sha(source)==proof['files'][filename]['sha256'],'Verified CC0 source')
        name='T_Continuous_'+role;S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/'+name),'Fresh source texture')
        task=U.AssetImportTask();task.filename=str(source);task.destination_path=dest;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One imported texture')
        t=U.load_asset(task.imported_object_paths[0]);t.set_editor_property('srgb',role=='Base');t.set_editor_property('flip_green_channel',role=='Normal')
        t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property('max_texture_size',4096);t.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
        S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Save scan texture');textures[role]=t
        reports.append(dict(texture=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],max_size=t.get_editor_property('max_texture_size'),srgb=t.get_editor_property('srgb'),flip_green=t.get_editor_property('flip_green_channel')))
    S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_Continuous'),'Fresh material')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Continuous',dest,U.Material,U.MaterialFactoryNew());S.require(mat,'Material creation')
    mat.set_editor_property('tangent_space_normal',True)
    g=F.module('_continuous_graph','build_forest_floor_materials.py').Graph(mat)
    base=g.node('TextureSample',texture=textures['Base'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR)
    colour=g.custom('Pale limestone retains scanned colour variation','float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);float3 hue=lerp(1,C.rgb/y,.3);return saturate(pow(y,.65)*.92*hue*float3(1.04,1,.89));',dict(C=base),3)
    normal=g.node('TextureSample',texture=textures['Normal'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    strength=g.custom('Scan normal strength','return normalize(float3(N.xy*.6,N.z));',dict(N=normal),3)
    g.out(colour,'BASE_COLOR');g.out(strength,'NORMAL');g.out(g.node('Constant',r=.86),'ROUGHNESS');g.out(g.node('Constant',r=.25),'SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Material compilation: '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save material')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_Continuous',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());E.set_material_instance_parent(mi,mat);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
    return dict(material=mi.get_path_name(),textures=reports,compile_errors=list(errors),scope='Unbound continuous scan preview; UV colour and OpenGL green-channel conversion')
