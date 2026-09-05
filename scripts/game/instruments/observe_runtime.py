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
    fields=('airspeed_knots','altitude_feet','vertical_speed_fpm','heading_deg','sideslip_deg')
    values={name:float(presenter.get_editor_property(name)) for name in fields}
    inputs={name:telemetry.get_editor_property(name) for name in
            ('airspeed_mps','altitude_m','heading_deg','beta_deg','completed_simulation_time_seconds',
             'completed_physics_valid','controls_ready','sleeping')}
    velocity=telemetry.get_editor_property('velocity_world_mps')
    inputs['velocity_world_mps']=[velocity.x,velocity.y,velocity.z]
    meshes={}
    for c in actor.get_components_by_class(U.StaticMeshComponent):
        tags=[str(t) for t in c.get_editor_property('component_tags') if str(t).startswith('seaplane-instrument:')]
        if tags:
            pose=c.get_relative_transform();q=pose.rotation
            meshes[tags[0]]={'path':c.get_path_name(),'quaternion_xyzw':[q.x,q.y,q.z,q.w],
                            'relative_cm':[pose.translation.x,pose.translation.y,pose.translation.z],
                            'visible':bool(c.get_editor_property('visible')),
                            'hidden_in_game':bool(c.get_editor_property('hidden_in_game'))}
    result={'schema':'instrument-runtime-observation-v1','acceptance_eligible':False,'pid':os.getpid(),
            'world':world.get_path_name(),'actor':actor.get_path_name(),
            'ready':bool(presenter.get_editor_property('instruments_ready')),
            'data_valid':bool(presenter.get_editor_property('instrument_data_valid')),
            'error':str(presenter.get_editor_property('instrument_error')),
            'readings':values,'telemetry':inputs,'meshes':meshes,
            'limits':['One real PIE snapshot; no flight input, player/HMD motion, cockpit visibility or full flight acceptance implied']}
    run.mkdir(parents=True);(run/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    return json.dumps(result)
