"""Serial Unreal MCP inspection and review of one global daylight rig."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def require(v,m):
    if not v:raise RuntimeError(m)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def value(v):
    if isinstance(v,(bool,int,float,str)) or v is None:return v
    if isinstance(v,U.LinearColor):return [v.r,v.g,v.b,v.a]
    if isinstance(v,U.Color):return [v.r,v.g,v.b,v.a]
    if isinstance(v,U.Vector):return [v.x,v.y,v.z]
    if isinstance(v,U.Vector4):return [v.x,v.y,v.z,v.w]
    if isinstance(v,U.Rotator):return [v.pitch,v.yaw,v.roll]
    if isinstance(v,U.Object):return v.get_path_name()
    return str(v)
def props(o,names):
    return {n:value(o.get_editor_property(n)) for n in names}
def inspect():
    actors={a.get_actor_label():a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()};sun=actors['Sun'];sky=actors['Sky'];pp=actors['PPV_Game'];fog=actors['HeightFog']
    light=sun.get_component_by_class(U.DirectionalLightComponent);ambient=sky.get_component_by_class(U.SkyLightComponent)
    result={'sun_actor':sun.get_path_name(),'sun_rotation':value(sun.get_actor_rotation()),'sun_forward':value(sun.get_actor_forward_vector()),
        'sun':props(light,['intensity','light_color','use_temperature','temperature','light_source_angle','atmosphere_sun_light','mobility','cast_shadows','dynamic_shadow_distance_stationary_light','dynamic_shadow_cascades','indirect_lighting_intensity']),
        'sky':props(ambient,['intensity','light_color','source_type','cubemap','real_time_capture','sky_distance_threshold','lower_hemisphere_is_black','lower_hemisphere_color','mobility']),
        'post':props(pp.get_editor_property('settings'),['auto_exposure_method','auto_exposure_apply_physical_camera_exposure','auto_exposure_bias','auto_exposure_min_brightness','auto_exposure_max_brightness','camera_iso','camera_shutter_speed','depth_of_field_fstop','bloom_intensity','color_saturation','color_contrast']),
        'fog':props(fog.get_component_by_class(U.ExponentialHeightFogComponent),['fog_density','start_distance','fog_max_opacity','fog_inscattering_luminance'])}
    result['materials']={}
    for path in ['/Game/SeaplaneVR/Environment/Materials/MI_Sky_Island','/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island','/Game/SeaplaneVR/Environment/Finish_V1/MI_Water_Depth']:
        m=U.load_asset(path);require(isinstance(m,U.MaterialInstanceConstant),'Expected environment material');r={'parent':m.get_editor_property('parent').get_path_name()}
        for kind in ['scalar','vector','texture']:
            r[kind]={str(n):value(getattr(U.MaterialEditingLibrary,'get_material_instance_'+kind+'_parameter_value')(m,n)) for n in getattr(U.MaterialEditingLibrary,'get_'+kind+'_parameter_names')(m)}
        result['materials'][path]=r
    result['cvars']={n:U.SystemLibrary.get_console_variable_string_value(n) for n in ['r.EyeAdaptationQuality','r.DefaultFeature.AutoExposure','r.UsePreExposure','r.EyeAdaptation.PreExposureOverride']}
    parent=U.load_asset('/Game/SeaplaneVR/Environment/Finish_V1/M_Water_Depth');result['water_direction_nodes']=[]
    for node in U.MaterialEditingLibrary.get_material_expressions(parent):
        cls=node.get_class().get_name()
        if cls=='MaterialExpressionCollectionParameter':result['water_direction_nodes'].append({'name':node.get_name(),'class':cls,**props(node,['collection','parameter_name'])})
        elif cls=='MaterialExpressionConstant3Vector':result['water_direction_nodes'].append({'name':node.get_name(),'class':cls,**props(node,['constant'])})
        elif cls=='MaterialExpressionCustom':result['water_direction_nodes'].append({'name':node.get_name(),'class':cls,**props(node,['description','code'])})
    return result
def apply(p,restore=False):
    actors={a.get_actor_label():a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()};sun=actors['Sun']
    math=module('_daylight_sun_math','scripts/unity_bridge/sun_math.py');bearing=p['original_bearing_deg'] if restore else p['sun_bearing_deg'];elevation=p['original_elevation_deg'] if restore else p['sun_elevation_deg']
    pitch,yaw,roll=math.rotator_parts(bearing,elevation);rotation=U.Rotator();rotation.pitch=pitch;rotation.yaw=yaw;rotation.roll=roll
    light=sun.get_component_by_class(U.DirectionalLightComponent);sky=actors['Sky'].get_component_by_class(U.SkyLightComponent)
    require(light.get_editor_property('intensity')==p['intensity_lux'] and light.get_editor_property('temperature')==p['temperature_k'] and sky.get_editor_property('intensity')==p['sky_intensity'],'Inspected lighting calibration changed')
    sun.modify();require(sun.set_actor_rotation(rotation,False),'Sun rotation failed');sky.recapture_sky()
    expected=[-x for x in math.sun_dir_ue(bearing,elevation)];actual=value(sun.get_actor_forward_vector());require(max(abs(a-b) for a,b in zip(actual,expected))<1e-8,'Native sun direction differs from the shared convention')
def verify_world(before,after,N,sun_path):
    normal=copy.deepcopy(after);old=before['actors'][sun_path];now=normal['actors'][sun_path]
    now['transform'][3:7]=old['transform'][3:7]
    for cp,c in now['components'].items():
        for key in ['relative_transform','world_transform']:
            if key in c:c[key][3:7]=old['components'][cp][key][3:7]
    N.C.equal(before,normal,'Only the global sun orientation may change')
def main(mode,run_id):
    if mode.startswith('LAGOONRIPPLE_'):
        return module('_lagoon_ripple','scripts/game/cliff_material_finish.py').main(mode[len('LAGOONRIPPLE_'):],run_id,ROOT/'scripts/game/lagoon_ripple_balance.json')
    if mode.startswith('LAGOONBERTH_'):
        return module('_lagoon_berth','scripts/game/lagoon_berth_clearance.py').main(module('_lagoon_berth_controller','scripts/game/cliff_material_finish.py'),mode[len('LAGOONBERTH_'):],run_id)
    if mode.startswith('BEACH_PROFILE_'):
        return module('_beach_profile_native','scripts/game/beach_profile_native.py').main(module('_beach_profile_controller','scripts/game/cliff_material_finish.py'),mode[len('BEACH_PROFILE_'):],run_id)
    if mode.startswith('SHORE_CLUSTERS_'):
        return module('_shore_clusters','scripts/game/shore_rock_clusters.py').main(module('_shore_clusters_controller','scripts/game/cliff_material_finish.py'),mode[len('SHORE_CLUSTERS_'):],run_id)
    if mode=='SHORE_CONTACT_INSPECT':
        return module('_shore_contact_review','scripts/game/shore_contact_review.py').main(module('_shore_contact_controller','scripts/game/cliff_material_finish.py'),run_id)
    if mode.startswith('COSYPLAY_'):
        return module('_cosy_play','scripts/game/cosy_journey_play.py').main(mode[len('COSYPLAY_'):],run_id)
    if mode.startswith('LAGOONFLIGHT_'):
        return module('_lagoon_flight_review','scripts/game/lagoon_flight_review.py').main(mode[len('LAGOONFLIGHT_'):],run_id)
    if mode.startswith('CLIFF_BOUNCE_'):
        return module('_cliff_bounce_light','scripts/game/cliff_bounce_light.py').main(mode[len('CLIFF_BOUNCE_'):],run_id)
    if mode.startswith('JOINTED_CLIFF_MOTION_'):
        return module('_jointed_cliff_motion','scripts/game/jointed_cliff_motion.py').main(mode[len('JOINTED_CLIFF_MOTION_'):],run_id)
    if mode.startswith('CONTINUOUS_CLIFF_'):
        return module('_continuous_cliff_native','scripts/game/continuous_cliff_native.py').main(mode[len('CONTINUOUS_CLIFF_'):],run_id)
    if mode.startswith('CLIFF_BEDDING_'):
        return module('_cliff_bedding_native','scripts/game/cliff_bedding_native.py').main(mode[len('CLIFF_BEDDING_'):],run_id)
    if mode.startswith('LAGOON_COMPACT_'):
        return module('_lagoon_compact','scripts/game/lagoon_compact.py').main(mode[len('LAGOON_COMPACT_'):],run_id)
    if mode.startswith('LAGOON_COSY_'):
        return module('_lagoon_cosy','scripts/game/lagoon_compact.py').main(mode[len('LAGOON_COSY_'):],run_id,ROOT/'scripts/game/lagoon_cosy.json')
    if mode.startswith('SHOREWASH_'):
        return module('_shorewash','scripts/game/cliff_material_finish.py').main(mode[len('SHOREWASH_'):],run_id,ROOT/'scripts/game/shore_wash.json')
    if mode.startswith('COSYJOURNEY_'):
        return module('_cosyjourney','scripts/game/cosy_journey_finish.py').main(module('_cosyjourney_controller','scripts/game/cliff_material_finish.py'),mode[len('COSYJOURNEY_'):],run_id)
    if mode.startswith('COSYBEACH_'):
        if mode=='COSYBEACH_RECOVER_BUILD':
            return module('_cosybeach_recovery','scripts/game/build_cosy_beach.py').recover(module('_cosybeach_controller','scripts/game/cliff_material_finish.py'),ROOT/'scripts/game/cosy_beach.json',run_id)
        return module('_cosybeach','scripts/game/cliff_material_finish.py').main(mode[len('COSYBEACH_'):],run_id,ROOT/'scripts/game/cosy_beach.json')
    if mode.startswith('BAKE_FALLBACK_COST_'):
        return module('_bake_fallback_cost','scripts/game/lighting_fallback_cost.py').main(mode[len('BAKE_FALLBACK_COST_'):].lower(),run_id)
    if mode.startswith('BAKE_FALLBACK_'):
        return module('_bake_fallback','scripts/game/lighting_bake_fallback.py').main(mode[len('BAKE_FALLBACK_'):],run_id)
    if mode=='POST_BAKE_INSPECT':
        return module('_post_bake_inspect','scripts/game/inspect_baked_lighting.py').main(run_id)
    if mode.startswith('SCAN_LM_'):
        return module('_scan_lighting','scripts/game/scan_lighting_native.py').main(mode[len('SCAN_LM_'):],run_id)
    if mode.startswith('DEEP_OCEAN_POLICY_'):
        return module('_deep_ocean_policy','scripts/game/lighting_scene_policy.py').main(mode[len('DEEP_OCEAN_POLICY_'):],run_id,ROOT/'gates/mcp/scan-lm-scene-save-1','deep-ocean-policy',{'GEN_DeepOcean'})
    if mode.startswith('SCAN_SCENE_'):
        return module('_scan_lighting_scene','scripts/game/scan_lighting_scene.py').main(mode[len('SCAN_SCENE_'):],run_id)
    if mode in ['READ_FINAL_PREBAKE_LIGHTING_READINESS','READ_FINAL_PREBAKE_LIGHTMAP_BUDGET']:
        baseline='gates/mcp/deep-ocean-policy-audit-1'
        require(read(ROOT/baseline/'result.json')['result']=='LIGHTING_POLICY_AUDIT_PASS','Saved final water policy required')
        file='read_lighting_readiness.py' if mode.endswith('READINESS') else 'read_lightmap_budget.py'
        return module('_final_prebake_read','scripts/game/'+file).main(run_id,baseline)
    if mode.startswith('PLATEAU_LOD_CORRECTION_'):
        return module('_plateau_lod_correction','scripts/game/plateau_lod_correction.py').main(mode[len('PLATEAU_LOD_CORRECTION_'):],run_id)
    if mode in ['READ_PREBAKE_LIGHTING_READINESS','READ_PREBAKE_LIGHTMAP_BUDGET']:
        profile=read(ROOT/'scripts/game/flat_lighting_profile.json')
        require(profile['stage']=='VERIFIED_SCENE_LIGHTING_PREPARATION','Complete saved terrain integration before pre-bake audit')
        file='read_lighting_readiness.py' if mode.endswith('READINESS') else 'read_lightmap_budget.py'
        return module('_prebake_read','scripts/game/'+file).main(run_id,profile['saved_baseline'])
    if mode.startswith('FLAT_LM_'):
        return module('_flat_lighting','scripts/game/flat_lighting_native.py').main(mode[len('FLAT_LM_'):],run_id)
    if mode.startswith('OUTER_NAV_LM_'):
        return module('_outer_nav_lighting','scripts/game/outer_cliff_lighting_native.py').main('nav',mode[len('OUTER_NAV_LM_'):],run_id)
    if mode.startswith('OUTER_REAR_L_LM_'):
        return module('_outer_rear_lighting','scripts/game/outer_cliff_lighting_native.py').main('rear_l',mode[len('OUTER_REAR_L_LM_'):],run_id)
    if mode.startswith('RIDGE_LM_'):
        return module('_ridge_lighting','scripts/game/ridge_lighting_native.py').main(mode[len('RIDGE_LM_'):],run_id)
    if mode.startswith('BEACH_LM_SCENE_'):
        return module('_beach_lightmap_scene','scripts/game/beach_lightmap_scene.py').main(mode[len('BEACH_LM_SCENE_'):],run_id)
    if mode.startswith('CLIFF01_LM_'):
        if mode.startswith('CLIFF01_LM_SCENE_'):
            return module('_cliff01_scene','scripts/game/cliff01_lighting_scene.py').main(mode[len('CLIFF01_LM_SCENE_'):],run_id)
        return module('_cliff01_lightmap','scripts/game/cliff01_lighting_native.py').main(mode[len('CLIFF01_LM_'):],run_id)
    if mode.startswith('COVE_LM_'):
        if mode.startswith('COVE_LM_SCENE_'):
            return module('_cove_lighting_scene','scripts/game/cove_lighting_scene.py').main(mode[len('COVE_LM_SCENE_'):],run_id)
        return module('_cove_lightmap','scripts/game/cove_lighting_native.py').main(mode[len('COVE_LM_'):],run_id)
    if mode.startswith('SHORE_ROCK_LM_'):
        if mode.startswith('SHORE_ROCK_LM_SCENE_'):
            return module('_shore_rock_lightmap_scene','scripts/game/shore_rock_lightmaps_scene.py').main(mode[len('SHORE_ROCK_LM_SCENE_'):],run_id)
        return module('_shore_rock_lightmaps','scripts/game/shore_rock_lightmaps_native.py').main(mode[len('SHORE_ROCK_LM_'):],run_id)
    if mode=='READ_SECTOR_LIGHTING_READINESS':
        return module('_sector_lighting_readiness','scripts/game/read_lighting_readiness.py').main(run_id,'gates/mcp/lighting-sector-scene-save-1')
    if mode.startswith('SECTOR_SCENE_'):
        return module('_lighting_sector_scene','scripts/game/lighting_sectors_scene.py').main(mode[len('SECTOR_SCENE_'):],run_id)
    if mode.startswith('SECTORS_'):
        return module('_lighting_sectors','scripts/game/lighting_sectors_native.py').main(mode[len('SECTORS_'):],run_id)
    if mode.startswith('SHARED_LODS_'):
        return module('_lighting_shared_lods','scripts/game/lighting_shared_lods.py').main(mode[len('SHARED_LODS_'):],run_id)
    if mode.startswith('COVERAGE_'):
        return module('_lighting_coverage','scripts/game/lighting_coverage.py').main(mode[len('COVERAGE_'):],run_id)
    if mode.startswith('SCENE_POLICY_'):
        return module('_lighting_scene_policy','scripts/game/lighting_scene_policy.py').main(mode[len('SCENE_POLICY_'):],run_id)
    if mode=='READ_CURRENT_LIGHTING_READINESS':
        return module('_current_lighting_readiness','scripts/game/read_lighting_readiness.py').main(run_id,'gates/mcp/lighting-coverage-save-1')
    if mode.startswith('CLIFF_MATERIAL_'):
        return module('_cliff_material_finish','scripts/game/cliff_material_finish.py').main(mode[len('CLIFF_MATERIAL_'):],run_id)
    if mode.startswith('SHALLOW_WATER_'):
        return module('_shallow_water_finish','scripts/game/shallow_water_native.py').main(mode[len('SHALLOW_WATER_'):],run_id)
    if mode.startswith('SHALLOW_SHELF_'):
        return module('_shallow_shelf','scripts/game/shallow_shelf_native.py').main(mode[len('SHALLOW_SHELF_'):],run_id)
    if mode.startswith('SHALLOW_BENTHOS_'):
        return module('_shallow_benthos_finish','scripts/game/shallow_benthos_native.py').main(mode[len('SHALLOW_BENTHOS_'):],run_id)
    if mode.startswith('CLIFF_STRUCTURE_'):
        return module('_cliff_structure','scripts/game/cliff_structure_native.py').main(mode[len('CLIFF_STRUCTURE_'):],run_id)
    if mode.startswith('CLIFF_CLEANUP_'):
        return module('_cliff_cleanup','scripts/game/cliff_cleanup_native.py').main(mode[len('CLIFF_CLEANUP_'):],run_id)
    if mode.startswith('CLIFF_NATURAL_'):
        return module('_cliff_natural','scripts/game/cliff_natural_review.py').main(mode[len('CLIFF_NATURAL_'):],run_id)
    if mode.startswith('PIER_WEATHER_'):
        return module('_pier_weather','scripts/game/pier_weathering_native.py').main(mode[len('PIER_WEATHER_'):],run_id)
    if mode.startswith('PIER_DISTANCE_'):
        return module('_pier_distance','scripts/game/pier_distance_native.py').main(mode[len('PIER_DISTANCE_'):],run_id)
    if mode.startswith('PIER_LM_'):
        return module('_pier_lightmap_native','scripts/game/pier_lightmap_native.py').main(mode[len('PIER_LM_'):],run_id)
    if mode.startswith('BEACH_LM_'):
        return module('_beach_lightmap_native','scripts/game/beach_lightmap_native.py').main(mode[len('BEACH_LM_'):],run_id)
    if mode=='READ_LIGHTMAP_BUDGET':
        return module('_lightmap_budget','scripts/game/read_lightmap_budget.py').main(run_id)
    if mode.startswith('CLIFF_LM_LODS_'):
        return module('_cliff_lightmap_lods_native','scripts/game/cliff_lightmap_lods_native.py').main(mode[len('CLIFF_LM_LODS_'):],run_id)
    if mode.startswith('CLIFF_LM_'):
        return module('_cliff_lightmap_native','scripts/game/cliff_lightmap_native.py').main(mode[len('CLIFF_LM_'):],run_id)
    if mode.startswith('READ_LIGHTMAP_UVS_'):
        return module('_lightmap_uvs','scripts/game/read_lightmap_uvs.py').main(run_id,int(mode.rsplit('_',1)[1]))
    if mode=='READ_LIGHTING_READINESS':
        return module('_lighting_readiness','scripts/game/read_lighting_readiness.py').main(run_id)
    if mode=='READ_ROCK_GI':
        return module('_rock_bitangents','scripts/game/read_shore_bitangents.py').main(run_id,gi_only=True)
    if mode=='READ_ROCK_BITANGENTS':
        return module('_rock_bitangents','scripts/game/read_shore_bitangents.py').main(run_id)
    if mode in ['FLAT_INSPECT','FLAT_CONTROL','FLAT_RESTORE']:
        return module('_rock_flat','scripts/game/rock_flat_normal.py').main({'FLAT_INSPECT':'INSPECT','FLAT_CONTROL':'FLAT','FLAT_RESTORE':'RESTORE'}[mode],run_id)
    if mode in ['SAVE_ROCK_LODS','CLOSE_ROCK_LODS']:
        return module('_shore_shading_save','scripts/game/save_shore_shading.py').main('SAVE' if mode=='SAVE_ROCK_LODS' else 'CLOSE',run_id)
    if mode=='READ_FIXED_ROCKS':
        return module('_shore_shading','scripts/game/read_shore_shading.py').main(run_id,postfix=True)
    if mode=='ROCK_DIRTY_STATE':
        return module('_shore_shading','scripts/game/read_shore_shading.py').main(run_id,state_only=True)
    if mode in ['READ_ROCK_NORMALS','FIX_ROCK_LODS']:
        return module('_shore_shading','scripts/game/read_shore_shading.py').main(run_id,mode=='FIX_ROCK_LODS')
    if mode in ['SKY_PREVIEW','SKY_RESTORE']:
        return module('_beach_sky','scripts/game/beach_skylight_balance.py').main('BOUNCE_PREVIEW' if mode=='SKY_PREVIEW' else 'BOUNCE_RESTORE',run_id)
    if mode in ['BOUNCE_PREVIEW','BOUNCE_RESTORE','READ_UNLIT','READ_LIT']:
        return module('_beach_bounce','scripts/game/beach_lighting_bounce.py').main(mode,run_id)
    require(mode in ['CURRENT_INSPECT','CURRENT_VIEW','INSPECT','APPLY','SAVE','AUDIT','RESTORE'],'Fixed lighting mode required');require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Safe fresh ID required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve earlier receipts');out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        N=module('_light_nav','scripts/game/make_navigation_scene.py');O=module('_light_world','scripts/game/assign_production_cockpit.py');level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        require(N.world(U).get_outermost().get_path_name()==MAP and not level.is_in_play_in_editor(),'Production editor without PIE required')
        require(set(O.dirty_package_names(U))<=({MAP} if mode in ['APPLY','SAVE','AUDIT','RESTORE'] else set()),'Unrelated dirty packages')
        r['world_before']=O.observe(U,N);r['before']=inspect()
        if mode in ['CURRENT_INSPECT','CURRENT_VIEW']:
            r['game_view_before']=bool(level.editor_get_game_view())
            if mode=='CURRENT_VIEW':level.editor_set_game_view(True)
            r['game_view_after']=bool(level.editor_get_game_view())
            r['after']=inspect();r['world_after']=O.observe(U,N)
            N.C.equal(r['world_before'],r['world_after'],'Read-only current lighting inspection')
            N.C.equal(r['before'],r['after'],'Read-only lighting properties')
            r['dirty_after']=O.dirty_package_names(U)
            require(not r['dirty_after'],'Inspection must leave clean packages')
            r['result']='ENVIRONMENT_LIGHTING_'+mode
            (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n')
            return json.dumps({'result':r['result'],'pid':r['pid'],'receipt':str(out/'result.json')})
        p=read(ROOT/'scripts/game/environment_lighting_finish.json');baseline_file=ROOT/p['baseline_receipt'];require(hashlib.sha256(baseline_file.read_bytes()).hexdigest()==p['baseline_sha256'],'Pinned lighting baseline changed')
        baseline_record=json.loads(gzip.decompress(baseline_file.read_bytes()));baseline=baseline_record['world_after']
        if mode in ['APPLY','RESTORE']:apply(p,mode=='RESTORE')
        if mode in ['SAVE','RESTORE']:require(level.save_current_level(),'Explicit lighting map save failed')
        r['after']=inspect();r['world_after']=O.observe(U,N)
        if mode=='INSPECT':N.C.equal(r['world_before'],r['world_after'],'Read-only lighting inspection')
        else:verify_world(baseline,r['world_after'],N,r['after']['sun_actor'])
        original=baseline_record['lighting_state'];unchanged=copy.deepcopy(r['after']);unchanged['sun_rotation']=original['sun_rotation'];unchanged['sun_forward']=original['sun_forward']
        N.C.equal(original,unchanged,'Lighting intensity, sky, materials, post and fog are preserved')
        if mode!='INSPECT':
            math=module('_daylight_readback_math','scripts/unity_bridge/sun_math.py');bearing=p['original_bearing_deg'] if mode=='RESTORE' else p['sun_bearing_deg'];elevation=p['original_elevation_deg'] if mode=='RESTORE' else p['sun_elevation_deg']
            require(max(abs(a+b) for a,b in zip(r['after']['sun_forward'],math.sun_dir_ue(bearing,elevation)))<1e-8,'Saved daylight direction differs from profile')
        r['dirty_after']=O.dirty_package_names(U);r['result']='ENVIRONMENT_LIGHTING_'+mode
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n')
    require(r['result']!='FAIL',r.get('error','Lighting operation failed'))
    return json.dumps({'result':r['result'],'pid':r['pid'],'receipt':str(out/'result.json'),'dirty_after':r['dirty_after']})
