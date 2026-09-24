"""One-variable temporary water diagnostics. No asset or map mutations/saves."""
from pathlib import Path
import gzip,json,os,re,time,traceback

ROOT=Path(__file__).parent
KEY='_island02_water_boundary_v1'

def main(N,mode,run_id):
    if mode in ('SAVE','AUDIT'):
        import runpy
        return runpy.run_path(str(ROOT/'retention.py'))['main'](N,mode,run_id)
    if mode.startswith('REVIEW_'):
        import runpy
        return runpy.run_path(str(ROOT/'review.py'))['main'](N,mode.removeprefix('REVIEW_'),run_id)
    U=N.U;q=json.loads((ROOT/'config.json').read_text())
    if mode.endswith('_AERIAL'):
        q['camera']=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']['whole_island']
        mode=mode.removesuffix('_AERIAL')
    if mode.endswith('_OVERHEAD'):
        q['camera']=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']['lagoon_overhead']
        mode=mode.removesuffix('_OVERHEAD')
    state=getattr(U,KEY,None)
    if mode in ('STATUS','CANCEL'):
        if mode=='CANCEL' and state and state.get('active'):state['finish']('Explicit cancellation')
        return json.dumps(dict(active=bool(state and state.get('active')),record=state.get('record') if state else None))
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    assert mode in ('INSPECT','SHADING_INSPECT','BASELINE','NO_WATER','PREVIOUS_SAND','CONTINUOUS_SUBSTRATE',*q['diagnostics'])
    assert not state or not state.get('active')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    N.write(out/'config.json',q);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)),config_sha256=N.sha(ROOT/'config.json'))
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    try:
        world=N.clean_world();map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        assert N.sha(map_file)==q['map_sha256']
        p=json.loads((N.ROOT/q['terrain']).read_text())
        if mode=='INSPECT':
            preservation,before=N.preserve_home(p,True);packages=N.packages()
            cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ('r.ShadowQuality','r.RefractionQuality','r.ReflectionEnvironment','r.MSAACount','r.ForwardShading','r.ScreenPercentage','r.AntiAliasingMethod')}
            assert all(cvars.values())
            (out/'world.json.gz').write_bytes(gzip.compress(json.dumps(before,separators=(',',':')).encode()))
            N.write(out/'packages.json',packages)
            state=dict(active=False,world=before,packages=packages,pid=os.getpid(),preservation=preservation)
            setattr(U,KEY,state)
            V.C.equal(observe(),before,'Water diagnostic inspection exact world');N.clean_world()
            r.update(result='WATER_BOUNDARY_INSPECT_PASS',preservation=preservation,cvars=cvars,map_sha256=q['map_sha256'])
            N.write(out/'result.json',r);return json.dumps(r)
        assert state and state['pid']==os.getpid(),'Read-only inspection must precede comparison'
        V.C.equal(observe(),state['world'],'Exact retained world before diagnostic')
        assert N.packages()==state['packages']
        if mode=='SHADING_INSPECT':
            E=U.MaterialEditingLibrary;materials={}
            for path in ('/Game/SeaplaneVR/Environment/ShallowBed_V2/M_CoastSand','/Game/SeaplaneVR/Islands/Island02/ShoreDetail_V1/M_ShoreSand'):
                mat=U.load_asset(path);assert mat
                signature,graph=N.module('new_island_water_native').graph_proof(N,mat)
                name=mat.get_name();N.write(out/(name+'-graph.json'),graph)
                materials[path]=dict(tangent_space_normal=mat.get_editor_property('tangent_space_normal'),signature=signature,outputs={key:str(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ('NORMAL','BASE_COLOR','ROUGHNESS','AMBIENT_OCCLUSION')})
            V.C.equal(observe(),state['world'],'Read-only shade inspection exact');N.clean_world()
            r.update(result='WATER_BOUNDARY_SHADING_INSPECT_PASS',materials=materials);N.write(out/'result.json',r);return json.dumps(r)
        editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        original=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
        sea=U.load_object(None,N.module('new_island_water_native').recipe()['component'])
        sea_visible=sea.get_editor_property('visible');assert sea_visible
        sand=[]
        if mode=='PREVIOUS_SAND':
            retained=json.loads((N.ROOT/'artifacts/islands/island_02/shore-detail-v001/retention.json').read_text())
            assert retained['map_sha256']==q['map_sha256'] and len(retained['bindings'])==17
            for row in retained['bindings']:
                c=U.load_object(None,row['component']);previous=U.load_asset(row['material']);current=c.get_material(row['slot'])
                assert current.get_path_name()==retained['material'] and previous and previous!=current
                sand.append((c,row['slot'],current,previous))
        if mode=='CONTINUOUS_SUBSTRATE':
            prior='/Game/SeaplaneVR/Islands/Island02/Lagoon_V1/MI_Island02_Seabed.MI_Island02_Seabed'
            target=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreDetail_V1/MI_ShoreSand');assert target
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if 'island_02' not in [str(t) for t in actor.tags]:continue
                for c in actor.get_components_by_class(U.StaticMeshComponent):
                    for slot,current in enumerate(c.get_materials()):
                        if current and current.get_path_name()==prior:sand.append((c,slot,current,target))
            assert len(sand)==18
        controls=q['diagnostics'].get(mode,{})
        cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in controls}
        assert all(cvars[k] and cvars[k]!=v for k,v in controls.items()),'Diagnostic must differ from actual setting'
        state.update(active=True,handle=None,in_tick=False,started=time.perf_counter(),captured=False)
        r.update(result='RUNNING',original_cvars=cvars,temporary_cvars=controls,preservation=state['preservation'],camera=q['camera'],restore_errors=[])
        state['record']=r
        def finish(error=None):
            if not state['active']:return
            state['active']=False
            if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
            failures=[]
            for c,slot,current,previous in sand:
                try:c.set_material(slot,current);assert c.get_material(slot)==current
                except Exception:failures.append(traceback.format_exc())
            if mode=='NO_WATER':
                try:sea.set_visibility(sea_visible,False);assert sea.get_editor_property('visible')==sea_visible
                except Exception:failures.append(traceback.format_exc())
            for k,value in cvars.items():
                try:
                    U.SystemLibrary.execute_console_command(world,k+' '+value)
                    assert U.SystemLibrary.get_console_variable_string_value(k)==value
                except Exception:failures.append(traceback.format_exc())
            try:
                editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game)
                actual=editor.get_level_viewport_camera_info()
                V.C.equal([N.xyz(actual[0]),[actual[1].pitch,actual[1].yaw,actual[1].roll]],[N.xyz(original[0]),[original[1].pitch,original[1].yaw,original[1].roll]],'Diagnostic camera restored')
                assert level.editor_get_game_view()==game
                V.C.equal(observe(),state['world'],'Exact world after diagnostic')
                assert N.packages()==state['packages'] and N.sha(map_file)==q['map_sha256'];N.clean_world()
            except Exception:failures.append(traceback.format_exc())
            r.update(result='WATER_BOUNDARY_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'],map_sha256=N.sha(map_file))
            N.write(out/'result.json',r)
        state['finish']=finish
        try:
            for c,slot,current,previous in sand:c.set_material(slot,previous);assert c.get_material(slot)==previous
            if sand:r['temporary_sand_bindings']=[dict(component=c.get_path_name(),slot=slot,original=current.get_path_name(),temporary=previous.get_path_name()) for c,slot,current,previous in sand]
            if mode=='NO_WATER':
                sea.set_visibility(False,False);assert not sea.get_editor_property('visible')
                r['temporary_component_visibility']={sea.get_path_name():False}
            for k,value in controls.items():
                U.SystemLibrary.execute_console_command(world,k+' '+value)
                assert U.SystemLibrary.get_console_variable_string_value(k)==value
            p['review_cameras_local_m']={'boundary':q['camera']}
            def tick(delta):
                if state['in_tick']:return
                state['in_tick']=True
                try:
                    elapsed=time.perf_counter()-state['started']
                    if elapsed>45:finish('45 second capture watchdog');return
                    if not state['captured'] and elapsed>1:
                        r['capture']=N.capture_view(p,out,'boundary');state['captured']=True;N.write(out/'result.json',r)
                    elif state['captured']:
                        path=Path(r['capture']['image'])
                        if path.exists() and path.stat().st_size>12:
                            with path.open('rb') as stream:stream.seek(-12,2);tail=stream.read()
                            if tail==b'\x00\x00\x00\x00IEND\xaeB`\x82':r['image_sha256']=N.sha(path);finish()
                except Exception:finish(traceback.format_exc())
                finally:state['in_tick']=False
            state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
            return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
        except Exception:finish(traceback.format_exc());raise
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
