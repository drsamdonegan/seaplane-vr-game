"""Inspect and refine only the compact lagoon's water through serial Unreal MCP."""
from pathlib import Path
import json
import os
import re
import traceback
import hashlib
import copy
import math
import shutil

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water.json'

def recipe():return json.loads(CONFIG.read_text())

def full(path):return path if '.' in path.rsplit('/',1)[-1] else path+'.'+path.rsplit('/',1)[-1]

def verify_optional(N,terrain,out=None):
    U=N.U
    if not CONFIG.exists():return dict(actor_count=0)
    p=recipe();sea=U.load_object(None,p['component']);target=full(p['candidate_material'])
    actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
            if p['capture']['actor_tag'] in [str(t) for t in a.tags]]
    if sea.get_material(0).get_path_name()!=target:
        if actors:raise RuntimeError('Unpaired lagoon reflection capture')
        return dict(actor_count=0)
    if len(actors)!=1:raise RuntimeError('Exactly one declared lagoon reflection capture required')
    for path,digest in dict(p['source_packages'],**p['prepared_packages']).items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Pinned water package changed: '+path)
    source=U.load_asset(p['input_parent']);material=sea.get_material(0);parent=material.get_editor_property('parent')
    if parent.get_path_name()!=full(p['candidate_parent']) or not parent.get_editor_property('use_hq_forward_reflections'):
        raise RuntimeError('Prepared reflection material differs')
    if graph_proof(N,source)[0]!=p['graph_signature']:
        raise RuntimeError('Protected water graph differs')
    depth_extension=None
    if p.get('local_shore_config'):
        if p['local_shore_config']!='scripts/game/new_island_water_shore.json':raise RuntimeError('Undeclared shoreline depth extension')
        depth_extension=N.module('new_island_water_shore_native').verify(N,parent)
    elif p.get('local_coast_config'):
        if p['local_coast_config']!='scripts/game/new_island_water_coast.json':raise RuntimeError('Undeclared offshore depth extension')
        depth_extension=N.module('new_island_water_coast_native').verify(N,parent)
    elif p.get('local_path_config'):
        if p['local_path_config']!='scripts/game/new_island_water_path.json' or p.get('local_optics_config')!='scripts/game/new_island_water_optics.json':raise RuntimeError('Undeclared optical path extension')
        depth_extension=N.module('new_island_water_path_native').verify(N,parent)
    elif p.get('local_optics_config'):
        if p['local_optics_config']!='scripts/game/new_island_water_optics.json' or p.get('local_depth_config')!='scripts/game/new_island_water_depth.json':raise RuntimeError('Undeclared local optics extension')
        depth_extension=N.module('new_island_water_optics_native').verify(N,parent)
    elif p.get('local_depth_config'):
        if p['local_depth_config']!='scripts/game/new_island_water_depth.json':raise RuntimeError('Undeclared depth extension')
        depth_extension=N.module('new_island_water_depth_native').verify(N,parent)
    elif graph_proof(N,parent)[0]!=p['graph_signature']:
        raise RuntimeError('Protected water graph differs')
    for key in ('translucency_lighting_mode','blend_mode','shading_model','two_sided','use_material_attributes','use_planar_forward_reflections','screen_space_reflections'):
        if parent.get_editor_property(key)!=source.get_editor_property(key):raise RuntimeError('Protected water setting differs: '+key)
    E=U.MaterialEditingLibrary;R=N.module('probe_production_water')
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        values={str(n):R.encode(getter(material,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(material)}
        if values!=p['parameters'][kind]:raise RuntimeError('Protected water parameters differ: '+kind)
    a=actors[0]
    if not isinstance(a,U.SphereReflectionCapture) or set(str(t) for t in a.tags)!={'island_02',p['capture']['actor_tag']}:
        raise RuntimeError('Reflection actor class/tags differ')
    components=a.get_components_by_class(U.SphereReflectionCaptureComponent)
    if len(components)!=1:raise RuntimeError('One sphere reflection component required')
    c=components[0];expected=N.local_world(terrain,p['capture']['position_local_m'])
    if math.dist(N.xyz(c.get_world_location()),N.xyz(expected))>.01 or N.xyz(a.get_actor_scale3d())!=[1,1,1]:raise RuntimeError('Reflection location/scale differs')
    for key in ('influence_radius_cm','brightness'):
        prop='influence_radius' if key=='influence_radius_cm' else key
        if abs(float(c.get_editor_property(prop))-p['capture'][key])>.001:raise RuntimeError('Reflection setting differs: '+key)
    if c.get_editor_property('runtime_capture') or c.get_editor_property('cubemap') is not None or 'CAPTURED_SCENE' not in str(c.get_editor_property('reflection_source_type')):
        raise RuntimeError('Only a local static scene capture is declared')
    if p.get('built_data_sha256'):
        path=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'
        built=U.load_asset(p['built_data'])
        if not built or built.get_class().get_name()!='MapBuildDataRegistry' or N.sha(path)!=p['built_data_sha256']:
            raise RuntimeError('Saved reflection registry differs')
    result=dict(result='WATER_REFLECTION_VERIFY_PASS',actor_count=1,actor=a.get_path_name(),position_cm=N.xyz(expected),radius_cm=p['capture']['influence_radius_cm'],material=target,depth_extension=depth_extension,
                scope='Declared capture, pinned water assets/parameters and optional validated depth extension; pixel, persistence and performance evidence is separate')
    if out is not None:N.write(out/'water-reflection.json',result)
    return result

def normalize_shared_binding(N,terrain,before,after):
    """Validate the single declared shared-sea material substitution before comparison.

    The original material packages, every other sea property and every other home actor
    remain protected. This only compares the known new binding to its original identity;
    home appearance must additionally pass actual before/after visual review.
    """
    if not CONFIG.exists():return after
    p=recipe();actor=p['component'].rsplit('.',1)[0]
    row=after['actors'][actor]['components'][p['component']]
    if row['materials']!=[full(p['candidate_material'])]:return after
    verify_optional(N,terrain)
    original=before['actors'][actor]['components'][p['component']]
    normalized=copy.deepcopy(after)
    for key in ('materials','override_materials'):
        if original[key]!=[p['input_material']] or row[key]!=[full(p['candidate_material'])]:raise RuntimeError('Only the declared sea slot may change')
        normalized['actors'][actor]['components'][p['component']][key]=original[key]
    return normalized

def preview(N,out):
    U=N.U;p=recipe();terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());N.clean_world()
    N.preserve_home(terrain,True)
    if p['stage']!='PREPARED_UNASSIGNED':raise RuntimeError('Fresh prepared water candidate required')
    sea=U.load_object(None,p['component'])
    if sea.get_material(0).get_path_name()!=p['input_material']:raise RuntimeError('Original sea binding required')
    if any(a.get_components_by_class(U.ReflectionCaptureComponent) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()):raise RuntimeError('Inspected scene had no reflection captures')
    for path,digest in p['prepared_packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Prepared material package changed')
    shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    with U.ScopedEditorTransaction('Local compact lagoon reflections'):
        a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.SphereReflectionCapture,N.local_world(terrain,p['capture']['position_local_m']),U.Rotator(0,0,0))
        c=a.get_components_by_class(U.SphereReflectionCaptureComponent)[0]
        N.write(out/'capture-defaults.json',dict(radius=float(c.get_editor_property('influence_radius')),brightness=float(c.get_editor_property('brightness')),source=str(c.get_editor_property('reflection_source_type')),runtime=bool(c.get_editor_property('runtime_capture'))))
        a.set_actor_label('Island02_LagoonReflection');a.set_folder_path('Islands/Island02/Water')
        a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['capture']['actor_tag'])])
        c.set_editor_property('influence_radius',p['capture']['influence_radius_cm']);c.set_editor_property('brightness',p['capture']['brightness'])
        sea.set_material(0,U.load_asset(p['candidate_material']))
    p['stage']='PREVIEW_UNSAVED';N.write(CONFIG,p)
    verified=verify_optional(N,terrain,out);preserved,_=N.preserve_home(terrain,True)
    return dict(result='WATER_REFLECTION_PREVIEW_UNSAVED',verification=verified,preservation=preserved,
                scope='One static reflection capture and versioned shared-sea binding; inspect actual island/home views and build capture data before save')

def graph_proof(N,material):
    R=N.module('probe_production_water');R.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code')
    R.OUTPUTS+=('MP_EMISSIVE_COLOR','MP_REFRACTION');errors=[]
    graph=R.graph(N.U,material,errors)
    if errors:raise RuntimeError('Material graph read failed: '+str(errors))
    encoded=json.dumps(graph,sort_keys=True).replace(material.get_path_name(),'MATERIAL')
    return hashlib.sha256(encoded.encode()).hexdigest(),graph

def prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world();p=recipe()
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());N.preserve_home(terrain,True)
    component=U.load_object(None,p['component'])
    if not component or component.get_material(0).get_path_name()!=p['input_material']:raise RuntimeError('Inspected sea binding changed')
    for path,digest in p['source_packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Protected water source changed')
    source=U.load_asset(p['input_parent']);mi=U.load_asset(p['input_material'])
    if mi.get_editor_property('parent')!=source or source.get_editor_property('use_hq_forward_reflections'):raise RuntimeError('Inspected reflection source differs')
    if U.EditorAssetLibrary.list_assets(p['destination'],True,False):raise RuntimeError('Inspect existing candidate assets')
    signature,graph=graph_proof(N,source);N.write(out/'source-graph.json',graph)
    candidate=U.EditorAssetLibrary.duplicate_asset(p['input_parent'],p['candidate_parent'])
    if not candidate:raise RuntimeError('Water parent copy failed')
    candidate.set_editor_property('use_hq_forward_reflections',True)
    after,graph=graph_proof(N,candidate)
    if after!=signature:raise RuntimeError('Water graph changed beyond declared reflection setting')
    N.write(out/'candidate-graph.json',graph)
    errors=E.recompile_material(candidate)
    if errors is None or list(errors):raise RuntimeError('Local reflection shader compile failed: '+str(errors))
    U.EditorAssetLibrary.set_metadata_tag(candidate,'SeaplaneVR.SourceParent',p['input_parent'])
    if not U.EditorAssetLibrary.save_loaded_asset(candidate,False):raise RuntimeError('Save reflection parent failed')
    target=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['candidate_material'])
    if not target:raise RuntimeError('Water instance copy failed')
    E.set_material_instance_parent(target,candidate);E.update_material_instance(target)
    R=N.module('probe_production_water');parameters={}
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        before={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
        after={str(n):R.encode(getter(target,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(target)}
        if before!=after:raise RuntimeError('Original water parameters changed')
        parameters[kind]=after
    U.EditorAssetLibrary.set_metadata_tag(target,'SeaplaneVR.SourceMaterial',p['input_material'])
    if not U.EditorAssetLibrary.save_loaded_asset(target,False):raise RuntimeError('Save water instance failed')
    stats=E.get_statistics(candidate)
    p.update(stage='PREPARED_UNASSIGNED',graph_signature=signature,parameters=parameters)
    p['prepared_packages']={}
    for asset in (p['candidate_parent'],p['candidate_material']):
        path='unreal/SeaplaneVR/Content/'+asset.removeprefix('/Game/')+'.uasset'
        p['prepared_packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);N.clean_world();preserved,_=N.preserve_home(terrain,True)
    return dict(result='WATER_PREPARED_UNASSIGNED',graph_signature=signature,preservation=preserved,
                compile_errors=list(errors),samplers=int(stats.get_editor_property('num_samplers')),
                pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),
                scope='Unassigned versioned material: identical inspected graph/parameters with local reflection blending enabled; no scene binding changed')

def home_view(N,out):
    U=N.U;N.clean_world(False)
    views=json.loads((ROOT/'gates/environment-art-next/underwater-continuity-views.json').read_text())['views']
    v=next(r for r in views if r['name']=='pier-water')['arguments']['captureTransform']
    pos=v['location'];rot=v['rotation']
    U.get_editor_subsystem(U.UnrealEditorSubsystem).set_level_viewport_camera_info(U.Vector(pos['x'],pos['y'],pos['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']))
    U.get_editor_subsystem(U.LevelEditorSubsystem).editor_set_game_view(True)
    path=out/'home_water.png';task=U.AutomationLibrary.take_high_res_screenshot(1280,900,str(path))
    return dict(result='CAPTURE_REQUESTED',image=str(path),camera=v,task=str(task))

def status(N,out):
    U=N.U;world=N.clean_world(False);p=recipe()
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    verified=verify_optional(N,terrain,out)
    capture=U.load_object(None,verified['actor']).get_components_by_class(U.SphereReflectionCaptureComponent)[0]
    # ULevel.MapBuildData is protected in Python; inspect the registry itself through
    # the normal asset interface. Fresh reopen and rendered pixels prove persistence.
    built=U.load_asset('/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData')
    dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
    try:guid=str(capture.get_editor_property('MapBuildDataId'))
    except Exception as exc:guid='unavailable: '+str(exc)
    result=dict(result='WATER_STATUS_PASS',verification=verified,dirty=dirty,
                capture_build_id=guid,built_data=built.get_path_name() if built else None,
                built_data_class=built.get_class().get_name() if built else None,
                preservation=N.preserve_home(terrain,True)[0])
    N.write(out/'status.json',result);return result

def save_build_data(N,out):
    U=N.U;p=recipe();s=status(N,out)
    expected='/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData'
    if s['built_data']!=full(expected):raise RuntimeError('Reflection build must produce the declared level registry')
    allowed={expected,'/Game/SeaplaneVR/Maps/L_IslandJourney_V1'}
    if not set(s['dirty']).issubset(allowed):raise RuntimeError('Unexpected unsaved packages: '+str(s['dirty']))
    built=U.load_object(None,s['built_data'])
    if not U.EditorAssetLibrary.save_loaded_asset(built,False):raise RuntimeError('Reflection build-data save failed')
    path=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'
    p.update(stage='BUILT_PREVIEW_UNSAVED',built_data=s['built_data'],capture_build_id=s['capture_build_id'],built_data_sha256=N.sha(path))
    N.write(CONFIG,p)
    return dict(result='WATER_BUILD_DATA_SAVED',built_data=p['built_data'],sha256=p['built_data_sha256'],size_bytes=path.stat().st_size,
                scope='Reflection data saved explicitly; combined scene SAVE and fresh reopen remain required')

def cost(N,out):
    """Reuse the finite, restorative native CSV runner for the reflection shader A/B."""
    U=N.U;world=N.clean_world();p=recipe()
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    verify_optional(N,terrain,out)
    C=N.module('beach_detail_cost');before=C.O.observe(U,C.N)
    previous=p['input_material']
    comparison='HQ reflection shader versus original shader with the same saved capture/scene; this does not isolate the whole scene-capture system'
    mode='WATER_REFLECTION_SHADER_COST'
    if p.get('local_depth_config'):
        previous=N.module('new_island_water_depth_native').recipe()['input_material']
        comparison='Local depth/optics candidate versus saved Water_V1 reflection shader with the same capture, geometry, lighting and renderer'
        mode='WATER_LOCAL_OPTICS_COST'
    original=copy.deepcopy(before);actor=p['component'].rsplit('.',1)[0]
    for key in ('materials','override_materials'):
        original['actors'][actor]['components'][p['component']][key]=[full(previous)]
    C.F.world_file(out/'previous-binding.json.gz',original)
    C.F.world_file(out/'world-before.json.gz',before)
    view=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views']['inner_wall']
    location=N.local_world(terrain,view['position']);target=N.local_world(terrain,view['target']);delta=target-location
    pos=N.xyz(location);rot=[math.degrees(math.atan2(delta.z,math.hypot(delta.x,delta.y))),math.degrees(math.atan2(delta.y,delta.x)),0]
    views={'views':[{'name':'inner_wall','arguments':{'captureTransform':{
        'location':dict(zip(('x','y','z'),pos)),
        'rotation':dict(zip(('pitch','yaw','roll'),rot))}}}]}
    N.write(out/'views.json',views)
    r=dict(pid=os.getpid(),mode=mode,helper_sha256=N.sha(Path(__file__)),
           comparison=comparison,previous_material=full(previous),candidate_material=full(p['candidate_material']),
           map_sha256=N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    spec=dict(baseline_world=str(out/'previous-binding.json.gz'),cost_view='inner_wall')
    return json.loads(C.start(out.name,out,r,spec,world,U.get_editor_subsystem(U.LevelEditorSubsystem),
                      [U.load_object(None,p['component'])],before,C.A.packages(),str(out/'views.json')))

def inspect(N,out):
    U=N.U;E=U.MaterialEditingLibrary;world=N.clean_world()
    p=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    preservation,_=N.preserve_home(p,True)
    captures=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        for c in a.get_components_by_class(U.ReflectionCaptureComponent):
            captures.append(dict(actor=a.get_path_name(),class_name=c.get_class().get_name(),position=N.xyz(c.get_world_location())))
    material=U.load_asset('/Game/SeaplaneVR/Environment/LagoonRippleBalance_V1/M_ShallowWater')
    properties={}
    for name in ('translucency_lighting_mode','blend_mode','shading_model','two_sided','use_material_attributes','use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections'):
        try:properties[name]=str(material.get_editor_property(name))
        except Exception as exc:properties[name]='unavailable: '+str(exc)
    outputs={}
    for prop in ('BASE_COLOR','NORMAL','OPACITY','EMISSIVE_COLOR','ROUGHNESS','SPECULAR','REFRACTION','WORLD_POSITION_OFFSET'):
        n=E.get_material_property_input_node(material,getattr(U.MaterialProperty,'MP_'+prop))
        outputs[prop]=dict(name=n.get_name(),kind=n.get_class().get_name(),inputs=[q.get_name() for q in E.get_inputs_for_material_expression(material,n)]) if n else None
    cvars={}
    for name in ('r.ReflectionEnvironment','r.ReflectionCaptureResolution','r.ReflectionCapture.Runtime','r.ForwardShading','r.SSR.Quality','r.TranslucencyLightingVolumeDim'):
        cvars[name]=U.SystemLibrary.get_console_variable_int_value(name)
    methods=[n for n in dir(U.ReflectionCaptureComponent) if any(k in n for k in ('capture','reflection','radius'))]
    editor_api={cls.__name__:[n for n in dir(cls) if 'reflection' in n or 'capture' in n] for cls in (U.EditorLevelLibrary,U.LevelEditorSubsystem,U.EditorLoadingAndSavingUtils,U.UnrealEditorSubsystem)}
    report=dict(result='WATER_INSPECT_PASS',preservation=preservation,captures=captures,properties=properties,outputs=outputs,cvars=cvars,reflection_api=methods,editor_capture_api=editor_api)
    N.write(out/'water-inspection.json',report);N.clean_world();return report

def main(N,mode,run_id):
    if mode.startswith('COAST_'):
        return N.module('new_island_water_coast_native').main(N,mode[6:],run_id)
    if mode.startswith('EDGE_'):
        return N.module('new_island_water_edge_native').main(N,mode[5:],run_id)
    if mode.startswith('PATH_'):
        return N.module('new_island_water_path_native').main(N,mode[5:],run_id)
    if mode.startswith('OPTICS_'):
        return N.module('new_island_water_optics_native').main(N,mode[7:],run_id)
    if mode.startswith('DEPTH_'):
        return N.module('new_island_water_depth_native').main(N,mode[6:],run_id)
    if mode.startswith('REVIEW_'):
        return N.module('new_island_water_review').main(N,mode[7:],run_id)
    if mode in ('COST_STATUS','COST_CANCEL'):
        C=N.module('beach_detail_cost');state=getattr(N.U,C.KEY,{})
        if not state or state['out'].name!=run_id:raise ValueError('Exact water cost task required')
        if mode=='COST_CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return C.main('STATUS',run_id)
    if mode not in ('INSPECT','PREPARE','HOME_VIEW','PREVIEW','STATUS','SAVE_BUILD_DATA','COST') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared water operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(parents=True,exist_ok=False)
    record=dict(mode='WATER_'+mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:
        if mode=='COST':return json.dumps(cost(N,out))
        record.update({'INSPECT':inspect,'PREPARE':prepare,'HOME_VIEW':home_view,'PREVIEW':preview,'STATUS':status,'SAVE_BUILD_DATA':save_build_data}[mode](N,out));N.write(out/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(out/'result.json',record);raise
