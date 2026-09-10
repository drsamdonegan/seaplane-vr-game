"""Unreal MCP material for the connected photogrammetric cliff section."""
from pathlib import Path
import hashlib,json
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary
DEST='/Game/SeaplaneVR/Environment/CliffStructure_V7'


def main(p,S,F):
    global DEST
    DEST=p.get('destination',DEST)
    G=F.module('_cliff_surface_graph','build_forest_floor_materials.py')
    profile=p['surface'];atlas=ROOT/profile['atlas'];pins=S.read(atlas/'manifest.json')['files'];textures={}
    for role,filename in [('Base','BaseColor.png'),('Normal','NormalLinear.exr')]:
        file=atlas/filename;S.require(S.sha(file)==pins[filename],'Frozen scan surface')
        if p.get('texture_source'):
            t=U.load_asset(p['texture_source']+'/T_CliffFront_'+role);S.require(t is not None,'Inspected existing scan texture')
            textures[role]=t;continue
        path=DEST+'/T_CliffFront_'+role;S.require(not U.EditorAssetLibrary.does_asset_exist(path),'New texture only')
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name='T_CliffFront_'+role;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One texture')
        t=U.load_asset(task.imported_object_paths[0]);t.set_editor_property('srgb',role=='Base');t.set_editor_property('flip_green_channel',False)
        t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property('power_of_two_mode',U.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO);t.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
        S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Save scan texture');textures[role]=t
    original=U.load_asset('/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island');parent=original.get_editor_property('parent')
    S.require(parent.get_editor_property('tangent_space_normal'),'Inspected original tangent material')
    S.require(not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_CliffFront'),'New parent only')
    mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_CliffFront');S.require(mat,'Duplicate parent')
    old={key:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS']}
    S.require(all(v[0] for v in old.values()),'Inspected original outputs')
    g=G.Graph(mat);uv=g.node('TextureCoordinate',coordinate_index=2)
    samples={}
    for role,t in textures.items():
        n=g.node('TextureSample',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL);g.link(uv,n,'UVs');samples[role]=n
    fx,fy=profile['feather_uv']
    mask=g.custom('Blend the unique cliff surface into the preserved boundary',f'return smoothstep(0,{fx},min(UV.x,1-UV.x))*smoothstep(0,{fy},min(UV.y,1-UV.y));',dict(UV=uv),1)
    scale=','.join(str(v) for v in profile['albedo_scale']);lift=','.join(str(v) for v in profile['albedo_lift'])
    colour=g.custom('Pale coastal limestone albedo',f'return saturate(C.rgb*float3({scale})+float3({lift}));',dict(C=samples['Base']),3)
    pos=g.node('WorldPosition');normal=g.node('VertexNormalWS')
    strength=profile['normal_strength']
    mapped=g.custom('Scan detail in the connected wall basis',f'''float3 gn=normalize(N);float3 t=normalize(float3(-P.y-10000,P.x,0));t=normalize(t-gn*dot(t,gn));float3 b=normalize(cross(t,gn));return normalize(t*D.x*{strength}+b*D.y*{strength}+gn*max(D.z,.2));''',dict(P=pos,N=normal,D=samples['Normal']),3)
    old_world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(old['NORMAL'][0],old_world,'',old['NORMAL'][1])
    g.out(g.lerp(old['BASE_COLOR'][0],colour,mask,old['BASE_COLOR'][1]),'BASE_COLOR')
    g.out(g.lerp(old_world,mapped,mask),'NORMAL')
    rough=g.node('Constant',r=profile['roughness']);g.out(g.lerp(old['ROUGHNESS'][0],rough,mask,old['ROUGHNESS'][1]),'ROUGHNESS')
    mat.set_editor_property('tangent_space_normal',False)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save parent')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),DEST+'/MI_CliffFront');S.require(mi,'Copy instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),compile_errors=list(errors),profile=profile,statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']},geometry_unchanged=True,whole_world_lighting_unchanged=True)
