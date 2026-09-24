"""Finite paired mono GPU measurements of the reviewed source8 wall, restoring its preview."""
from pathlib import Path
import importlib.util, json, os, re, time, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pier_cost_binding',ROOT/'scripts/game/cliff_material_finish.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
KEY='_seaplane_cliff_material_cost'


def camera_row(value):
    p,r=value;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])


def main(view_name,run_id,p,baseline,out,verifier=None,binding_callback=None):
    caustics=p.get('cost_subject')=='shallow_caustics'
    water=p.get('cost_subject')=='shallow_water'
    benthos=p.get('cost_subject')=='shallow_benthos'
    submerged=p.get('cost_subject')=='submerged_limestone'
    marine=p.get('cost_subject')=='submerged_benthos_material'
    bed=p.get('cost_subject')=='submerged_bed'
    pattern=('upper-ridge[0-9]+-cost-' if p.get('cost_subject')=='upper_ridge' else 'pier-weather[0-9]+-cost-' if p.get('cost_subject')=='pier_weather' else 'caustics[0-9]+-cost-' if caustics else 'bed[0-9]+-cost-' if bed else 'submerged-benthos[0-9]+-cost-' if marine else 'submerged-rock[0-9]+-cost-' if submerged else 'benthos[0-9]+-cost-' if benthos else 'shallow[0-9]+-cost-' if water else 'cliff-material(?:[35679]|11|13|14|15)-cost-')+view_name+'-[0-9]+'
    S.require(view_name in ['beach','close'] and re.fullmatch(pattern,run_id),'Bounded held-view material cost')
    S.require(not getattr(U,KEY,{}).get('active'),'Previous cliff timing is active')
    pins=S.read(ROOT/p['baseline']/'result.json')['packages'];S.require(p['stage']=='PREVIEW','Measure the unsaved cliff preview')
    world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
    before=(verifier or B.verify)(p,baseline);dirty_before=O.dirty_package_names(U);packages=A.packages()
    S.require(dirty_before==[S.MAP] and all(packages.get(k)==v for k,v in pins.items()),'Only the cliff preview may be dirty')
    F.world_file(out/'world-before.json.gz',before)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']};S.require(all(cvars.values()),'Known reversible measurement CVars')
    view=next(v for v in S.read(ROOT/p.get('cost_view_manifest','gates/cliff-natural/structural-final-views.json'))['views'] if v['name']==(p.get('cost_close_view','cliff-close') if view_name=='close' else view_name))['arguments']['captureTransform']
    pos,rot=view['location'],view['rotation'];camera=(U.Vector(pos['x'],pos['y'],pos['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']))
    order=['candidate','previous','previous','candidate','candidate','previous']
    r=dict(result='RUNNING',pid=os.getpid(),view=view_name,scope='Previous cliff material versus the candidate limestone material; geometry and collision unchanged. All other world state and held camera identical. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.',warmup_seconds=4,capture_frames=240,control_order=order,original_camera=camera_row(original),original_game_view=bool(level.editor_get_game_view()),original_cvars=cvars,stages=[],events=[],samples=[],AAA_accepted=False)
    state=dict(active=True,out=out,receipt=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)
    if water:r['scope']='Original water versus reviewed shallow-water colour and opacity; existing waves, geometry and physics unchanged. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    if caustics:r['scope']='Submerged sunlight caustic function versus original sunlight. Sun intensity/direction, materials, instances, geometry and water unchanged. Three balanced mono editor comparisons; not headset acceptance.'
    if benthos:r['scope']='New submerged instanced decoration visible versus hidden; all other world and shader state unchanged. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    if submerged:r['scope']='Selected dry limestone versus the same material with underwater wetting and irradiance loss; geometry, water and all other scene state unchanged. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    if marine:r['scope']='Existing marine-detail materials versus their revised wetting and depth response. Instances, geometry, water and all other scene state unchanged. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    if bed:r['scope']='Existing coastal ground versus submerged mineral material layer. Water, geometry, collision and all other world state unchanged. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    if p.get('cost_scope'):r['scope']=p['cost_scope']
    if p.get('cost_cvar'):
        S.require(p['cost_cvar']=={'name':'r.Shadow.MaxCSMResolution','candidate':4096,'previous':2048},'Declared shadow-resolution comparison')
        r['scope']='Three balanced 4096 versus 2048 dynamic cascaded shadow-map pairs. Camera, material bindings, lighting direction, geometry and collision held unchanged. Mono editor, not headset acceptance.'
    if p.get('cost_motion'):
        S.require(p['cost_motion']=={'translation_cm':[200,0,0],'yaw_delta':10},'Finite matching moving-camera comparison')
        r['motion']=p['cost_motion'];r['scope']+=' Each 240-frame sample follows the same 2m translation and10-degree turn; the starting camera is restored during warmup.'

    def command(text):
        U.SystemLibrary.execute_console_command(world,text);r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started']))

    def binding(name):
        if binding_callback:return binding_callback(name)
        if p.get('cost_cvar'):
            cfg=p['cost_cvar'];command(cfg['name']+' '+str(cfg[name]));S.require(U.SystemLibrary.get_console_variable_int_value(cfg['name'])==cfg[name],'Apply exact shadow resolution');return
        for c,item in zip(B.targets(p),p['targets']):
            material=U.load_asset(B.candidate(p,item))
            c.modify()
            if name=='candidate':
                for i in range(c.get_num_materials()):c.set_material(i,material)
            else:c.set_editor_property('override_materials',[U.load_asset(v) if v else None for v in item['overrides']])

    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:command('CsvProfile STOP');state['csv']=False
            binding('candidate')
        except Exception as e:failures.append(str(e))
        for name,value in cvars.items():
            try:command(name+' '+value);S.require(U.SystemLibrary.get_console_variable_string_value(name)==value,'Restore CVar '+name)
            except Exception as e:failures.append(str(e))
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(r['original_game_view'])
            N.C.equal(camera_row(editor.get_level_viewport_camera_info()),r['original_camera'],'Restore camera')
            S.compare_world(O.observe(U,N),before,N.C)
            S.require(O.dirty_package_names(U)==dirty_before and A.packages()==packages,'Preserve saved packages and unsaved cliff preview')
            F.world_file(out/'world-after.json.gz',O.observe(U,N))
        except Exception as e:failures.append(str(e))
        r.update(result='CLIFF_MATERIAL_COST_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)

    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():command(name+' '+value)
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                now=time.perf_counter()-state['started']
                if now>120:finish('120 second watchdog');return
                complete=False
                if state['csv']:
                    file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                    if file.exists() and file.stat().st_size:
                        try:
                            with file.open('rb') as stream:stream.seek(max(0,file.stat().st_size-65536));lines=stream.read().splitlines()
                            complete=bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                        except PermissionError:pass
                if state['stage']<0 or complete:
                    state['csv']=False;state['stage']+=1
                    if state['stage']==len(order):finish();return
                    state['stage_started']=now;name=order[state['stage']];binding(name);filename=run_id+'-'+str(state['stage'])+'.csv';state['filename']=filename
                    S.require(not (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists(),'Fresh CSV filename');command('CsvProfile STARTFILE='+filename)
                    r['stages'].append(dict(stage=state['stage'],material=name,file=filename,seconds=now))
                if not state['csv'] and now-state['last_tick']>.5:state['stage_started']=now
                state['last_tick']=now
                if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True;state['capture_start_frame']=U.SystemLibrary.get_frame_count()
                active_camera=camera
                if p.get('cost_motion') and state['csv']:
                    t=max(0,min(1,(U.SystemLibrary.get_frame_count()-state['capture_start_frame'])/239));motion=p['cost_motion'];offset=motion['translation_cm'];start,rotation=camera
                    active_camera=(U.Vector(start.x+offset[0]*t,start.y+offset[1]*t,start.z+offset[2]*t),U.Rotator(pitch=rotation.pitch,yaw=rotation.yaw+motion['yaw_delta']*t,roll=rotation.roll))
                editor.set_level_viewport_camera_info(*active_camera);level.editor_invalidate_viewports();N.C.equal(camera_row(editor.get_level_viewport_camera_info()),camera_row(active_camera),'Declared comparison camera')
                r['samples'].append(dict(seconds=now,delta_seconds=delta,stage=state['stage'],engine_frame=U.SystemLibrary.get_frame_count(),camera=camera_row(active_camera)))
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);F.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
