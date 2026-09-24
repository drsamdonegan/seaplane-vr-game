"""Inspect and isolate the compact island's offshore water/shelf boundary."""
from pathlib import Path
import json,os,re,time,traceback

KEY='_island02_water_edge_diagnostic'
CONTROL='/Game/SeaplaneVR/Islands/Island02/WaterEdge_Diagnostics/NoFoam'

def terrain(N):return json.loads((N.ROOT/'scripts/game/new_island_massing_v24.json').read_text())

def inspect(N,out):
    U=N.U;W=N.module('new_island_water_native');N.clean_world();p=terrain(N)
    verified=W.verify_optional(N,p);preserved,before=N.preserve_home(p,True)
    water=W.recipe();sea=U.load_object(None,water['component']);parent=sea.get_material(0).get_editor_property('parent')
    signature,graph=W.graph_proof(N,parent);N.write(out/'water-graph.json',graph)
    materials={};bindings=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if p['actor_tag'] not in [str(t) for t in a.tags]:continue
        c=a.static_mesh_component
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            role=str(slot.get_editor_property('material_slot_name'));m=c.get_material(i)
            bindings.append(dict(mesh=c.static_mesh.get_path_name(),role=role,material=m.get_path_name()))
            if role.lower().endswith(('seabed','sand')) and m.get_path_name() not in materials:
                origin=m.get_editor_property('parent');sig,g=W.graph_proof(N,origin)
                N.write(out/(origin.get_name()+'-graph.json'),g)
                materials[m.get_path_name()]=dict(parent=origin.get_path_name(),signature=sig)
    N.write(out/'terrain-bindings.json',bindings)
    cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ('r.RefractionQuality','r.ShadowQuality','r.MSAACount','r.AntiAliasingMethod','r.ForwardShading')}
    result=dict(result='WATER_EDGE_INSPECT_PASS',water_signature=signature,water_verification=verified,
                sea_mesh=sea.static_mesh.get_path_name(),sea_transform=N.pose(sea.get_world_transform()),
                seabed_materials=materials,cvars=cvars,preservation=preserved)
    preserved_after,after=N.preserve_home(p,True);assert preserved_after==preserved
    N.module('make_navigation_scene').C.equal(after,before,'Read-only water edge inspection');N.clean_world()
    return result

def prepare_no_foam(N,out,opaque=False):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');N.clean_world();p=terrain(N)
    W.verify_optional(N,p);preserved,_=N.preserve_home(p,True);water=W.recipe()
    directory=CONTROL.replace('NoFoam','Opaque') if opaque else CONTROL
    label='Opaque' if opaque else 'NoFoam'
    description='Surface foam coverage' if opaque else 'Broken shallow shoreline froth'
    code='return 1;' if opaque else 'return 0;'
    assert not U.EditorAssetLibrary.list_assets(directory,True,False),'Fresh diagnostic destination required'
    source=U.load_asset(water['candidate_parent']);_,before=W.graph_proof(N,source)
    mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),directory+'/M_Water_'+label);assert mat
    node=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')==description)
    old=node.get_editor_property('code');node.set_editor_property('code',code)
    wanted=json.loads(json.dumps(before).replace(source.get_path_name(),mat.get_path_name()))
    next(n for n in wanted['nodes'] if n['node']==node.get_path_name())['properties']['code']=code
    signature,after=W.graph_proof(N,mat);assert after==wanted
    errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
    assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    mi=U.EditorAssetLibrary.duplicate_asset(water['candidate_material'],directory+'/MI_Water_'+label);assert mi
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
    N.write(out/'source-graph.json',before);N.write(out/'control-graph.json',after);N.clean_world()
    return dict(result='WATER_EDGE_CONTROL_PREPARED_UNASSIGNED',signature=signature,material=mi.get_path_name(),original_code=old,
                changed_description=description,diagnostic_code=code,compile_errors=list(errors),preservation=preserved,
                scope='Diagnostic only. Exactly one inspected expression changed; all other represented graph nodes/settings/outputs remain exact.')

def diagnostic(N,out,view,mode):
    U=N.U;W=N.module('new_island_water_native');world=N.clean_world();p=terrain(N)
    assert not getattr(U,KEY,{}).get('active'),'Prior diagnostic active'
    W.verify_optional(N,p);preserved,_=N.preserve_home(p,True)
    no_foam=mode in ('NO_FOAM_AERIAL','OPAQUE_AERIAL','HOME_V4_BASELINE');sea=U.load_object(None,W.recipe()['component']);original_material=sea.get_material(0)
    name,target=('r.MSAACount','1') if mode=='NO_MSAA_AERIAL' else ('r.RefractionQuality','0')
    value=U.SystemLibrary.get_console_variable_string_value(name)
    assert no_foam or value and value!=target,'Different existing setting required for comparison'
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    camera=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    state=dict(active=True,started=time.perf_counter(),handle=None,in_tick=False);setattr(U,KEY,state)
    record=dict(result='RUNNING',mode=mode,pid=os.getpid(),view=view,original_cvar={} if no_foam else {name:value},diagnostic_value=target,preservation=preserved)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if no_foam:
                sea.set_material(0,original_material);assert sea.get_material(0)==original_material
            else:
                U.SystemLibrary.execute_console_command(world,name+' '+value)
                assert U.SystemLibrary.get_console_variable_string_value(name)==value
            editor.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game)
            W.verify_optional(N,p);assert N.preserve_home(p,True)[0]==preserved;N.clean_world()
        except Exception:failures.append(traceback.format_exc())
        record.update(result='WATER_EDGE_DIAGNOSTIC_RESTORED' if not error and not failures else 'FAIL',
                      error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out/'result.json',record)
    state['finish']=finish
    try:
        if no_foam:
            if mode=='HOME_V4_BASELINE':
                coast=N.module('new_island_water_coast_native').recipe()
                control=U.load_asset(coast['input_material']);assert control and control!=original_material
                N.module('new_island_water_path_native').verify(N,control.get_editor_property('parent'))
            else:
                label='Opaque' if mode=='OPAQUE_AERIAL' else 'NoFoam'
                directory=CONTROL.replace('NoFoam',label)
                control=U.load_asset(directory+'/MI_Water_'+label);assert control
                receipt='aaa04-water-edge-opaque-prepare-1' if mode=='OPAQUE_AERIAL' else 'aaa04-water-edge-no-foam-prepare-1'
                expected=json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/receipt/'result.json').read_text())
                assert W.graph_proof(N,control.get_editor_property('parent'))[0]==expected['signature']
            record.update(original_material=original_material.get_path_name(),temporary_material=control.get_path_name())
            sea.set_material(0,control);assert sea.get_material(0)==control
        else:
            U.SystemLibrary.execute_console_command(world,name+' '+target)
            assert U.SystemLibrary.get_console_variable_string_value(name)==target
        p['review_cameras_local_m']=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
        capture=W.home_view(N,out) if mode=='HOME_V4_BASELINE' else N.capture_view(p,out,view)
        record['capture']=capture;path=Path(capture['image'])
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                elapsed=time.perf_counter()-state['started']
                if elapsed>30:finish('Capture watchdog');return
                if elapsed>2 and path.exists():
                    with path.open('rb') as stream:stream.seek(-12,2);tail=stream.read()
                    if tail==b'\x00\x00\x00\x00IEND\xaeB`\x82':finish()
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',record)
        return dict(result='RUNNING',image=str(path),receipt=str(out/'result.json'))
    except Exception:finish(traceback.format_exc());raise

def main(N,mode,run_id):
    assert re.fullmatch(r'[a-z0-9-]{1,70}',run_id)
    if mode in ('STATUS','CANCEL'):
        state=getattr(N.U,KEY,{})
        if mode=='CANCEL' and state.get('active'):state['finish']('Explicit cancel')
        return json.dumps(dict(active=state.get('active',False)))
    assert mode in ('INSPECT','PREPARE_NO_FOAM','PREPARE_OPAQUE','NO_FOAM_AERIAL','OPAQUE_AERIAL','NO_REFRACTION_AERIAL','NO_REFRACTION_FRONT','NO_MSAA_AERIAL','HOME_V4_BASELINE')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        if mode=='INSPECT':r.update(inspect(N,out));N.write(out/'result.json',r);return json.dumps(r)
        if mode in ('PREPARE_NO_FOAM','PREPARE_OPAQUE'):r.update(prepare_no_foam(N,out,mode=='PREPARE_OPAQUE'));N.write(out/'result.json',r);return json.dumps(r)
        return json.dumps(diagnostic(N,out,'whole_island' if mode.endswith('AERIAL') else 'arch_detail_front',mode))
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
