"""Use native world-space bathymetry for the lagoon body's optical depth."""
import unreal as U
E=U.MaterialEditingLibrary

def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater')
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)]
    body=next(n for n in nodes if n.get_editor_property('description')=='Native column depth and bounded optical path')
    alpha=[n for n in nodes if n.get_editor_property('description')=='Clear shallow transmission with restrained grazing opacity' and body in E.get_inputs_for_material_expression(mat,n)]
    S.require(len(alpha)==1 and alpha[0].get_editor_property('code')==p['refinement']['previous_alpha_code'],'Exact active reviewed depth preview')
    alpha[0].set_editor_property('code',p['refinement']['alpha_code'])
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile deep-water extinction')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save deep opacity refinement')
    return dict(before=p['refinement']['previous_alpha_code'],after=p['refinement']['alpha_code'],compile_errors=list(errors))

def inspect(p,S,F):
    graph=F.module('_depth_water_inspect','build_water_wavelets_finish.py').inspect(p,S,F)
    graph['texture_enums']=dict(compression=[n for n in dir(U.TextureCompressionSettings) if 'GRAY' in n],sampler=[n for n in dir(U.MaterialSamplerType) if 'GRAY' in n])
    return graph

def main(p,S,F):
    from pathlib import Path
    before=inspect(p,S,F);dest=p['destination'];source=F.ROOT/p['bathymetry_source'] if hasattr(F,'ROOT') else Path(__file__).resolve().parents[2]/p['bathymetry_source']
    proof=S.read(source/'manifest.json');image=source/'T_LagoonBathymetry.png'
    S.require(S.sha(image)==proof['image_sha256'],'Pinned native depth source')
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh bathymetry water destination')
    task=U.AssetImportTask();task.filename=str(image);task.destination_path=dest;task.destination_name='T_LagoonBathymetry';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One native depth texture')
    tex=U.load_asset(task.imported_object_paths[0]);tex.set_editor_property('srgb',False);tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE)
    tex.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',U.TextureAddress.TA_CLAMP);tex.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
    S.require(U.EditorAssetLibrary.save_loaded_asset(tex,False),'Save linear native depth texture')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy saved wavelet material')
    props=['BASE_COLOR','NORMAL','OPACITY','ROUGHNESS','SPECULAR','EMISSIVE_COLOR','REFRACTION','WORLD_POSITION_OFFSET']
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in props}
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)]
    foam=next(n for n in nodes if n.get_editor_property('description')=='Broken shallow shoreline froth')
    depth=next(n for n in E.get_inputs_for_material_expression(mat,foam) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Vertical depth and underwater ray length')
    chosen=[n for n in nodes if n.get_editor_property('description') in ['Depth colour with underwater path absorption','Clear shallow transmission with restrained grazing opacity','Shallow ambient optical scattering'] and depth in E.get_inputs_for_material_expression(mat,n)]
    S.require(len(chosen)==3,'Only three active optical consumers')
    g=F.module('_depth_water_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');uv=g.custom('Native bed atlas world coordinates','return (P.xy-float2(-40000,-46000))/float2(80000,76000);',dict(P=pos),2)
    sample=g.node('TextureSample',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);g.link(uv,sample,'UVs')
    code='''float depth=max(B.r*B.r*5000,0);
float cosine=max(abs(normalize(Eye-P).z),.12);
float2 stable=float2(min(D.x,depth),min(D.y,depth/cosine));
float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));
return lerp(D,stable,smoothstep(0,.02,edge));'''
    body=g.custom('Native column depth and bounded optical path',code,dict(B=sample,D=depth,Eye=g.node('CameraPositionWS'),P=pos,UV=uv),2)
    for n in chosen:g.link(body,n,'D')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile depth water: '+str(errors))
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==n for k,n in outputs.items()),'Every final output link preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save column-depth parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],dest+'/MI_ShallowWater');S.require(mi,'Copy current water instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require({str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}==before['scalars'],'Water parameter values unchanged')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save depth water instance')
    return dict(changed_optical_consumers=[n.get_name() for n in chosen],code=code,texture=tex.get_path_name(),texture_size=[tex.blueprint_get_size_x(),tex.blueprint_get_size_y()],compile_errors=list(errors),source=proof,scope='Optical depth only. Existing waves, foam, refraction, physical displacement and all geometry/collision remain unchanged.')
