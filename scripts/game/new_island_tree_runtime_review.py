"""Finite full-scene crown motion and mesh/material A/B cost; restores all state."""
from pathlib import Path
import gzip
import copy
import json
import math
import os
import time
import traceback

KEY = '_island02_tree_runtime_review'


def main(N, T, mode, run_id, cfg):
    U = N.U
    if mode.startswith('FAILED_'):
        return N.module('new_island_tree_failed_review').main(N,T,mode[7:],run_id,cfg)
    if mode == 'RELOAD':
        return N.module('new_island_tree_runtime_reload').main(N,T,run_id,cfg)
    if mode in ('STATUS', 'CANCEL'):
        state = getattr(U, KEY, {})
        if not state or state['out'].name != run_id:
            raise RuntimeError('Exact current runtime review required')
        if mode == 'CANCEL' and state['active']:
            state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'], result=state['result']['result'],
                              receipt=str(state['out']/'result.json')))
    p = T.read(N.ROOT/cfg['runtime_review_config'])
    if not p.get('bounds_refresh_required'):raise RuntimeError('Use a bounds-qualified runtime recipe; historical mesh-only trials are retired')
    H=N.module('new_island_hism_review')
    if mode not in p['runs'] or p['runs'][mode] != run_id:
        raise ValueError('Declared finite runtime review required')
    if getattr(U, KEY, {}).get('active') or getattr(U, T.KEY, {}).get('active'):
        raise RuntimeError('A tree review is already running')
    inspected = T.read(T.OUTPUT/p['inspection_run']/'result.json')
    if inspected['pid'] != os.getpid() or inspected['result'] != 'TREE_INSPECT_PASS':
        raise RuntimeError('Same-editor tree inspection required')
    if T.read(T.OUTPUT/cfg['verification_run']/'host-verification.json')['result'] != 'TREE_SOURCE_NATIVE_PASS':
        raise RuntimeError('Full source/native geometry qualification required')
    for name, digest in p['prototype_packages'].items():
        if N.sha(T.package_file(cfg['native_directory']+'/'+name.removesuffix('.uasset'))) != digest:
            raise RuntimeError('Qualified prototype bytes changed: '+name)
    world = N.clean_world()
    terrain = T.read(N.ROOT/p['terrain_config'])
    preservation, before = N.preserve_home(terrain, True)
    packages = N.packages()
    if N.sha(T.package_file(N.MAP).with_suffix('.umap')) != cfg['expected_map_sha256']:
        raise RuntimeError('Saved production map changed')
    neighbours = []
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if 'island_02:canopy_v2' in [str(t) for t in actor.tags]:
            for component in actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
                if not component.get_editor_property('visible') or component.get_editor_property('hidden_in_game'):
                    raise RuntimeError('Full original population must remain visible')
                neighbours.append(component)
    if len(neighbours) != 21 or sum(c.get_instance_count() for c in neighbours) != 822:
        raise RuntimeError('Full 822-plant population required')
    targets = []
    baseline=cfg.get('runtime_baseline')
    if baseline:
        for path,digest in baseline['packages'].items():
            if N.sha(N.ROOT/path)!=digest:raise RuntimeError('Pinned original baseline asset differs: '+path)
    for actor, component, variant in T.groups(N, cfg):
        replacement = U.load_asset(cfg['native_directory']+'/'+variant['name'])
        if not isinstance(replacement, U.StaticMesh):
            raise RuntimeError('Saved prototype mesh required')
        targets.append(dict(component=component, mesh=component.static_mesh,prototype=variant['replaces'],
            cast_shadow=component.get_editor_property('cast_shadow'),
            overrides=list(component.get_editor_property('override_materials')), replacement=replacement,
            native_poses=[component.get_instance_transform(i, True) for i in range(component.get_instance_count())],
            baseline=U.load_asset(baseline['mesh']) if baseline else component.static_mesh,
            baseline_overrides=[U.load_asset(path) if path else None for path in baseline['overrides']] if baseline else list(component.get_editor_property('override_materials')),
            poses=[N.pose(component.get_instance_transform(i, True)) for i in range(component.get_instance_count())]))
    initial_bounds=[H.check(N,t['component'],t['native_poses']) for t in targets]
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    original = editor.get_level_viewport_camera_info()
    game = level.editor_get_game_view()
    perf = U.get_default_object(U.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings'))
    throttle = perf.get_editor_property('bThrottleCPUWhenNotForeground')
    names = ['r.GPUCsvStatsEnabled', 'r.ScreenPercentage', 'r.VSyncEditor', 't.MaxFPS', 'foliage.ForceLOD']
    if mode=='VIEWS' and any('lighting' in row for row in p['view_order']):names.append('ShowFlag.Lighting')
    cvars = {name:U.SystemLibrary.get_console_variable_string_value(name) for name in names}
    if not all(cvars.values()) or U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD') != -1:
        raise RuntimeError('Known renderer state and automatic foliage LOD required')
    first = targets[0]['poses'][0]['location_cm']
    ox, oy, oz = terrain['world_transform']['location_cm']
    angle = math.radians(terrain['world_transform']['yaw_deg'])
    x = ((first[0]-ox)*math.cos(angle)+(first[1]-oy)*math.sin(angle))/100
    y = (-(first[0]-ox)*math.sin(angle)+(first[1]-oy)*math.cos(angle))/100
    z = (first[2]-oz)/100
    dx, dy = -x, 161-y
    length = math.hypot(dx,dy)
    dx, dy = dx/length,dy/length
    target = [x,y,z+p['target_height_m']]
    positions = [[x+dx*d,y+dy*d,z+h] for d,h in zip(p['distances_m'],p['camera_heights_m'])]
    orbit = p.get('motion_orbit_degrees', [0,0])
    if len(orbit)!=2 or any(not math.isfinite(v) or abs(v)>180 for v in orbit):
        raise ValueError('Two finite bounded orbit angles required')
    views = T.read(N.ROOT/'scripts/game/new_island_art_views.json')['views']
    views['tree_close']=dict(position=positions[0],target=target)
    views['tree_distance']=dict(position=positions[1],target=target)
    terrain['review_cameras_local_m']=views
    motion = mode.startswith('MOTION_')
    view_review=mode=='VIEWS'
    if view_review:
        for row in p['view_order']:
            if row.get('force_lod',-1) not in (-1,0,1,2,3):raise ValueError('Bounded diagnostic LOD required')
            if row.get('lighting',-1) not in (-1,0,1):raise ValueError('Bounded lighting diagnostic required')
            if 'target_shadows' in row and not isinstance(row['target_shadows'],bool):raise ValueError('Boolean target shadow control required')
    order = [row['condition'] for row in p['view_order']] if view_review else p['cost_order'] if not motion else [mode.removeprefix('MOTION_').lower()]
    out = T.OUTPUT/run_id
    out.mkdir(exist_ok=False)
    (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    N.write(out/'review-config.json',p)
    N.write(out/'native-config.json',cfg)
    N.write(out/'packages-before.json',packages)
    (out/'executed-runtime.py').write_bytes(Path(__file__).read_bytes())
    (out/'executed-hism-review.py').write_bytes(Path(H.__file__).read_bytes())
    r = dict(result='RUNNING',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)),
        scope='Full-scene monoscopic D3D11 SM5 editor diagnostic. No played/stereo/90Hz acceptance.',
        changed_instances=sum(len(t['poses']) for t in targets),unchanged_instances=822-sum(len(t['poses']) for t in targets),
        visible_plants=822,hidden_neighbour_groups=0,comparison=p['comparison'],
        initial_bounds=initial_bounds,hism_control_policy='refreshed-native-bounds-and-face-box-queries-v1',
        original_cvars=cvars,original_game_view=game,original_throttle=throttle,
        preservation=preservation,capture_frames=p['capture_frames'],control_order=order,
        positions_local_m=positions,target_local_m=target,motion_orbit_degrees=orbit,
        events=[],stages=[],samples=[],frames=[])
    state = dict(active=True,out=out,result=r,handle=None,in_tick=False,started=time.perf_counter(),
                 stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,restoring=False,bounds_ready=False,picture=None)
    setattr(U,KEY,state)

    def command(value):
        U.SystemLibrary.execute_console_command(world,value)
        r['events'].append(dict(command=value,seconds=time.perf_counter()-state['started']))

    def binding(condition):
        for t in targets:
            c = t['component']
            mesh = t['replacement'] if condition == 'candidate' else t['baseline'] if condition=='baseline' else t['mesh']
            count = len(mesh.get_editor_property('static_materials'))
            if not t['overrides'] or count < 1:
                raise RuntimeError('Inspected original and candidate material slots required')
            overrides = ([mesh.get_material(i) for i in range(count)]+[None]*max(0,len(t['overrides'])-count)) if condition == 'candidate' else t['baseline_overrides'] if condition=='baseline' else t['overrides']
            # A notifying array assignment reruns the Blueprint construction script
            # and invalidates this HISM. Empty the array without notifications, then
            # use public setters to refresh render state and restore exact slot count.
            c.set_editor_property('override_materials',[],notify_mode=U.PropertyAccessChangeNotifyMode.NEVER)
            c.set_static_mesh(mesh)
            for i,material in enumerate(overrides):c.set_material(i,material)
            if U.load_object(None,c.get_path_name())!=c or c.get_instance_count()!=len(t['native_poses']):
                raise RuntimeError('Material binding reconstructed the HISM')
            H.refresh(c,t['native_poses'])
            c.set_cast_shadow(t['cast_shadow'])
            if c.static_mesh != mesh or list(c.get_editor_property('override_materials')) != overrides:
                raise RuntimeError('Tree binding readback differs')

    def set_camera(position, aim):
        pos = N.local_world(terrain,position)
        direction = N.local_world(terrain,aim)-pos
        rot = U.Rotator(pitch=math.degrees(math.atan2(direction.z,math.hypot(direction.x,direction.y))),
                        yaw=math.degrees(math.atan2(direction.y,direction.x)),roll=0)
        editor.set_level_viewport_camera_info(pos,rot)
        level.editor_invalidate_viewports()
        actual = editor.get_level_viewport_camera_info()
        if math.dist(N.xyz(actual[0]),N.xyz(pos)) > .001:
            raise RuntimeError('Camera readback differs')
        return dict(location_cm=N.xyz(actual[0]),rotation_deg=[actual[1].pitch,actual[1].yaw,actual[1].roll])

    def finish(error=None):
        if not state['active'] or state['restoring']:
            return
        state.update(restoring=True,restore_started=time.perf_counter(),pending_error=error,restore_failures=[])
        failures=state['restore_failures']
        try:
            if state['csv']:
                command('CsvProfile STOP')
            binding('restore')
        except Exception:
            failures.append(traceback.format_exc())
        for name,value in cvars.items():
            try:
                command(name+' '+value)
                if U.SystemLibrary.get_console_variable_string_value(name) != value:
                    raise RuntimeError('CVar restoration differs: '+name)
            except Exception:
                failures.append(traceback.format_exc())
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle)
            editor.set_level_viewport_camera_info(*original)
            level.editor_set_game_view(game)
        except Exception:failures.append(traceback.format_exc())

    def finish_readback():
        failures=state['restore_failures']
        try:
            r['restored_bounds']=[H.check(N,t['component'],t['native_poses']) for t in targets]
        except Exception:
            if time.perf_counter()-state['restore_started']<p['restore_timeout_seconds']:return
            failures.append(traceback.format_exc())
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        try:
            for t in targets:
                c = t['component']
                if c.static_mesh != t['mesh'] or list(c.get_editor_property('override_materials')) != t['overrides']:
                    raise RuntimeError('Restored tree binding differs')
                errors=N.module('new_island_canopy_pilot_native').pose_error(t['poses'],[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())])
                if max(errors.values())>1e-10:
                    raise RuntimeError('Tree placement changed')
            N.clean_world(False)
            dirty=[v.get_path_name() for v in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
            if dirty not in ([],[N.MAP]):raise RuntimeError('Unexpected dirty packages after same-pose refresh: '+str(dirty))
            r['dirty_after_memory_restore']=dirty
            restored, after = N.preserve_home(terrain,True)
            compared=copy.deepcopy(after)
            for t in targets:
                c=t['component'];actor=c.get_owner().get_path_name();path=c.get_path_name()
                # All target poses were independently compared above at <1e-10.
                compared['actors'][actor]['components'][path]['instance_transforms_sha256']=before['actors'][actor]['components'][path]['instance_transforms_sha256']
            N.module('make_navigation_scene').C.equal(compared,before,'Full tree review restoration')
            if restored != preservation or N.packages() != packages:
                raise RuntimeError('Scene or saved packages changed')
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
        except Exception:
            failures.append(traceback.format_exc())
        error=state['pending_error']
        r.update(result='TREE_RUNTIME_RESTORED_PENDING_RELOAD' if not error and not failures else 'FAIL',error=error,
                 restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out/'result.json',r)

    state['finish'] = finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
        level.editor_set_game_view(True)
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():
            command(name+' '+value)
            if U.SystemLibrary.get_console_variable_string_value(name) != value:
                raise RuntimeError('CVar assignment differs')
        if motion:
            binding(order[0])

        def tick(delta):
            if state['in_tick'] or not state['active']:
                return
            state['in_tick'] = True
            try:
                now = time.perf_counter()-state['started']
                if state['restoring']:
                    if time.perf_counter()-state['restore_started']>=p['bounds_settle_seconds']:finish_readback()
                    return
                if now > p['watchdog_seconds']:
                    finish('Runtime review watchdog')
                    return
                if motion:
                    if not state['bounds_ready']:
                        if now<p['bounds_settle_seconds']:return
                        try:
                            r['motion_bounds']=[H.check(N,t['component'],t['native_poses']) for t in targets]
                            state['bounds_ready']=True
                        except Exception:
                            if now>=p['bounds_settle_timeout_seconds']:raise
                            return
                    if now >= p['motion_seconds']:
                        finish()
                        return
                    fraction = max(0.,min(1.,(now-p['warmup_seconds'])/p['travel_seconds']))
                    position = [a+(b-a)*fraction for a,b in zip(*positions)]
                    if orbit != [0,0]:
                        theta=math.radians(orbit[0]+(orbit[1]-orbit[0])*fraction)
                        rx,ry=position[0]-target[0],position[1]-target[1]
                        position[:2]=[target[0]+rx*math.cos(theta)-ry*math.sin(theta),
                                      target[1]+rx*math.sin(theta)+ry*math.cos(theta)]
                    pose = set_camera(position,target)
                elif view_review:
                    complete=False
                    if state['picture'] and state['picture'].is_file():
                        with state['picture'].open('rb') as stream:
                            stream.seek(-12,2)
                            complete=stream.read()==b'\x00\x00\x00\x00IEND\xaeB`\x82'
                    if state['stage']<0 or complete:
                        state['stage']+=1
                        if state['stage']==len(order):
                            finish();return
                        binding(order[state['stage']])
                        command('foliage.ForceLOD '+str(p['view_order'][state['stage']].get('force_lod',-1)))
                        if p['view_order'][state['stage']].get('target_shadows') is False:
                            for t in targets:t['component'].set_cast_shadow(False)
                        if 'ShowFlag.Lighting' in cvars:
                            command('ShowFlag.Lighting '+str(p['view_order'][state['stage']].get('lighting',-1)))
                        state.update(bounds_ready=False,stage_started=now,picture=None)
                        r['stages'].append(dict(stage=state['stage'],condition=order[state['stage']],view=p['view_order'][state['stage']]['view'],seconds=now))
                    view=p['view_order'][state['stage']]['view']
                    pose=set_camera(views[view]['position'],views[view]['target'])
                    if not state['bounds_ready'] and now-state['stage_started']>=p['bounds_settle_seconds']:
                        try:
                            r['stages'][-1]['bounds']=[H.check(N,t['component'],t['native_poses']) for t in targets]
                            state['bounds_ready']=True
                        except Exception:
                            if now-state['stage_started']>=p['bounds_settle_timeout_seconds']:raise
                            return
                    if state['bounds_ready'] and not state['picture'] and now-state['stage_started']>=p['view_warmup_seconds']:
                        folder=out/(str(state['stage'])+'-'+order[state['stage']]);folder.mkdir()
                        capture=N.capture_view(terrain,folder,view)
                        state['picture']=Path(capture['image'])
                        r['frames'].append(dict(view=view,condition=order[state['stage']],**capture))
                else:
                    complete = False
                    if state['csv']:
                        file = N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                        if file.exists() and file.stat().st_size:
                            try:
                                with file.open('rb') as stream:
                                    stream.seek(max(0,file.stat().st_size-65536))
                                    lines = stream.read().splitlines()
                                complete = bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                            except PermissionError:
                                pass
                    if state['stage'] < 0 or complete:
                        state['csv'] = False
                        state['stage'] += 1
                        if state['stage'] == len(order):
                            finish()
                            return
                        binding(order[state['stage']])
                        state['bounds_ready']=False
                        state['stage_started'] = now
                        filename = run_id+'-'+str(state['stage'])+'.csv'
                        if (N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists():
                            raise RuntimeError('Fresh CSV filename required')
                        state['filename'] = filename
                        command('CsvProfile STARTFILE='+filename)
                        r['stages'].append(dict(stage=state['stage'],condition=order[state['stage']],file=filename,seconds=now))
                    if not state['csv'] and now-state['last_tick'] > .5:
                        state['stage_started'] = now
                    state['last_tick'] = now
                    if not state['bounds_ready'] and now-state['stage_started']>=p['bounds_settle_seconds']:
                        try:
                            r['stages'][-1]['bounds']=[H.check(N,t['component'],t['native_poses']) for t in targets]
                            state['bounds_ready']=True
                        except Exception:
                            if now-state['stage_started']>=p['bounds_settle_timeout_seconds']:raise
                            return
                    if not state['csv'] and now-state['stage_started'] >= p['warmup_seconds']:
                        if not state['bounds_ready']:raise RuntimeError('Refreshed bounds required before CSV capture')
                        command('CsvProfile FRAMES='+str(p['capture_frames']))
                        state['csv'] = True
                    position, aim = (positions[0],target) if mode == 'COST_CLOSE' else (views['whole_island']['position'],views['whole_island']['target'])
                    pose = set_camera(position,aim)
                r['samples'].append(dict(seconds=now,delta_seconds=delta,stage=state['stage'],
                    engine_frame=U.SystemLibrary.get_frame_count(),camera=pose))
            except Exception:
                finish(traceback.format_exc())
            finally:
                state['in_tick'] = False

        state['handle'] = U.register_slate_post_tick_callback(tick)
        N.write(out/'result.json',r)
        return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json'),pid=os.getpid()))
    except Exception:
        finish(traceback.format_exc())
        if state['handle'] is None:
            def restore_tick(delta):
                if state['active'] and time.perf_counter()-state['restore_started']>=p['bounds_settle_seconds']:finish_readback()
            state['handle']=U.register_slate_post_tick_callback(restore_tick)
        raise
