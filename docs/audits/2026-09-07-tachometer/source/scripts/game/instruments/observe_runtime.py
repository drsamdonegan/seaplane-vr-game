"""Read-only observation of the actual PIE instrument component and completed telemetry."""
import json
import os
from pathlib import Path
import re
import unreal as U

ROOT=Path(__file__).resolve().parents[3]


def main(run_id):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''): raise ValueError('Safe fresh run id required')
    run=ROOT/'gates/mcp'/run_id
    if run.exists(): raise ValueError('Preserve previous observation')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if world is None: raise RuntimeError('Start PIE before observing instruments')
    actors=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    actors=[a for a in actors if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
    if len(actors)!=1: raise RuntimeError('Expected one actual production PIE aircraft')
    actor=actors[0]
    presenters=list(actor.get_components_by_class(U.SeaplaneInstrumentComponent))
    if len(presenters)!=1: raise RuntimeError('Expected one actual PIE instrument presenter')
    presenter=presenters[0]
    telemetry=actor.get_editor_property('flight_model').get_telemetry()
    fields=('airspeed_knots','altitude_feet','vertical_speed_fpm','heading_deg','sideslip_deg','engine_rpm')
    values={name:float(presenter.get_editor_property(name)) for name in fields}
    inputs={name:telemetry.get_editor_property(name) for name in
            ('airspeed_mps','altitude_m','heading_deg','beta_deg','completed_simulation_time_seconds',
             'completed_physics_valid','controls_ready','sleeping','engine_rpm','propeller_phase_rad')}
    velocity=telemetry.get_editor_property('velocity_world_mps')
    inputs['velocity_world_mps']=[velocity.x,velocity.y,velocity.z]
    meshes={}
    def transform(pose):
        q=pose.rotation;v=pose.translation;s=pose.scale3d
        return {'quaternion_xyzw':[q.x,q.y,q.z,q.w], 'location_cm':[v.x,v.y,v.z], 'scale':[s.x,s.y,s.z]}
    for c in actor.get_components_by_class(U.StaticMeshComponent):
        tags=[str(t) for t in c.get_editor_property('component_tags') if str(t).startswith('seaplane-instrument:')]
        if tags:
            pose=c.get_relative_transform();q=pose.rotation
            bounds=U.SystemLibrary.get_component_bounds(c)
            meshes[tags[0]]={'path':c.get_path_name(),'quaternion_xyzw':[q.x,q.y,q.z,q.w],
                            'relative_cm':[pose.translation.x,pose.translation.y,pose.translation.z],
                            'visible':bool(c.get_editor_property('visible')),
                            'hidden_in_game':bool(c.get_editor_property('hidden_in_game')),
                            'world_transform':transform(c.get_world_transform()),
                            'parent_world_transform':transform(c.get_attach_parent().get_world_transform()),
                            'parent':c.get_attach_parent().get_path_name(),
                            'absolute_location':bool(c.get_editor_property('absolute_location')),
                            'absolute_rotation':bool(c.get_editor_property('absolute_rotation')),
                            'absolute_scale':bool(c.get_editor_property('absolute_scale'))}
            meshes[tags[0]]['bounds']={'origin':list(bounds[0].to_tuple()),'extent':list(bounds[1].to_tuple()),
                                     'sphere_radius':float(bounds[2])}
            parent_bounds=U.SystemLibrary.get_component_bounds(c.get_attach_parent())
            meshes[tags[0]]['use_attach_parent_bound']=bool(c.get_editor_property('use_attach_parent_bound'))
            meshes[tags[0]]['parent_bounds']={'origin':list(parent_bounds[0].to_tuple()),'extent':list(parent_bounds[1].to_tuple()),
                                            'sphere_radius':float(parent_bounds[2])}
    result={'schema':'instrument-runtime-observation-v1','acceptance_eligible':False,'pid':os.getpid(),
            'world':world.get_path_name(),'actor':actor.get_path_name(),
            'ready':bool(presenter.get_editor_property('instruments_ready')),
            'data_valid':bool(presenter.get_editor_property('instrument_data_valid')),
            'error':str(presenter.get_editor_property('instrument_error')),
            'readings':values,'telemetry':inputs,'meshes':meshes,
            'limits':['One real PIE snapshot; no flight input, player/HMD motion, cockpit visibility or full flight acceptance implied']}
    run.mkdir(parents=True);(run/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    return json.dumps(result)
