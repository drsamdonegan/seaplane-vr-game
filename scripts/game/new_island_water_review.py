"""Finite waterline camera diagnosis using the existing restorative motion runner."""
from pathlib import Path
import json,math,os,re,traceback,time
ROOT=Path(__file__).resolve().parents[2]

def main(N,mode,run_id):
    if not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Safe run ID required')
    if mode in ('DIAG_SHADOWS','DIAG_REFLECTIONS'):return diagnostic(N,mode,run_id)
    C=N.module('shore_cost_motion');U=N.U
    if mode in ('STATUS','CANCEL'):
        state=getattr(U,C.KEY,{})
        if not state or state['out'].name!=run_id:raise ValueError('Exact water motion task required')
        if mode=='CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    if mode!='MOTION_START':raise ValueError('Declared water motion operation required')
    world=N.clean_world();terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    W=N.module('new_island_water_native');W.verify_optional(N,terrain);N.preserve_home(terrain,True)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    r=dict(pid=os.getpid(),mode='WATER_ARCH_MOTION',result='FAIL',helper_sha256=N.sha(Path(__file__)))
    try:
        assert not getattr(U,C.KEY,{}).get('active'),'Motion runner already active'
        p=json.loads((ROOT/'scripts/game/new_island_water_review.json').read_text());water=W.recipe()
        first=N.local_world(terrain,p['start_local_m']);last=N.local_world(terrain,p['end_local_m']);d=last-first
        rot=[p['pitch_deg'],math.degrees(math.atan2(d.y,d.x)),0]
        views={name:dict(location_cm=N.xyz(pos),rotation_deg=rot) for name,pos in (('pier',first),('boarding',last))}
        material=W.full(water['candidate_material'])
        spec=dict(views=views,orders={},corrected_material=material,previous_material=material)
        before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
        r['review_recipe']=p;r['water_recipe_sha256']=N.sha(W.CONFIG)
        return C.start('START_MOTION',run_id,out,r,spec,world,U.get_editor_subsystem(U.LevelEditorSubsystem),
                       [U.load_object(None,water['component'])],before,C.A.packages())
    except Exception:
        r.update(error=traceback.format_exc());N.write(out/'result.json',r);raise

def diagnostic(N,mode,run_id):
    U=N.U;world=N.clean_world();key='_island02_water_diagnostic'
    if getattr(U,key,{}).get('active'):raise RuntimeError('Diagnostic still active')
    W=N.module('new_island_water_native');p=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    W.verify_optional(N,p);preserved,_=N.preserve_home(p,True)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    original=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    name='r.ShadowQuality' if mode=='DIAG_SHADOWS' else 'r.ReflectionEnvironment'
    value=U.SystemLibrary.get_console_variable_string_value(name)
    if not value:raise RuntimeError('Known reversible CVar required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    record=dict(result='RUNNING',mode=mode,pid=os.getpid(),original_cvar={name:value},
                scope='Temporary renderer isolation at the arch camera; no final scene change',preservation=preserved)
    state=dict(active=True,started=time.perf_counter(),handle=None,in_tick=False);setattr(U,key,state)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            U.SystemLibrary.execute_console_command(world,name+' '+value)
            if U.SystemLibrary.get_console_variable_string_value(name)!=value:raise RuntimeError('CVar restore differs')
            editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game)
            N.clean_world();W.verify_optional(N,p)
        except Exception:failures.append(traceback.format_exc())
        record.update(result='DIAGNOSTIC_CAPTURE_RESTORED' if not error and not failures else 'FAIL',error=error,
                      restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out/'result.json',record)
    try:
        U.SystemLibrary.execute_console_command(world,name+' 0')
        if U.SystemLibrary.get_console_variable_int_value(name)!=0:raise RuntimeError('Diagnostic CVar readback differs')
        views=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
        p['review_cameras_local_m']=views
        capture=N.capture_view(p,out,'arch_passage');record['capture']=capture
        path=Path(capture['image'])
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
        return json.dumps(dict(result='RUNNING',image=str(path),receipt=str(out/'result.json')))
    except Exception:
        finish(traceback.format_exc());raise
