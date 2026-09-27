"""Ten-second actual berth observation with two independent valid upper bounds.

A native vertex pair remains an upper bound even when angled floats do not
intersect the old horizontal fender-row rays. No distance thresholds are changed.
"""
from pathlib import Path
import json,math,re,time,traceback

def run(N,H,run_id):
    U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    assert not getattr(U,'_island02_pilot_active',False) and not getattr(U,'_island02_berth_watch',False)
    J=N.module('new_island_jetty_native');a=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)[0];j=J.owned_actors(world)[0]
    body=a.get_editor_property('physics_body');model=a.get_editor_property('flight_model');deck=j.get_editor_property('floating_deck')
    mesh=body.get_collision_mesh();floats=[]
    for e in mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems'):
        vertices=[tuple(map(float,v)) for v in re.findall(r'\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\)',e.export_text().split(',IndexData=')[0])]
        low=[min(v[k] for v in vertices) for k in range(3)];high=[max(v[k] for v in vertices) for k in range(3)]
        if high[2]<-80 and (high[1]<-80 or low[1]>80):floats.extend(vertices)
    assert len(floats)==400;floats=sorted(set(floats));rubber=[]
    for i,slot in enumerate(deck.static_mesh.get_editor_property('static_materials')):
        if str(slot.get_editor_property('material_slot_name'))=='Island02Jetty_rubber':rubber.extend(tuple(N.xyz(v)) for v in U.ProceduralMeshLibrary.get_section_from_static_mesh(deck.static_mesh,0,i)[0])
    rubber=sorted(set(rubber));assert rubber
    bt=body.get_world_transform();dt=deck.get_world_transform()
    fv=[N.xyz(bt.transform_location(U.Vector(*v))) for v in floats];rv=[N.xyz(dt.transform_location(U.Vector(*v))) for v in rubber]
    distance,fi,ri=min((sum((x-y)**2 for x,y in zip(f,r)),i,k) for i,f in enumerate(fv) for k,r in enumerate(rv))
    selected_float=floats[fi];selected_fender=rubber[ri];base=J.berth_sampler(world,J.config())
    out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-watch.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='RUNNING',samples=[],selected_float_body_cm=selected_float,selected_fender_deck_cm=selected_fender,
        scope='Actual10.5completed-physics seconds; unchanged50..200cm nearest float/fender requirement. X-plane lower bound; traced surface pair and native vertex pair each provide an upper bound. All actual80component boxes checked. No actual departure, manual/headset or packaged claim.')
    t0=model.get_telemetry().get_editor_property('completed_simulation_time_seconds');state=dict(start=t0,wall=time.perf_counter(),last=-1,handle=None)
    def finish(error=None):
        U.unregister_slate_post_tick_callback(state['handle']);U._island02_berth_watch=False
        if error is None and len(r['samples'])<35:error='Insufficient actual samples'
        r.update(result='BERTH_GEOMETRY_FAIL' if error else 'BERTH_GEOMETRY_PASS',error=error);N.write(out/'result.json',r)
    def tick(unused):
        try:
            if not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor():finish('PIE ended');return
            elapsed=model.get_telemetry().get_editor_property('completed_simulation_time_seconds')-state['start']
            if time.perf_counter()-state['wall']>60:finish('Finite observation deadline');return
            if elapsed-state['last']<.25:return
            state['last']=elapsed;v=base();f=body.get_world_transform().transform_location(U.Vector(*selected_float));d=deck.get_world_transform().transform_location(U.Vector(*selected_fender))
            vertex=math.dist(N.xyz(f),N.xyz(d));ray=v['nearest_gap_upper_bound_cm'];upper=min(vertex,ray) if ray is not None else vertex
            v.update(vertex_gap_upper_cm=vertex,vertex_pair_world_cm=[N.xyz(f),N.xyz(d)],nearest_gap_upper_bound_cm=upper)
            r['samples'].append(dict(seconds=elapsed,**v))
            if v['saw_non_finite'] or v['wet_probes']==0 or v['ground_speed_mps']>.5 or v['engine_rpm']>=5 or v['nearest_gap_lower_bound_cm']<50 or upper>200 or v['blocked_parts']:finish('Near-berth geometry/speed envelope not maintained');return
            if elapsed>=10.5:finish()
        except Exception:finish(traceback.format_exc())
    U._island02_berth_watch=True;state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
    return json.dumps(dict(result='BERTH_WATCH_RUNNING',receipt=str(out/'result.json')))
