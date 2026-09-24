"""One reversible current-geometry control; never save the hidden sea."""
from pathlib import Path
import time,json,traceback,os
H=Path(__file__).parent
def start(N,s,out,run_id,observe,mode):
    U=N.U;editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);original=editor.get_level_viewport_camera_info();old_game=level.editor_get_game_view();sea=U.find_object(None,s['water_component']);assert sea;visible=sea.get_editor_property('visible');assert visible
    unlit=mode=='UNLIT_NO_WATER';no_caustic=mode=='NO_CAUSTICS';old_caustic=U.SystemLibrary.get_console_variable_int_value('r.LightFunctionQuality')
    assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
    state=dict(active=True,run_id=run_id,handle=None,in_tick=False,started=time.perf_counter());r=dict(result='RUNNING',pid=os.getpid(),mode=mode,scope='Temporary water visibility, unlit or light-function-quality control according to mode. Restores visibility, viewport and caustic quality. No saved changes or final art acceptance.');state['record']=r;s['diagnostic']=state
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
        failures=[]
        try:
            sea.set_visibility(visible,False);U.SystemLibrary.execute_console_command(editor.get_editor_world(),'r.LightFunctionQuality '+str(old_caustic));assert U.SystemLibrary.get_console_variable_int_value('r.LightFunctionQuality')==old_caustic;U.AutomationLibrary.set_editor_active_viewport_view_mode(U.ViewModeIndex.VMI_LIT);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(old_game);N.module('make_navigation_scene').C.equal(observe(),s['after'],'Exact world restored after no-water diagnosis');assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT;assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        except Exception:failures.append(traceback.format_exc())
        r.update(result='LAGOON_WATER1_DIAGNOSTIC_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);N.write(out/'result.json',r)
    try:
        if not no_caustic:sea.set_visibility(False,False)
        if no_caustic:U.SystemLibrary.execute_console_command(editor.get_editor_world(),'r.LightFunctionQuality 0');assert U.SystemLibrary.get_console_variable_int_value('r.LightFunctionQuality')==0
        r['light_function_quality']=U.SystemLibrary.get_console_variable_int_value('r.LightFunctionQuality')
        if unlit:U.AutomationLibrary.set_editor_active_viewport_view_mode(U.ViewModeIndex.VMI_UNLIT);assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_UNLIT
        r['viewport_mode']=str(U.AutomationLibrary.get_editor_active_viewport_view_mode());p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);p['review_cameras_local_m']=views;r['capture']=N.capture_view(p,out,'arch_passage');path=Path(r['capture']['image'])
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                if time.perf_counter()-state['started']>50:finish('50-second watchdog');return
                if path.exists() and path.stat().st_size>12:
                    with path.open('rb') as f:f.seek(-12,2);tail=f.read()
                    if tail==b'\x00\x00\x00\x00IEND\xaeB`\x82':r['image_sha256']=N.sha(path);finish()
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
    except Exception:finish(traceback.format_exc());raise
