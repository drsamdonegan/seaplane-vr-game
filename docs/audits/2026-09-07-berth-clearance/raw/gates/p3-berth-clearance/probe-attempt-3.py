"""SIE berth diagnostic with native hit notifications, sleep state and route geometry.

Extends the prior fixed20-second unpowered observation with previously missing
contact evidence. Changes only the transient fixture and hit-notification flag;
StopPIE discards the diagnostic world. No asset save or mooring acceptance.
"""
from pathlib import Path
import importlib.util
import hashlib
import json
import math
import unreal as U

ROOT = Path(__file__).absolute().parents[2]
STATE = {}


def load_base():
    spec = importlib.util.spec_from_file_location('_berth_clearance_base', ROOT/'scripts/game/probe_settled_berth.py')
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def component_geometry(c, base):
    result = dict(path=c.get_path_name(), world=base.pose(c.get_world_transform()),
                  collision_enabled=str(c.get_collision_enabled()),
                  collision_profile=str(c.get_collision_profile_name()),
                  simulating=c.is_simulating_physics())
    if isinstance(c, U.StaticMeshComponent):
        mesh=c.get_editor_property('static_mesh')
        if mesh:
            box=mesh.get_bounding_box()
            result.update(asset=mesh.get_path_name(), local_bounds_cm=[base.xyz(box.min),base.xyz(box.max)])
    if isinstance(c, U.BoxComponent):
        result['half_extent_cm']=base.xyz(c.get_unscaled_box_extent())
    return result


def start(run_id, mode='production'):
    assert not STATE, 'One diagnostic per loaded module'
    assert mode in ('production', 'step-null'), 'Unknown diagnostic mode'
    base=load_base()
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_' in world.get_path_name() and 'L_IslandJourney_V1' in world.get_path_name()
    planes=[a for a in U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
            if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
    assert len(planes)==1
    plane=planes[0]; body=plane.get_editor_property('physics_body')
    assert callable(getattr(body,'is_any_rigid_body_awake',None))
    assert callable(getattr(body,'begin_contact_capture',None))
    notify=bool(body.get_editor_property('body_instance').get_editor_property('notify_rigid_body_collision'))
    original_sample=base.sample
    original_finish=base.finish
    STATE.update(base=base,plane=plane,body=body,notify_before=notify)
    gangway=plane.get_editor_property('gangway')
    step=gangway.get_editor_property('boarding_step_vehicle')
    step_collision=step.get_collision_enabled()
    geometry={name:component_geometry(gangway.get_editor_property(name),base) for name in
              ('crossarm_render','crossarm_query','crossarm_vehicle','boarding_step_render','boarding_step_query','boarding_step_vehicle')}
    geometry['aircraft_body']=component_geometry(body,base)
    geometry['aircraft_traversal']=component_geometry(plane.get_editor_property('traversal_collision'),base)
    anchors={name:base.pose(plane.get_editor_property(name)) for name in
             ('seat_base_in_physics','seat_eye_in_physics','approach_in_physics','exit_left_in_physics','exit_right_in_physics')}

    def sample(actor):
        row=original_sample(actor)
        row['body_awake']=bool(body.is_any_rigid_body_awake())
        row['contact_events_so_far']=len(body.get_contact_capture().get_editor_property('records'))
        row['traversal_world']=base.pose(plane.get_editor_property('traversal_collision').get_world_transform())
        return row

    def finish(error=None):
        original_finish(error)
        report=base.STATE['report']
        report['schema']='berth-clearance-contact-observation-v1'
        report['diagnostic_mode']=mode
        report['geometry_before']=geometry
        report['anchors_in_physics']=anchors
        capture=body.get_contact_capture()
        report['native_hit_notifications']=[dict(
            engine_frame=int(r.get_editor_property('engine_frame')),
            other_component=str(r.get_editor_property('other_component_path')),
            other_component_id=int(r.get_editor_property('other_component_id')),
            normal_impulse_kg_cm_s=base.xyz(r.get_editor_property('normal_impulse_kg_cm_s')),
            point_cm=base.xyz(r.get_editor_property('point_cm')),
            normal=base.xyz(r.get_editor_property('normal'))) for r in capture.get_editor_property('records')]
        report['contact_overflow']=bool(capture.get_editor_property('overflow'))
        report['notification_flag_before']=notify
        report['contact_note']='Native rigid-body hit events and awake state; notifications are not a complete persistent-contact manifold.'
        body.end_contact_capture()
        if mode=='step-null':
            step.set_collision_enabled(step_collision)
        report['step_collision_restored']=step.get_collision_enabled()==step_collision
        report['notification_flag_restored']=bool(body.get_editor_property('body_instance').get_editor_property('notify_rigid_body_collision'))==notify
        if report['contact_overflow'] or not report['notification_flag_restored'] or not report['step_collision_restored']:
            report.update(result='FAIL',error='Diagnostic overflow or notification restoration failed')
        base.write()

    base.sample=sample
    base.finish=finish
    try:
        if mode=='step-null':
            # Explicit diagnostic only: isolate the measured underside contact.
            # Render/query geometry and all other vehicle collision remain intact.
            step.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            assert step.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
        assert body.begin_contact_capture(4096), 'Native contact recorder refused'
        assert body.get_editor_property('body_instance').get_editor_property('notify_rigid_body_collision')
        result=base.start(run_id)
        base.STATE['report']['diagnostic_script']='scripts/game/probe_berth_clearance.py'
        base.STATE['report']['diagnostic_mode']=mode
        base.STATE['report']['input_sha256']['scripts/game/probe_berth_clearance.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        base.write()
        return result
    except Exception:
        body.end_contact_capture()
        if mode=='step-null':
            step.set_collision_enabled(step_collision)
        raise
