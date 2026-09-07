"""Fixed beach surface operations through the project Unreal MCP toolset."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def require(v,m):
    if not v:raise RuntimeError(m)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def shader_facts(mat,mi):
    rows=[]
    for n in E.get_material_expressions(mat):
        r={'name':n.get_name(),'class':n.get_class().get_name()}
        for k in ['parameter_name','default_value','texture','world_position_shader_offset','r','g','b','a','const_a','const_b','scale']:
            try:
                v=n.get_editor_property(k);r[k]=v.get_path_name() if isinstance(v,U.Object) else str(v)
            except Exception:pass
        rows.append(r)
    return {'material':mat.get_path_name(),'expressions':rows,
        'outputs':{k:{'node':E.get_material_property_input_node(mat,getattr(U.MaterialProperty,k)).get_name() if E.get_material_property_input_node(mat,getattr(U.MaterialProperty,k)) else None,'pin':E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,k))} for k in ['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS','MP_AMBIENT_OCCLUSION']},
        'textures':{str(n):E.get_material_instance_texture_parameter_value(mi,n).get_path_name() if E.get_material_instance_texture_parameter_value(mi,n) else None for n in E.get_texture_parameter_names(mi)},
        'scalars':{str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)}}
def scalar_values(p):
    return {'SandWorldScale':1/p['tile_cm'],'SandBrightness':p['sand_brightness'],'SandNormalStrength':1.0,'SandSpecular':.15,
        'CoastWetTop':p['wet_top_cm'],'CoastWetFade':p['wet_fade_cm'],'CoastWetBrightness':p['wet_brightness'],
        'CoastDryRoughness':p['dry_roughness'],'CoastWetRoughness':p['wet_roughness'],'CoastNormalStrength':p['normal_strength'],
        'CoastRootRadius':p['root_radius_cm'],'CoastRootFade':p['root_fade_cm'],'CoastRootCover':p['root_cover']}

def tune(mi,p):
    # UE5.8's setter writes successfully but returns its unchanged false local.
    # Verify the stored value rather than trusting that return.
    for name,value in scalar_values(p).items():
        E.set_material_instance_scalar_parameter_value(mi,name,value)
        require(abs(E.get_material_instance_scalar_parameter_value(mi,name)-value)<1e-5,'Scalar readback differs: '+name)
    E.set_material_instance_vector_parameter_value(mi,'SandTint',U.LinearColor(1,1,1,1))
    tint=E.get_material_instance_vector_parameter_value(mi,'SandTint');require([tint.r,tint.g,tint.b,tint.a]==[1,1,1,1],'Sand tint readback differs')
    E.update_material_instance(mi)

def create_surface(p,original,world):
    dest=p['destination'];require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspect existing beach candidate')
    source=ROOT/p['source_directory'];manifest=read(source/'manifest.json');textures={}
    for name,digest in manifest['files'].items():require(hashlib.sha256((source/name).read_bytes()).hexdigest()==digest,'Prepared source changed')
    for kind in ['Base','Normal','ARM']:
        name='T_CoastSand_'+kind;task=U.AssetImportTask();task.filename=str(source/(name+'.png'));task.destination_path=dest;task.destination_name=name
        task.automated=True;task.replace_existing=False;task.save=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);require(len(task.imported_object_paths)==1,'One prepared texture required')
        tex=U.load_asset(task.imported_object_paths[0]);require(isinstance(tex,U.Texture2D),'Texture2D required')
        tex.set_editor_property('srgb',kind=='Base');tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_MASKS if kind=='ARM' else U.TextureCompressionSettings.TC_DEFAULT)
        tex.set_editor_property('flip_green_channel',False);tex.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
        require(U.EditorAssetLibrary.save_loaded_asset(tex,False),'Prepared texture save failed');textures[kind]=tex
    mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),dest+'/M_CoastSand')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/MI_CoastSand');require(mat and mi,'Beach material copies failed')
    E.set_material_instance_parent(mi,mat)
    nodes={n.get_name():n for n in E.get_material_expressions(mat)}
    params={str(n.get_editor_property('parameter_name')):n for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureSampleParameter2D,U.MaterialExpressionScalarParameter))}
    require('SandBase' in params and 'SandNrm' in params,'Inspected sand inputs missing')
    E.set_material_instance_texture_parameter_value(mi,'SandBase',textures['Base']);E.set_material_instance_texture_parameter_value(mi,'SandNrm',textures['Normal'])
    old_base=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
    def node(cls,**props):
        n=E.create_material_expression(mat,getattr(U,'MaterialExpression'+cls),-600,160*len(created));created.append(n)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def connect(a,b,pin,output=''):require(E.connect_material_expressions(a,output,b,pin),'Material connection failed: '+pin)
    def out(a,prop,output=''):require(E.connect_material_property(a,output,getattr(U.MaterialProperty,'MP_'+prop)),'Material output failed')
    def scalar(name,value):return node('ScalarParameter',parameter_name=U.Name(name),default_value=value)
    created=[];values=scalar_values(p);constants={name:scalar(name,value) for name,value in values.items() if name.startswith('Coast')}
    position=nodes['MaterialExpressionWorldPosition_0'];xy=node('ComponentMask',r=True,g=True,b=False,a=False);connect(position,xy,'')
    z=node('ComponentMask',r=False,g=False,b=True,a=False);connect(position,z,'')
    wet_delta=node('Subtract');connect(constants['CoastWetTop'],wet_delta,'A');connect(z,wet_delta,'B')
    wet_scale=node('Divide');connect(wet_delta,wet_scale,'A');connect(constants['CoastWetFade'],wet_scale,'B')
    wet=node('Saturate');connect(wet_scale,wet,'')
    brightness=node('LinearInterpolate',const_a=1);connect(constants['CoastWetBrightness'],brightness,'B');connect(wet,brightness,'Alpha')
    shaded=node('Multiply');connect(old_base,shaded,'A');connect(brightness,shaded,'B')
    roots=[]
    for x,y in p['root_centres_cm']:
        centre=node('Constant2Vector',r=x,g=y);distance=node('Distance');connect(xy,distance,'A');connect(centre,distance,'B')
        radius=node('Subtract');connect(constants['CoastRootRadius'],radius,'A');connect(distance,radius,'B')
        falloff=node('Divide');connect(radius,falloff,'A');connect(constants['CoastRootFade'],falloff,'B')
        saturated=node('Saturate');connect(falloff,saturated,'');roots.append(saturated)
    root=roots[0]
    for other in roots[1:]:n=node('Max');connect(root,n,'A');connect(other,n,'B');root=n
    noise=node('Noise',scale=.004,quality=1,levels=2,output_min=0.0,output_max=1.0,noise_function=U.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX3D,turbulence=False)
    noisy=node('Multiply');connect(noise,noisy,'A');connect(root,noisy,'B')
    cover=node('Multiply');connect(noisy,cover,'A');connect(constants['CoastRootCover'],cover,'B')
    dry=node('OneMinus');connect(wet,dry,'');mask=node('Multiply');connect(cover,mask,'A');connect(dry,mask,'B')
    litter_uv=node('Multiply',const_b=1/p['litter_tile_cm']);connect(xy,litter_uv,'A')
    litter={}
    for role in ['Base','Normal']:
        tex=U.load_asset('/Game/SeaplaneVR/Environment/Finish_V1/T_GroundLitter_'+role);require(tex,'Existing litter texture missing')
        sample=node('TextureSample',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        connect(litter_uv,sample,'UVs');litter[role]=sample
    final=node('LinearInterpolate');connect(shaded,final,'A');connect(litter['Base'],final,'B','RGB');connect(mask,final,'Alpha');out(final,'BASE_COLOR')
    flat=node('Constant3Vector',constant=U.LinearColor(0,0,1,1));strength=node('LinearInterpolate');connect(flat,strength,'A');connect(params['SandNrm'],strength,'B','RGB');connect(constants['CoastNormalStrength'],strength,'Alpha')
    normal=node('LinearInterpolate');connect(strength,normal,'A');connect(litter['Normal'],normal,'B','RGB');connect(mask,normal,'Alpha');out(normal,'NORMAL')
    arm=node('TextureSample',texture=textures['ARM'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS);connect(nodes['MaterialExpressionComponentMask_2'],arm,'UVs')
    rough=node('LinearInterpolate');connect(constants['CoastDryRoughness'],rough,'A');connect(constants['CoastWetRoughness'],rough,'B');connect(wet,rough,'Alpha')
    rough_tex=node('Multiply');connect(arm,rough_tex,'A','G');connect(rough,rough_tex,'B');out(rough_tex,'ROUGHNESS');out(arm,'AMBIENT_OCCLUSION','R')
    errors=E.recompile_material(mat);require(errors is not None and not list(errors),'Beach shader compilation failed: '+str(errors))
    tune(mi,p)
    for asset in [mat,mi]:require(U.EditorAssetLibrary.save_loaded_asset(asset,False),'Beach material save failed')
    return mi

def main(mode,run_id):
    require(mode in ['INSPECT','PREVIEW','RESUME_PREVIEW','TUNE','SAVE','AUDIT','RESTORE'],'Fixed beach operation required')
    require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Fresh safe run ID required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve previous receipt');out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        p=read(ROOT/'scripts/game/environment_beach_surface.json')
        N=module('_beach_world','scripts/game/make_navigation_scene.py');O=module('_beach_observe','scripts/game/assign_production_cockpit.py')
        world=N.world(U);require(world.get_outermost().get_path_name()==MAP and not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(),'Production editor required')
        require(set(O.dirty_package_names(U))<=({MAP} if mode in ['TUNE','SAVE','RESTORE','AUDIT'] else {p['destination']+'/M_CoastSand',p['destination']+'/MI_CoastSand'} if mode=='RESUME_PREVIEW' else set()),'Unrelated dirty packages')
        component=U.find_object(None,p['current_component']);require(isinstance(component,U.StaticMeshComponent),'Expected beach component')
        material=component.get_material(0);original=U.load_asset(p['current_material'])
        require(material.get_path_name().split('.')[0]==(p['current_material'] if mode in ['INSPECT','PREVIEW','RESUME_PREVIEW'] else p['destination']+'/MI_CoastSand'),'Beach material changed')
        r['world_before']=O.observe(U,N);r['shader_before']=shader_facts(material.get_editor_property('parent'),material)
        if mode=='PREVIEW':material=create_surface(p,original,world);component.set_material(0,material)
        if mode=='RESUME_PREVIEW':
            material=U.load_asset(p['destination']+'/MI_CoastSand');mat=material.get_editor_property('parent')
            require(mat.get_path_name().split('.')[0]==p['destination']+'/M_CoastSand','Partial parent differs')
            require('CoastRootCover' in [str(n) for n in E.get_scalar_parameter_names(material)],'Partial graph is incomplete')
            tune(material,p)
            for asset in [mat,material]:require(U.EditorAssetLibrary.save_loaded_asset(asset,False),'Material save failed')
            component.set_material(0,material)
        if mode=='TUNE':tune(material,p);require(U.EditorAssetLibrary.save_loaded_asset(material,False),'Tuned instance save failed')
        if mode=='RESTORE':component.set_material(0,original);material=original
        if mode in ['SAVE','RESTORE']:
            component.modify();require(U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level(),'Explicit beach level save failed')
        r['shader']=shader_facts(material.get_editor_property('parent'),material);r['world_after']=O.observe(U,N)
        before=r['world_before'];after=json.loads(json.dumps(r['world_after']))
        if mode in ['PREVIEW','RESUME_PREVIEW','RESTORE']:
            actor=component.get_owner().get_path_name()
            for field in ['materials','override_materials']:after['actors'][actor]['components'][p['current_component']][field]=before['actors'][actor]['components'][p['current_component']][field]
        N.C.equal(before,after,'Only the reviewed beach material slot may change')
        if mode not in ['INSPECT','RESTORE']:
            for name,value in scalar_values(p).items():require(abs(r['shader']['scalars'][name]-value)<1e-5,'Saved sand parameter differs: '+name)
        r['dirty_after']=O.dirty_package_names(U);r['result']='BEACH_SURFACE_'+mode
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n',encoding='utf-8')
    require(r['result']!='FAIL',r.get('error','Beach operation failed'))
    return json.dumps({'result':r['result'],'pid':os.getpid(),'receipt':str(out/'result.json'),'dirty_after':r['dirty_after']})
