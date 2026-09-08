"""Unreal MCP: source-reviewed eroded ledges with preserved stratified faces."""
from pathlib import Path
import hashlib,json
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary
DEST='/Game/SeaplaneVR/Environment/CliffProjection_V2'

def main(p,S,F):
    S.require(p['source_cycles_used']==3,'Final source review required')
    S.require(hashlib.sha256((ROOT/p['slope_source_blend']).read_bytes()).hexdigest()==p['slope_source_sha256'],'Reviewed slope source differs')
    S.require(not U.EditorAssetLibrary.list_assets(DEST,True,False),'Inspect partial slope assets before retrying')
    source=ROOT/'artifacts/environment/cliff-eroded-v2';manifest=json.loads((source/'manifest.json').read_text());textures={}
    for role in ['Base','Normal']:
        path=source/('T_CliffEroded_'+role+'.png');S.require(hashlib.sha256(path.read_bytes()).hexdigest()==manifest['files'][path.name],'Baked texture differs')
        task=U.AssetImportTask();task.filename=str(path);task.destination_path=DEST;task.destination_name='T_CliffEroded_'+role
        task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One texture expected')
        tex=U.load_asset(task.imported_object_paths[0]);tex.set_editor_property('srgb',role=='Base');tex.set_editor_property('flip_green_channel',role=='Normal')
        tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
        S.require(tex.blueprint_get_size_x()==2048 and tex.blueprint_get_size_y()==2048,'Baked 2048 texture required')
        S.require(U.EditorAssetLibrary.save_loaded_asset(tex,False),'Explicit texture save failed');textures[role]=tex
    original=U.load_asset(p['material']);mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),DEST+'/M_CliffSlope')
    S.require(mat,'Parent copy failed');existing={n.get_name():n for n in E.get_material_expressions(mat)}
    tint=existing['MaterialExpressionMultiply_1'];wall=existing['MaterialExpressionLinearInterpolate_0']
    S.require([n.get_name() for n in E.get_inputs_for_material_expression(mat,tint)]==[wall.get_name(),'MaterialExpressionVectorParameter_0'],'Preserved wall colour input differs')
    G=F.module('_cliff_slope_graph','build_forest_floor_materials.py');g=G.Graph(mat)
    position=g.node('WorldPosition');geometric=g.node('VertexNormalWS')
    code='''struct FNoise {float h(float3 p){return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453);} float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1),f.x),f.y),f.z);}};FNoise v;float patch=v.n(P*.0007)*.7+v.n(P*.0014)*.3;float slope=smoothstep(.2,.65,abs(normalize(N).z));return float2(max(slope,.2+.4*patch),0);'''
    field=g.custom('Slope erosion and broad irregular patches',code,dict(P=position,N=geometric),2)
    mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(field,mask,'')
    def aligned(texture,name,size_cm,normal=False):
        tex=g.node('TextureObject',texture=texture);call=g.node('MaterialFunctionCall')
        function=U.load_asset('/Engine/Functions/Engine_MaterialFunctions01/Texturing/'+name+'.'+name)
        S.require(function and call.set_material_function(function),'World projection function required')
        size=g.node('Constant3Vector',constant=U.LinearColor(size_cm,size_cm,size_cm,1));g.link(tex,call,'TextureObject');g.link(size,call,'TextureSize')
        if normal:
            truth=g.node('StaticBool',value=True);g.link(truth,call,'WorldSpace');g.link(truth,call,'Use High Quality Normals')
        return call
    eroded=aligned(textures['Base'],'WorldAlignedTexture',400)
    g.link(g.lerp(wall,eroded,mask,'','XYZ Texture'),tint,'A')
    old_normal=E.get_material_instance_texture_parameter_value(original,'RockNrmA')
    wall_normal=aligned(old_normal,'WorldAlignedNormal',1/E.get_material_instance_scalar_parameter_value(original,'RockWorldScale'),True)
    eroded_normal=aligned(textures['Normal'],'WorldAlignedNormal',400,True)
    blend=g.lerp(wall_normal,eroded_normal,mask,'XYZ Texture','XYZ Texture');unit=g.node('Normalize')
    pins=list(E.get_material_expression_input_names(unit));S.require(len(pins)==1,'One native Normalize input required')
    g.link(blend,unit,'' if str(pins[0])=='None' else str(pins[0]));g.out(unit,'NORMAL')
    mat.set_editor_property('tangent_space_normal',False)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Shader compilation failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),DEST+'/MI_CliffSlope');S.require(mi,'Instance copy failed');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Instance save failed')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),destination=DEST,compile_errors=list(errors),textures={k:t.get_path_name() for k,t in textures.items()},normal_green_flipped=True,wall_colour_preserved=True,patch_note='Same spatial scales/range as source; native deterministic value noise is not exact Blender noise parity',statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']})
