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
        baseline=C.BASELINE
        expected=C.read(ROOT/baseline)['content_after']
        # The canonical saved baseline supersedes historical application receipts.
        before=C.files();assert before==expected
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
        native=body.get_native_mass_properties()
        assert native.get_editor_property('valid'),'Native mass readback unavailable'
        report['live']['native_inertia_conditioning_enabled']=bool(native.get_editor_property('inertia_conditioning_enabled'))
        assert not report['live']['native_inertia_conditioning_enabled'],'Authored aircraft inertia must not be conditioned by Chaos'
        fixture=actor.get_editor_property('dock_fixture')
        profile=fixture.get_editor_property('constraint_instance').get_editor_property('profile_instance')
        linear=profile.get_editor_property('linear_limit');cone=profile.get_editor_property('cone_limit');twist=profile.get_editor_property('twist_limit')
        source=actor.resolve_mooring_socket_source();assert source
        socket=source.get_socket_transform(actor.get_editor_property('mooring_socket_name'))
        report['mooring']={
            'fixture':fixture.get_path_name(),'broken':bool(fixture.is_broken()),
            'constrained_components':[str(v) for v in fixture.get_constrained_components()],
            'linear_motion':[str(linear.get_editor_property(n+'_motion')) for n in ('x','y','z')],
            'angular_motion':[str(cone.get_editor_property(n+'_motion')) for n in ('swing1','swing2')]+[str(twist.get_editor_property('twist_motion'))],
            'mass_conditioning_enabled':bool(profile.get_editor_property('enable_mass_conditioning')),
            'projection_enabled':bool(profile.get_editor_property('enable_projection')),
            'bow_world_cm':xyz(socket.translation),'bow_body_cm':xyz(pose.inverse_transform_location(socket.translation)),
            'buoyancy_n':float(telemetry.get_editor_property('buoyancy_n')),
            'displaced_volume_m3':float(telemetry.get_editor_property('displaced_volume_m3'))}
        mass_pose=native.get_editor_property('mass_frame_local')
        principal=xyz(native.get_editor_property('principal_inertia_kgm2'))
        axes=[]
        for v in ((1,0,0),(0,1,0),(0,0,1)):
            axis=mass_pose.transform_location(U.Vector(*v))-mass_pose.translation
            axes.append(xyz(axis))
        tensor=[[sum(axes[k][i]*principal[k]*axes[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        world_axes=[xyz(pose.transform_location(U.Vector(*a))-pose.translation) for a in axes]
        world_columns=[[sum(world_axes[k][i]*principal[k]*world_axes[k][j]*10000 for k in range(3)) for i in range(3)] for j in range(3)]
        report['live']['component_inertia_helper_columns_kg_cm2']=report['live']['world_inertia_columns_kg_cm2']
        report['live']['world_inertia_columns_kg_cm2']=world_columns
        report['live'].update(native_mass_kg=float(native.get_editor_property('mass_kg')),
            native_mass_frame_com_cm=xyz(mass_pose.translation),
            native_mass_frame_rotation_xyzw=[mass_pose.rotation.x,mass_pose.rotation.y,mass_pose.rotation.z,mass_pose.rotation.w],
            native_principal_inertia_kg_m2=principal,inertia_body_about_com_kg_m2=tensor)
        assert max(abs(a-b*.01) for a,b in zip(report['live']['com_body_m'],xyz(mass_pose.translation)))<1e-5
        report['inertia_note']='World tensor reconstructed from native principal inertia and native mass-frame rotation. Unreal ScaleByMomentOfInertia ignores the mass rotation; retained only as a diagnostic negative control.'
        fields=('mass_kg','wing_area_m2','wing_span_m','wing_chord_m','air_density','cl_alpha_per_rad','cl_max','cl0','cd0','induced_k',
                'cy_beta','cm0','cm_alpha','cm_q','cm_delta_e','cl_beta','cl_p','cl_delta_a','cn_beta','cn_r','cn_delta_r',
                'pitch_torque_sign','roll_torque_sign','yaw_torque_sign','thrust_max_n','thrust_falloff','thrust_v_ref_mps',
                'prop_rpm_max','prop_diameter_m','rudder_propwash_fraction','water_density','planing_wetting_depth_m',
                'planing_skin_friction_cd','water_lateral_drag_multiplier','water_reference_volume_m3','probe_damping_ns_per_m',
                'water_linear_drag_ns_per_m','water_quad_drag_cd_a','max_probe_force_n','max_control_deflection_deg','max_pitch_trim','pitch_trim_per_second')
        report['design']={key:float(data.get_editor_property(key)) for key in fields}
        report['design'].update(hull_half_extent_m=xyz(data.get_editor_property('hull_half_extent_m')),
                                propeller_station_m=xyz(data.get_editor_property('propeller_station_m')))
        report['design']['aero_moment_reference_m']=xyz(data.get_editor_property('aero_moment_reference_m'))
        mass_spec=importlib.util.spec_from_file_location('_balance_mass',ROOT/'scripts/game/mass_properties/unreal_mass.py')
        M=importlib.util.module_from_spec(mass_spec);mass_spec.loader.exec_module(M)
        report['mass_properties']=M.mass_data(data)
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
        bound=['scripts/game/audit_aircraft_balance.py','scripts/game/audit_gangway_pose_fixture.py',baseline,
               'scripts/game/mass_properties/unreal_mass.py',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneAircraftBodyComponent.cpp',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneMassProperties.h',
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
