"""Native, reversible sunlight-function preview on the saved lagoon."""
from pathlib import Path
import gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_caustic_shared',ROOT/'scripts/game/cliff_material_finish.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/shallow_caustics.json';E=U.MaterialEditingLibrary

def light_state(p):
    c=U.load_object(None,p['light']);m=c.get_editor_property('light_function_material');scale=c.get_editor_property('light_function_scale')
    return dict(material=m.get_path_name() if m else None,disabled_brightness=c.get_editor_property('disabled_brightness'),fade_distance=c.get_editor_property('light_function_fade_distance'),scale=[scale.x,scale.y,scale.z])

def binding(p,candidate):
    c=U.load_object(None,p['light']);c.modify();old=p['original_light']
    c.set_light_function_material(U.load_asset(p['destination']+'/M_ShallowCaustics') if candidate else (U.load_asset(old['material']) if old['material'] else None))
    c.set_light_function_disabled_brightness(1 if candidate else old['disabled_brightness'])

def verify(p,base):
    now=O.observe(U,N);S.compare_world(now,base,N.C)
    if 'original_light' in p:
        expected=dict(p['original_light'])
        if p['stage'] in ['PREVIEW','SAVED']:expected.update(material=p['destination']+'/M_ShallowCaustics.M_ShallowCaustics',disabled_brightness=1)
        N.C.equal(light_state(p),expected,'Exact declared light function; intensity/direction and all other world state unchanged')
    return now

def build(p):
    dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh isolated caustics assets')
    src=ROOT/p['source'];proof=S.read(src/'manifest.json');file=src/'T_ShallowCausticsAtlas.png'
    S.require(S.sha(file)==proof['sha256'] and proof['configuration']==p['texture'] and proof['loop_endpoint_identical'],'Pinned cyclic source')
    task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.destination_name='T_ShallowCausticsAtlas';task.automated=True;task.save=False
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);t=U.load_asset(dest+'/T_ShallowCausticsAtlas');S.require(isinstance(t,U.Texture2D),'Import caustic atlas')
    t.set_editor_property('srgb',False);t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS);t.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Explicit atlas save')
    S.require([t.blueprint_get_size_x(),t.blueprint_get_size_y()]==proof['dimensions'],'Native atlas dimensions')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_ShallowCaustics',dest,U.Material,U.MaterialFactoryNew());S.require(mat,'Create light-function material')
    mat.set_editor_property('material_domain',U.MaterialDomain.MD_LIGHT_FUNCTION);mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
    Graph=B.B.module('_caustic_graph','build_forest_floor_materials.py').Graph;g=Graph(mat)
    texture=g.node('TextureObject',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS)
    strength=g.node('ScalarParameter',parameter_name='CausticStrength',default_value=p['settings']['strength'])
    cfg=p['texture'];settings=p['settings'];atlas=proof['dimensions'][0];pad=(cfg['cell_pixels']-cfg['interior_pixels'])/2
    code=f'''
float depth=max(-P.z,0);
float coverage=smoothstep({settings['shore_fade_cm'][0]},{settings['shore_fade_cm'][1]},depth)*(1-smoothstep({settings['deep_fade_cm'][0]},{settings['deep_fade_cm'][1]},depth));
coverage*=1-smoothstep({settings['view_fade_cm'][0]},{settings['view_fade_cm'][1]},length(P-Camera));
float2 q=P.xy/{cfg['tile_cm']}.0;
float2 dx=ddx(q)*{cfg['interior_pixels']}.0,dy=ddy(q)*{cfg['interior_pixels']}.0;
float footprint=max(length(dx),length(dy));coverage*=1-smoothstep(4,10,footprint);
dx*=min(1,8/max(length(dx),0.0001));dy*=min(1,8/max(length(dy),0.0001));
dx/={atlas}.0;dy/={atlas}.0;
float phase=frac(Time/{settings['period_seconds']}.0)*{cfg['frames']}.0;
float f0=floor(phase),f1=fmod(f0+1,{cfg['frames']}.0);
float2 local={pad}+frac(q)*{cfg['interior_pixels']}.0;
float2 uv0=(float2(fmod(f0,{cfg['columns']}.0),floor(f0/{cfg['columns']}.0))*{cfg['cell_pixels']}.0+local)/{atlas}.0;
float2 uv1=(float2(fmod(f1,{cfg['columns']}.0),floor(f1/{cfg['columns']}.0))*{cfg['cell_pixels']}.0+local)/{atlas}.0;
float density=lerp(Texture2DSampleGrad(T,TSampler,uv0,dx,dy).r,Texture2DSampleGrad(T,TSampler,uv1,dx,dy).r,frac(phase));
return 1-saturate(Strength)*coverage*(1-density);
'''
    output=g.custom('Refracted shallow light; neutral above water and at distance',code,dict(T=texture,P=g.node('WorldPosition'),Camera=g.node('CameraPositionWS'),Time=g.node('Time'),Strength=strength),1);g.out(output,'EMISSIVE_COLOR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Native light-function compilation: '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit caustic material save')
    stats=E.get_statistics(mat);p['applied_strength']=settings['strength']
    return dict(material=mat.get_path_name(),texture=t.get_path_name(),dimensions=proof['dimensions'],compile_errors=list(errors),pixel_instructions=stats.get_editor_property('num_pixel_shader_instructions'),samplers=stats.get_editor_property('num_samplers'),code=code)

def main(mode,run_id):
    if mode.startswith('MOTION_'):return B.B.module('_caustic_motion','cliff_material_motion.py').main(mode[7:],run_id,PROFILE,verify)
    S.require(mode in ['INSPECT','BUILD','PREVIEW','REIMPORT','REFINE','RESTORE','SAVE','AUDIT','CLOSE','COST_BEACH','COST_CLOSE'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Fixed caustics operation')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p['baseline']/'result.json')['packages'];packages=A.packages()
        S.require(all(packages.get(k)==v for k,v in p.get('saved_packages',pins).items()),'Protected saved content')
        S.require(all(k.startswith(p['destination'][6:]+'/') for k in set(packages)-set(pins)),'Only caustics assets added')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only declared light binding dirty');F.world_file(out/'world-before.json.gz',verify(p,base))
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Initial native light inspection');p['original_light']=light_state(p);S.require(p['original_light']['material'] is None,'No existing light function to replace')
            r['renderer']={n:U.SystemLibrary.get_console_variable_string_value(n) for n in ['r.ForwardShading','r.MSAACount','r.LightFunctionQuality','r.ShadowQuality','r.Shadow.MaxCSMResolution']}
            p.update(stage='INSPECTED',inspection_pid=os.getpid());r['light']=p['original_light'];level.editor_set_game_view(True)
        elif mode=='BUILD':S.require(p['stage']=='INSPECTED','Inspected sunlight');r['build']=build(p);p['stage']='BUILT'
        elif mode=='PREVIEW':S.require(p['stage']=='BUILT','Compiled caustics candidate');binding(p,True);p.update(stage='PREVIEW',reviews=p['reviews']+1)
        elif mode.startswith('COST_'):
            def toggle(name):binding(p,name=='candidate')
            return B.B.module('_caustic_cost','cliff_material_cost.py').main(mode.split('_')[1].lower(),run_id,p,base,out,verify,toggle)
        elif mode=='REIMPORT':
            S.require(p['stage']=='PREVIEW' and p.get('previous_source'),'Declared source revision in current preview')
            mat=U.load_asset(p['destination']+'/M_ShallowCaustics');texture=U.load_asset(p['destination']+'/T_ShallowCausticsAtlas')
            source_files=texture.get_editor_property('asset_import_data').extract_filenames()
            S.require(len(source_files)==1 and Path(source_files[0]).resolve()==(ROOT/p['previous_source']/'T_ShallowCausticsAtlas.png').resolve(),'Exact prior atlas source')
            src=ROOT/p['source'];proof=S.read(src/'manifest.json');file=src/'T_ShallowCausticsAtlas.png'
            S.require(S.sha(file)==proof['sha256'] and proof['configuration']==p['texture'] and proof['loop_endpoint_identical'],'Pinned revised cyclic source')
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name='T_ShallowCausticsAtlas';task.automated=True;task.save=False;task.replace_existing=True
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);texture=U.load_asset(p['destination']+'/T_ShallowCausticsAtlas')
            texture.set_editor_property('srgb',False);texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS);texture.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(texture,False),'Save revised atlas')
            errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Recompile revised light atlas');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save compiled light function')
            r['source_revision']=dict(previous=p.pop('previous_source'),current=p['source'],sha256=proof['sha256']);p['reviews']+=1
        elif mode=='REFINE':
            S.require(p['stage']=='PREVIEW','Current light preview');mat=U.load_asset(p['destination']+'/M_ShallowCaustics');nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))=='CausticStrength'];S.require(len(nodes)==1 and abs(nodes[0].get_editor_property('default_value')-p['applied_strength'])<1e-5,'Inspected strength parameter')
            S.require(0<=p['settings']['strength']<=1,'Bounded attenuation');nodes[0].set_editor_property('default_value',p['settings']['strength']);errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile strength refinement');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined caustics');p['applied_strength']=p['settings']['strength'];p['reviews']+=1
        elif mode=='RESTORE':S.require(p['stage']=='PREVIEW','Existing preview');binding(p,False);p['stage']='RESTORED';S.require(level.save_current_level(),'Restore original sunlight');p['saved_packages']=A.packages()
        elif mode=='SAVE':S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Reviewed caustics and cost');S.require(level.save_current_level(),'Save selected light function');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved inspection');level.editor_set_game_view(True);U.log('CAUSTICS_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('CAUSTICS_BUILD_VALIDITY_END '+run_id)
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Save or restore before close')
        after=verify(p,base);F.world_file(out/'world-after.json.gz',after);F.write(PROFILE,p);r.update(result='SHALLOW_CAUSTICS_'+mode+'_PASS',packages=A.packages(),actors=len(after['actors']),dirty=O.dirty_package_names(U),stage=p['stage'],light=light_state(p))
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Caustics operation failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
