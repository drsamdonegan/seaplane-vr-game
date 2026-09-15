"""Finite balanced geometry-and-plant cost comparison; exact preview restoration."""
from pathlib import Path
import importlib.util,json,os,re,time,traceback,math
import unreal as U
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
spec=importlib.util.spec_from_file_location('_rim_v25_cost_shared',ROOT/'scripts/game/aircraft_fittings_native.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
S,N,O,F=A.S,A.N,A.O,A.F
KEY='_island02_rim_v25_cost'
SOURCE='82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7'

def camera_row(value):
    p,r=value;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])

def main(Ni,mode,run_id):
    assert mode in ('COST_CLOSE','COST_AERIAL','COST_STATUS','COST_CANCEL') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    if mode in ('COST_STATUS','COST_CANCEL'):
        state=getattr(U,KEY,{})
        assert state and state['out'].name==run_id
        if mode=='COST_CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    assert not getattr(U,KEY,{}).get('active') and not getattr(U,'_island02_rim_v25_motion',{}).get('active')
    directory=Path(__file__).parent.parent/'rim-v024';out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;assert not out.exists();out.mkdir()
    trial=getattr(U,'_island02_rim_v24_trial',None);assert trial and trial['pid']==os.getpid()
    assert Ni.sha(directory/'DriftwoodCove_Rim.blend')==SOURCE
    checked=json.loads((out.parent/'aaa03-rim-v25-geometry-check-1/result.json').read_text());assert checked['pid']==os.getpid() and checked['result']=='RIM_APPLIED_UNSAVED' and checked['canopy']['source_sha256']==SOURCE
    world=Ni.clean_world(False);level=U.get_editor_subsystem(U.LevelEditorSubsystem);before=O.observe(U,N);S.compare_world(before,trial['after'],N.C)
    dirty_before=O.dirty_package_names(U);packages=A.packages();assert dirty_before==[Ni.MAP] and packages==trial['packages']
    assert U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==-1
    F.world_file(out/'world-before.json.gz',before)
    terrain=json.loads((ROOT/'artifacts/islands/island_02/massing-v029/runtime-config.json').read_text());export=json.loads((directory/'export-manifest.json').read_text());plants=json.loads((directory/'plant-manifest.json').read_text())
    assert plants['source_sha256']==SOURCE and Ni.sha(directory/'plant-manifest.json')==export['plants_sha256']
    C=Ni.module('new_island_canopy_placement');cp=C.recipe();_,base=C.source(Ni,cp);rollout=Ni.module('place_foliage_rollout');changes={x['id'] for x in plants['changes']}
    mesh_controls=[];plant_controls=[]
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
    for row in export['meshes']:
        found=[a for a in actors if a.get_actor_label()=='Island02_'+row['name']];assert len(found)==1;c=found[0].static_mesh_component
        previous=U.load_asset(terrain['native_directory']+'/'+row['name']);current=U.load_asset('/Game/SeaplaneVR/Islands/Island02/Rim_V24/'+row['native_name']);assert previous and current and c.static_mesh==current
        mesh_controls.append((c,previous,current,list(c.get_materials())))
    for a in C.actors(Ni):
        prototype=a.get_actor_label().removeprefix('Island02_Canopy_');c=rollout.live_hism(a);rows=[x for x in plants['placements'] if x['prototype']==prototype]
        for i,row in enumerate(rows):
            if row['id'] in changes:plant_controls.append((c,i,C.transform(Ni,terrain,base['placements'][row['id']]),C.transform(Ni,terrain,row)))
    assert len(mesh_controls)==2 and len(plant_controls)==30
    boundary=getattr(U,'_island02_rim_v25_boundary',None);assert boundary and boundary['bound'] and boundary['pid']==os.getpid()
    checked_boundary=json.loads((out.parent/'aaa03-rim-v25-bind-1/result.json').read_text());assert checked_boundary['result']=='RIM_BOUNDARY_COMBINED_CHECK_PASS' and checked_boundary['pid']==os.getpid()
    material_controls=[(U.load_object(None,row['component']),U.load_asset(row['previous']),U.load_asset(row['candidate'])) for row in boundary['bindings']]
    assert len(material_controls)==17 and all(c.get_material(2)==current for c,previous,current in material_controls)
    view_name='close' if mode=='COST_CLOSE' else 'aerial'
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']};S.require(all(cvars.values()),'Known reversible measurement CVars')
    defined=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];view={'position':[-67,340,58],'target':[-33,280,36]} if view_name=='close' else defined['whole_island']
    a=Ni.local_world(terrain,view['position']);b=Ni.local_world(terrain,view['target']);dx,dy,dz=b.x-a.x,b.y-a.y,b.z-a.z
    camera=(a,U.Rotator(pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy))),yaw=math.degrees(math.atan2(dy,dx)),roll=0))
    order=['candidate','previous','previous','candidate','candidate','previous']
    r=dict(result='RUNNING',pid=os.getpid(),view=view_name,scope='Two rim mesh references plus30 supported plant translations versus their saved baseline on the same actors. 17 ground material bindings switch with the meshes/poses. Same lighting, held camera and collision roles. Mono D3D11 SM5 editor, not played flight or VR acceptance.',warmup_seconds=4,capture_frames=240,control_order=order,original_camera=camera_row(original),original_game_view=bool(level.editor_get_game_view()),original_cvars=cvars,original_dirty_packages=dirty_before,stages=[],events=[],samples=[],AAA_accepted=False,source_sha256=SOURCE,helper_sha256=Ni.sha(Path(__file__)),original_throttle=throttle,ground_bindings=17,boundary_source_sha256=boundary['source_sha256'])
    state=dict(active=True,out=out,receipt=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)

    def command(text):
        U.SystemLibrary.execute_console_command(world,text);r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started']))

    def binding(name):
        candidate=name=='candidate'
        for c,previous,current,materials in mesh_controls:
            wanted=current if candidate else previous
            if c.static_mesh!=wanted:c.set_static_mesh(wanted)
            for i,mat in enumerate(materials):c.set_material(i,mat)
            S.require(c.static_mesh==wanted and list(c.get_materials())==materials,'Exact mesh/material control')
        for c,index,previous,current in plant_controls:
            S.require(c.update_instance_transform(index,current if candidate else previous,True,True,True),'Exact declared plant control')

        for c,previous,current in material_controls:
            wanted=current if candidate else previous;c.set_material(2,wanted)
            S.require(c.get_material(2)==wanted,'Exact inspected ground material control')
        observed=O.observe(U,N)
        if candidate:
            S.compare_world(observed,before,N.C)
        else:
            # Native source-transform round trips retain the existing numeric
            # contract but can change a quaternion's last binary digit. Validate
            # every numeric pose first, then compare its redundant derived hash.
            controlled_paths={c.get_path_name() for c,index,previous,current in plant_controls}
            normalized=json.loads(json.dumps(observed));verified=[]
            for actor_key,actor in normalized['actors'].items():
                for component_path,component in actor['components'].items():
                    if component_path not in controlled_paths:continue
                    expected=trial['before']['actors'][actor_key]['components'][component_path]
                    actual_rows=component['instance_local_transforms'];expected_rows=expected['instance_local_transforms']
                    N.C.equal(actual_rows,expected_rows,'Full saved pose arrays; existing1e-6 tolerance')
                    S.require(component['instance_transforms_sha256']==N.C.digest(actual_rows),'Observed full pose digest')
                    S.require(expected['instance_transforms_sha256']==N.C.digest(expected_rows),'Saved full pose digest')
                    verified.append(dict(component=component_path,maximum_numeric_error=max(abs(x-y) for a,b in zip(actual_rows,expected_rows) for x,y in zip(a,b)),digest_changed=component['instance_transforms_sha256']!=expected['instance_transforms_sha256']))
                    component['instance_transforms_sha256']=expected['instance_transforms_sha256']
            S.require({x['component'] for x in verified}==controlled_paths,'Every declared component verified')
            S.compare_world(normalized,trial['before'],N.C)
            r.setdefault('previous_pose_verification',[]).append(dict(stage=state['stage'],components=verified,numeric_tolerance=1e-6))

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
            S.require(level.editor_get_game_view()==r['original_game_view'] and perf.get_editor_property('bThrottleCPUWhenNotForeground')==throttle,'Restore editor settings')
            S.compare_world(O.observe(U,N),before,N.C)
            S.require(O.dirty_package_names(U)==dirty_before and A.packages()==packages,'Preserve saved packages and unsaved cliff preview')
            F.world_file(out/'world-after.json.gz',O.observe(U,N))
        except Exception as e:failures.append(str(e))
        r.update(result='RIM_COST_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)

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
