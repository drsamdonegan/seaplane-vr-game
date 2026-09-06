"""Read live production mass/COM/inertia and design inputs through Unreal MCP."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]


def xyz(v):return [float(v.x),float(v.y),float(v.z)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(run_id):
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id or '')
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    report={'schema':'production-aircraft-balance-v1','run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'whole_game_acceptance':False}
    try:
        spec=importlib.util.spec_from_file_location('_balance_baseline',ROOT/'scripts/game/audit_gangway_pose_fixture.py')
        C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
        before=C.files();assert before==C.read(ROOT/C.BASELINE)['content_after']
        assert Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve()
        world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
        assert world and 'UEDPIE_' in world.get_path_name() and 'L_IslandJourney_V1' in world.get_path_name()
        actors=[a for a in U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
                if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
        assert len(actors)==1;actor=actors[0]
        body=actor.get_editor_property('physics_body');data=actor.get_editor_property('data')
        flight=actor.get_editor_property('flight_model');telemetry=flight.get_telemetry()
        assert body.is_simulating_physics() and telemetry.get_editor_property('completed_physics_valid')
        pose=body.get_world_transform();com=body.get_center_of_mass();inertia=body.get_inertia_tensor()
        instance=body.get_editor_property('body_instance')
        report['live']={'actor':actor.get_path_name(),'body':body.get_path_name(),'data':data.get_path_name(),
            'mass_kg':float(body.get_mass()),'body_world_cm':xyz(pose.translation),
            'body_world_rotation_xyzw':[pose.rotation.x,pose.rotation.y,pose.rotation.z,pose.rotation.w],
            'body_scale':xyz(pose.scale3d),'com_world_cm':xyz(com),
            'com_body_m':[v*.01 for v in xyz(pose.inverse_transform_location(com))],
            'local_inertia_kg_cm2':xyz(inertia),'local_inertia_kg_m2':[v*.0001 for v in xyz(inertia)],
            'world_inertia_columns_kg_cm2':[xyz(body.scale_by_moment_of_inertia(U.Vector(*v))) for v in ((1,0,0),(0,1,0),(0,0,1))],
            'box_half_extent_cm':xyz(body.get_scaled_box_extent()),
            'inertia_tensor_scale':xyz(instance.get_editor_property('inertia_tensor_scale')),
            'com_nudge_cm':xyz(instance.get_editor_property('com_nudge')),
            'mass_override_enabled':bool(instance.get_editor_property('override_mass')),
            'linear_damping':float(body.get_linear_damping()),'angular_damping':float(body.get_angular_damping()),
            'velocity_cm_s':xyz(body.get_physics_linear_velocity()),
            'angular_velocity_rad_s':xyz(body.get_physics_angular_velocity_in_radians()),
            'simulation_time_s':float(telemetry.get_editor_property('completed_simulation_time_seconds'))}
        fields=('mass_kg','wing_area_m2','wing_span_m','wing_chord_m','air_density','cl_alpha_per_rad','cl_max','cl0','cd0','induced_k',
                'cy_beta','cm0','cm_alpha','cm_q','cm_delta_e','cl_beta','cl_p','cl_delta_a','cn_beta','cn_r','cn_delta_r',
                'pitch_torque_sign','roll_torque_sign','yaw_torque_sign','thrust_max_n','thrust_falloff','thrust_v_ref_mps',
                'prop_rpm_max','prop_diameter_m','rudder_propwash_fraction','water_density','planing_wetting_depth_m',
                'planing_skin_friction_cd','water_lateral_drag_multiplier','water_reference_volume_m3','probe_damping_ns_per_m',
                'water_linear_drag_ns_per_m','water_quad_drag_cd_a','max_probe_force_n','max_control_deflection_deg','max_pitch_trim','pitch_trim_per_second')
        report['design']={key:float(data.get_editor_property(key)) for key in fields}
        report['design'].update(hull_half_extent_m=xyz(data.get_editor_property('hull_half_extent_m')),
                                propeller_station_m=xyz(data.get_editor_property('propeller_station_m')))
        plant=data.get_editor_property('powerplant_design')
        plant_fields=('brake_power_w','idle_rpm','warning_rpm','fuel_cut_rpm','limit_rpm','shaft_inertia_kgm2','starter_torque_nm',
            'firing_rpm','prime_seconds','crank_timeout_seconds','mechanical_drag_nm','mechanical_drag_nm_per_radps2',
            'root_radius_fraction','root_chord_m','tip_chord_m','pitch_m','lift_slope_per_rad','lift_limit','drag0','drag90','blade_count','rotation_sense')
        report['powerplant']={key:float(plant.get_editor_property(key)) for key in plant_fields}
        report['powerplant']['version']=int(plant.get_editor_property('version'))
        report['panels']=[{**{k:float(p.get_editor_property(k)) for k in ('volume_m3','height_m','area_m2')},
                           'offset_m':xyz(p.get_editor_property('offset_m')),'planing':bool(p.get_editor_property('planing'))}
                          for p in data.get_editor_property('water_panels')]
        report['planing_lift_curve']=[[float(v.x),float(v.y)] for v in data.get_editor_property('planing_lift_curve')]
        assert C.files()==before
        bound=['scripts/game/audit_aircraft_balance.py','scripts/game/audit_gangway_pose_fixture.py',C.BASELINE,
               'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll','gates/test_build_provenance.json',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplanePowerplant.cpp',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyAircraft.cpp']
        report.update(result='VERIFIED',protected_unchanged=True,content_packages=len(before),
                      input_sha256={p:sha(ROOT/p) for p in bound})
    except Exception as e:report.update(error=str(e),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert report['result']=='VERIFIED',report.get('error','Balance read failed')+'; '+str(run/'result.json')
    return json.dumps(report)
