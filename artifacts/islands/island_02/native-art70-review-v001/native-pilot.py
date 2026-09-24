"""Bounded motion and separate CSV timing on the unchanged saved art70 world."""
from pathlib import Path
import json,gzip,time,os,math,traceback
H=Path(__file__).parent
KEY='_island02_art70_runtime_review'
def camera_row(camera):
    p,r=camera;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])
def main(N,mode,run_id):
    U=N.U
    if mode in ('STATUS','CANCEL'):
        s=getattr(U,KEY,None);assert s and s['out'].name==run_id,'Exact runtime review id required'
        if mode=='CANCEL' and s['active']:s['finish']('Explicit cancellation')
        return json.dumps(dict(result=s['r']['result'],active=s['active'],pid=os.getpid(),receipt=str(s['out']/'result.json')))
    assert not getattr(U,KEY,{}).get('active'),'Runtime review is active'
    p=json.loads((H/'config.json').read_text());source=H.with_name('cliff-cage-v070');manifest=json.loads((source/'study-manifest.json').read_text());assert p['map']==manifest['map'] and p['map_sha256']==manifest['map_sha256'];content=N.ROOT/'unreal/SeaplaneVR/Content';assert N.sha(content/(p['map'][6:]+'.umap'))==p['map_sha256']
    retained=getattr(U,'_island02_art70_review',None);assert retained and retained['pid']==os.getpid(),'Open saved study through its inspected entry point'
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);world=editor.get_editor_world();assert world.get_outermost().get_path_name()==p['map'] and not level.is_in_play_in_editor()
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V)
    def clean():assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    clean();before=observe();V.C.equal(before,retained['after'],'Exact saved art70 world');assert N.packages()==retained['packages']
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());N.write(out/'config.json',p)
    names=['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS','r.ForwardShading','r.MSAACount','r.AntiAliasingMethod','foliage.ForceLOD','r.Streaming.PoolSize','r.EyeAdaptationQuality','r.ShadowQuality']
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in names};assert all(cvars.values());assert cvars['foliage.ForceLOD']=='-1';original=editor.get_level_viewport_camera_info();game=bool(level.editor_get_game_view());perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    r=dict(result='INSPECTED' if mode=='INSPECT' else 'RUNNING',mode=mode,pid=os.getpid(),map=p['map'],map_sha256=p['map_sha256'],scope=p['scope'],original_camera=camera_row(original),original_cvars=cvars,original_game_view=game,original_throttle=throttle,actor_count=len(before['actors']),packages=len(retained['packages']),events=[],stages=[],samples=[],captures=[],source_unchanged=True,whole_goal_accepted=False)
    if mode=='INSPECT':
        r['screenshot_doc']=U.AutomationLibrary.take_high_res_screenshot.__doc__;N.write(out/'result.json',r);return json.dumps(r)
    assert mode in ('COST','MOTION_TAXI','MOTION_ORBIT','MOTION_TAXI_STREAM','MOTION_ORBIT_STREAM');motion=mode!='COST';stream=mode.endswith('_STREAM');(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    terrain=json.loads((source.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((source.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides'])
    def pose(position,target=None,pitch=None):
        pos=N.local_world(terrain,position)
        if target is not None:
            d=N.local_world(terrain,target)-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        else:rot=U.Rotator(pitch=pitch,yaw=terrain['world_transform']['yaw_deg']+90,roll=0)
        return pos,rot
    s=dict(active=True,r=r,out=out,started=time.perf_counter(),handle=None,in_tick=False,stage=-1,stage_started=0,last_tick=0,csv=False,filename=None,pending=None,last_capture=-1);setattr(U,KEY,s)
    def command(cmd):U.SystemLibrary.execute_console_command(world,cmd);r['events'].append(dict(command=cmd,seconds=time.perf_counter()-s['started'],engine_frame=U.SystemLibrary.get_frame_count()))
    def finish(error=None):
        if not s['active']:return
        s['active']=False
        if s['handle'] is not None:U.unregister_slate_post_tick_callback(s['handle'])
        failures=[]
        try:
            if s['csv']:command('CsvProfile STOP');s['csv']=False
            for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']:
                command(name+' '+cvars[name]);assert U.SystemLibrary.get_console_variable_string_value(name)==cvars[name]
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game);V.C.equal(camera_row(editor.get_level_viewport_camera_info()),r['original_camera'],'Camera restored');assert level.editor_get_game_view()==game and perf.get_editor_property('bThrottleCPUWhenNotForeground')==throttle
            V.C.equal(observe(),before,'Entire saved art70 scene preserved');clean();assert N.packages()==retained['packages'];(out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()))
        except Exception:failures.append(traceback.format_exc())
        r.update(result='ART70_RUNTIME_REVIEW_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-s['started'],captures_completed=sum(x.get('complete_seconds') is not None for x in r['captures']));N.write(out/'result.json',r)
    s['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():command(name+' '+value);assert U.SystemLibrary.get_console_variable_string_value(name)==value
        def tick(delta):
            if s['in_tick']:return
            s['in_tick']=True
            try:
                now=time.perf_counter()-s['started']
                if now>(60 if motion else p['cost_watchdog_seconds']):finish('Finite review watchdog');return
                if motion:
                    end=p['motion_warmup_seconds']+p['motion_travel_seconds']+p['motion_end_hold_seconds'];fraction=max(0,min(1,(now-p['motion_warmup_seconds'])/p['motion_travel_seconds']))
                    if mode.startswith('MOTION_TAXI'):camera=pose([a+(b-a)*fraction for a,b in zip(p['taxi_start_local_m'],p['taxi_end_local_m'])],pitch=p['taxi_pitch_deg'])
                    else:
                        angle=math.radians(p['orbit_start_deg']+360*fraction);c=p['orbit_center_local_m'];camera=pose([c[0]+p['orbit_radius_m']*math.cos(angle),c[1]+p['orbit_radius_m']*math.sin(angle),p['orbit_height_m']],c)
                    editor.set_level_viewport_camera_info(*camera);level.editor_invalidate_viewports()
                    if s['pending'] is not None:
                        file=out/r['captures'][s['pending']]['file']
                        if file.exists():
                            with file.open('rb') as f:f.seek(-12,2);tail=f.read()
                            if tail==b'\x00\x00\x00\x00IEND\xaeB`\x82':r['captures'][s['pending']]['complete_seconds']=now;s['pending']=None
                    if now>=end and s['pending'] is None:finish();return
                    if not stream and now>=p['motion_warmup_seconds'] and now<end and s['pending'] is None and now-s['last_capture']>=p['motion_capture_interval_seconds']:
                        i=len(r['captures']);file=f'frame-{i:04d}.png';r['captures'].append(dict(file=file,request_seconds=now,request_engine_frame=U.SystemLibrary.get_frame_count(),requested_camera=camera_row(camera),fraction=fraction));s['pending']=i;s['last_capture']=now;U.AutomationLibrary.take_high_res_screenshot(*p['motion_dimensions'],str(out/file))
                else:
                    complete=False
                    if s['csv']:
                        file=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/s['filename']
                        if file.exists() and file.stat().st_size:
                            try:
                                with file.open('rb') as f:f.seek(max(0,file.stat().st_size-65536));lines=f.read().splitlines()
                                complete=bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                            except PermissionError:pass
                    if s['stage']<0 or complete:
                        s['csv']=False;s['stage']+=1
                        if s['stage']==len(p['cost_views']):finish();return
                        s['stage_started']=now;s['filename']=run_id+'-'+str(s['stage'])+'.csv';assert not (N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/s['filename']).exists();command('CsvProfile STARTFILE='+s['filename']);r['stages'].append(dict(stage=s['stage'],view=p['cost_views'][s['stage']],file=s['filename'],start_seconds=now))
                    if not s['csv'] and now-s['last_tick']>.5:s['stage_started']=now
                    if not s['csv'] and now-s['stage_started']>=p['warmup_seconds']:command('CsvProfile FRAMES='+str(p['capture_frames']));s['csv']=True
                    view=views[p['cost_views'][s['stage']]];camera=pose(view['position'],view['target']);editor.set_level_viewport_camera_info(*camera);level.editor_invalidate_viewports()
                s['last_tick']=now;r['samples'].append(dict(seconds=now,delta_seconds=delta,engine_frame=U.SystemLibrary.get_frame_count(),stage=s['stage'],camera=camera_row(editor.get_level_viewport_camera_info())))
                if len(r['samples'])%120==0:N.write(out/'progress.json',dict(active=True,pid=os.getpid(),seconds=now,stage=s['stage'],captures=len(r['captures']),samples=len(r['samples'])))
            except Exception:finish(traceback.format_exc())
            finally:s['in_tick']=False
        s['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],pid=os.getpid(),active=s['active'],receipt=str(out/'result.json')))
