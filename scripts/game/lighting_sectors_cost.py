"""Finite sector geometry A/B timing with native CSV completion and automatic restoration."""
from pathlib import Path
import gzip,importlib.util,json,time,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_lighting_sectors_cost_shared',ROOT/'scripts/game/aircraft_fittings_native.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
S,N,O,F=A.S,A.N,A.O,A.F
KEY='_seaplane_lighting_sectors_cost'

def main(mode,run_id):
    state=getattr(U,KEY,{})
    S.require(mode=='STATUS' and state and state['out'].name==run_id,'Exact beach_detail cost task required')
    return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))

def camera_row(value):
    p,r=value;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])

def start(run_id,out,r,world,level,original_actor,meshes,before,packages,view_name,original_triangles=75451,mesh_source_actors=None,candidate_description='original-surface LOD0 lighting sectors',scanned_collision=False):
    S.require(not getattr(U,KEY,{}).get('active'),'Previous cost still active')
    dirty_before=O.dirty_package_names(U)
    actors=U.get_editor_subsystem(U.EditorActorSubsystem)
    mesh_source_actors=mesh_source_actors or [original_actor]*len(meshes)
    S.require(len(mesh_source_actors)==len(meshes),'One original actor for each derivative')
    original_actors={a.get_path_name():a for a in mesh_source_actors}
    old_components=[a.get_component_by_class(U.StaticMeshComponent) for a in original_actors.values()]
    if scanned_collision:
        S.require({c.static_mesh.get_name() for c in old_components}=={'SM_ScannedLagoon_01','SM_ScannedLagoon_02','SM_ScannedLagoon_03'},'Only the three inspected scanned cliffs')
        S.require(all(c.get_editor_property('visible') and str(c.get_collision_profile_name())=='BlockAll' and c.get_collision_enabled()==U.CollisionEnabled.QUERY_AND_PHYSICS for c in old_components),'Preserve inspected scan physics')
    else:S.require(all(c.get_editor_property('visible') and str(c.get_collision_profile_name())=='NoCollision' for c in old_components),'Expected original render-only actors')
    clones=[]
    for mesh,source_actor in zip(meshes,mesh_source_actors):
        actor=actors.duplicate_actor(source_actor,world,U.Vector(0,0,0));S.require(actor is not None,'Duplicate exact original render settings')
        actor.set_actor_label('TEMP_LightingCost_'+mesh.get_name());component=actor.get_component_by_class(U.StaticMeshComponent)
        if scanned_collision:component.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        S.require(component.set_static_mesh(mesh),'Diagnostic sector binding');component.set_visibility(False,False);clones.append((actor,component))
    S.require(sum(m.get_num_triangles(0) for m in meshes)==original_triangles,'Exact retained surface count')
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info();S.require(original,'Viewport required')
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']};S.require(all(cvars.values()),'Known reversible CVars required')
    view=next(v for v in S.read(ROOT/'gates/beach-detail/views.json')['views'] if v['name']==view_name)['arguments']['captureTransform'];pos,rot=view['location'],view['rotation'];camera=(U.Vector(pos['x'],pos['y'],pos['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']))
    order=['candidate','previous','previous','candidate','candidate','previous']
    r.update(result='RUNNING',view=view_name,scope=f'Original automatic-LOD mesh versus {len(meshes)} {candidate_description} retaining {original_triangles} LOD0 triangles, mono RTX3070 D3D11 SM5 editor. No stereo/native90 claim.',warmup_seconds=4,capture_frames=240,control_order=order,original_camera=camera_row(original),original_game_view=bool(level.editor_get_game_view()),original_throttle=throttle,original_cvars=cvars,stages=[],events=[],samples=[],bindings=[dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name()) for actor,c in clones])
    state=dict(active=True,out=out,receipt=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)
    def command(text):
        U.SystemLibrary.execute_console_command(world,text);r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started']))
    def binding(name):
        for old in old_components:old.set_visibility(name=='previous',False)
        for actor,c in clones:c.set_visibility(name=='candidate',False)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:command('CsvProfile STOP');state['csv']=False
            binding('previous')
            for actor,c in clones:S.require(actors.destroy_actor(actor),'Remove temporary sector actor')
        except Exception as e:failures.append(str(e))
        for name,value in cvars.items():
            try:command(name+' '+value);S.require(U.SystemLibrary.get_console_variable_string_value(name)==value,'CVar restore '+name)
            except Exception as e:failures.append(str(e))
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(r['original_game_view']);N.C.equal(camera_row(editor.get_level_viewport_camera_info()),r['original_camera'],'Camera restoration')
            S.require(level.load_level(S.MAP),'Restore clean saved production map after temporary actor test')
            after=O.observe(U,N);S.compare_world(after,before,N.C);F.world_file(out/'world-after.json.gz',after)
            S.require(O.dirty_package_names(U)==dirty_before and A.packages()==packages,'Native bytes/clean state changed')
        except Exception as e:failures.append(str(e))
        r.update(result='LIGHTING_SECTORS_COST_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)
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
                    S.require(not (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists(),'Fresh CSV filename required');command('CsvProfile STARTFILE='+filename)
                    r['stages'].append(dict(stage=state['stage'],material=name,file=filename,seconds=now))
                if not state['csv'] and now-state['last_tick']>.5:state['stage_started']=now
                state['last_tick']=now
                if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True
                editor.set_level_viewport_camera_info(*camera);level.editor_invalidate_viewports();N.C.equal(camera_row(editor.get_level_viewport_camera_info()),camera_row(camera),'Held cost camera')
                r['samples'].append(dict(seconds=now,delta_seconds=delta,stage=state['stage'],engine_frame=U.SystemLibrary.get_frame_count()))
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);F.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
