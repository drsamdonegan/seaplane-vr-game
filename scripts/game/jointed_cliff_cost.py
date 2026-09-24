"""Finite paired mono GPU measurements of the reviewed source8 wall, restoring its preview."""
from pathlib import Path
import importlib.util, json, os, re, time, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pier_cost_binding',ROOT/'scripts/game/continuous_cliff_native.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
KEY='_seaplane_jointed_cliff_cost'


def camera_row(value):
    p,r=value;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])


def main(view_name,run_id,p,baseline,out):
    S.require(view_name in ['beach','close'] and re.fullmatch('jointed'+str(B.REV)+'-cost-'+view_name+'-[0-9]+',run_id),'Bounded held-view cliff cost')
    S.require(not getattr(U,KEY,{}).get('active'),'Previous pier timing is active')
    pins=S.read(ROOT/p['protected_receipt'])['packages'];S.require(p['stage']=='PREVIEW','Measure the unsaved cliff preview')
    world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
    before=B.verify(p,baseline);dirty_before=O.dirty_package_names(U);packages=A.packages()
    S.require(dirty_before==[S.MAP] and all(packages.get(k)==v for k,v in pins.items()),'Only the cliff preview may be dirty')
    F.world_file(out/'world-before.json.gz',before)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']};S.require(all(cvars.values()),'Known reversible measurement CVars')
    view=next(v for v in S.read(ROOT/('gates/cliff-continuous/review7-extended-views.json' if view_name=='close' else 'scripts/game/lagoon_compact_views.json'))['views'] if v['name']==('face-close' if view_name=='close' else view_name))['arguments']['captureTransform']
    if p.get('cost_view_manifest'):
        view=next(v for v in S.read(ROOT/p['cost_view_manifest'])['views'] if v['name']==p['cost_view_names'][view_name])['arguments']['captureTransform']
    pos,rot=view['location'],view['rotation'];camera=(U.Vector(pos['x'],pos['y'],pos['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']))
    order=['candidate','previous','previous','candidate','candidate','previous']
    r=dict(result='RUNNING',pid=os.getpid(),view=view_name,scope='Added continuous face visible versus hidden; original wall and all gameplay state remain unchanged. All other world state and held camera identical. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.',warmup_seconds=4,capture_frames=240,control_order=order,original_camera=camera_row(original),original_game_view=bool(level.editor_get_game_view()),original_cvars=cvars,stages=[],events=[],samples=[],AAA_accepted=False)
    if p.get('replacement_actor'):
        r['scope']='Native replacement'+str(B.REV)+' versus the baseline mesh on the same actor; identical material, lighting, camera and collision roles. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
        if p.get('material_slots'):r['scope']+=' Candidate uses depth-based material sections with the zero-weight dry sediment graph omitted; baseline material overrides are restored for each control.'
    elif p.get('parts'):
        r['scope']='Four connected cliff render meshes and plateau surface material versus their saved baseline bindings on the same actors. Identical lighting, camera, candidate tree placements and collision roles. Mono editor comparison, not PSVR2 acceptance.'
    elif p.get('replace_original_sectors'):
        r['scope']='Complete cliff replacement versus original '+str(len(B.IDS))+' render sectors; same held camera, material, lighting, collision bindings and all other scene state. Mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.'
    state=dict(active=True,out=out,receipt=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)

    def command(text):
        U.SystemLibrary.execute_console_command(world,text);r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started']))

    def binding(name):
        candidate=name=='candidate'
        if p.get('parts'):
            C=B.module('_connected_cost_binding','connected_cliff_native.py')
            for part in p['parts']:
                c=C.component(B,part['renderer']);previous=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']
                c.set_static_mesh(U.load_asset(C.asset(p,part) if candidate else previous))
                if part.get('preview_material'):
                    if candidate:
                        for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(part['preview_material']))
                    else:c.set_editor_property('override_materials',[U.load_asset(m) if m else None for m in baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['override_materials']])
            for binding in p.get('additional_material_bindings',[]):
                c=C.component(B,binding['renderer'])
                if candidate:
                    for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(binding['material']))
                else:c.set_editor_property('override_materials',[U.load_asset(m) if m else None for m in baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['override_materials']])
            return
        for a in B.owned():
            c=a.static_mesh_component
            if p.get('replacement_actor'):
                previous=baseline['actors'][a.get_path_name()]['components'][c.get_path_name()]['mesh']
                c.set_static_mesh(U.load_asset(B.PATH if candidate else previous))
                if p.get('material_slots'):
                    c.set_editor_property('override_materials',[] if candidate else [U.load_asset(m) if m else None for m in baseline['actors'][a.get_path_name()]['components'][c.get_path_name()]['override_materials']])
            else:B.B.visibility(c,candidate)
        if p.get('replace_original_sectors'):
            for c in B.originals():
                if candidate:B.B.visibility(c,False)
                else:
                    old=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
                    c.set_visibility(old['visible']);c.set_hidden_in_game(old['hidden_in_game']);c.set_cast_shadow(old['cast_shadow']);c.set_editor_property('render_in_main_pass',old['render_in_main_pass'])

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
        r.update(result='JOINTED_CLIFF_COST_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)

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
                if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True
                editor.set_level_viewport_camera_info(*camera);level.editor_invalidate_viewports();N.C.equal(camera_row(editor.get_level_viewport_camera_info()),camera_row(camera),'Held camera')
                r['samples'].append(dict(seconds=now,delta_seconds=delta,stage=state['stage'],engine_frame=U.SystemLibrary.get_frame_count()))
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);F.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
