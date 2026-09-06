"""Read-only MCP export of current production instrument assets and local poses."""
from pathlib import Path
import importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(run_id):
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id or '')
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    spec=importlib.util.spec_from_file_location('_instrument_binding_common',ROOT/'scripts/game/audit_gangway_pose_fixture.py')
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    result={'schema':'instrument-binding-v1','result':'FAIL','pid':os.getpid(),'mutation_started':False,'whole_game_acceptance':False}
    try:
        N=C.module('_instrument_nav','scripts/game/make_navigation_scene.py')
        O=C.module('_instrument_world','scripts/game/assign_production_cockpit.py')
        P=C.module('_instrument_pose','scripts/game/probe_journey_spawn.py')
        C.require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        N.clean(U);C.require(N.world(U).get_outermost().get_path_name()==C.PRODUCTION,'Inspect current production first')
        bound=['scripts/game/audit_instrument_binding.py','scripts/game/audit_gangway_pose_fixture.py','scripts/game/make_navigation_scene.py','scripts/game/assign_production_cockpit.py','scripts/game/probe_journey_spawn.py','unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py','unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll','unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneInstrumentMath.h','unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneInstrumentComponent.cpp',C.BASELINE,C.WORLDS[C.PRODUCTION]]
        result['input_sha256']={f:C.sha(ROOT/f) for f in bound}
        before=C.files();C.require(before==C.read(ROOT/C.BASELINE)['content_after'],'Saved content differs')
        world=O.observe(U,N);N.C.equal(world,C.read(ROOT/C.WORLDS[C.PRODUCTION]),'Complete current world')
        planes=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if isinstance(a,U.SeaplaneJourneyAircraft)]
        C.require(len(planes)==1,'Unique production aircraft');plane=planes[0];body=plane.get_editor_property('physics_body')
        components=list(plane.get_components_by_class(U.StaticMeshComponent));rows=[]
        tags=['seaplane-part:Panel']+['seaplane-instrument:'+n for n in ('Airspeed','Altitude','VerticalSpeed','Heading','Sideslip','RPM','DataFlag')]
        panel=None
        for tag in tags:
            matches=[c for c in components if tag in [str(t) for t in c.get_editor_property('component_tags')]]
            C.require(len(matches)==1,'Unique '+tag);c=matches[0]
            if panel is None:panel=c;C.require(c.get_attach_parent()==body,'Panel body parent differs')
            else:C.require(c.get_attach_parent()==panel,'Needle/flag panel parent differs')
            C.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics() and not c.get_editor_property('body_instance').get_editor_property('auto_weld'),'Nonphysical visual contract')
            pose=c.get_relative_transform();q=pose.rotation
            C.require(max(abs(v-1) for v in P.xyz(pose.scale3d))<1e-6,'Unit part scale required')
            mesh=c.get_editor_property('static_mesh');C.require(mesh is not None,'Missing saved mesh')
            rows.append({'tag':tag,'name':c.get_name(),'mesh':mesh.get_path_name(),'location_cm':P.xyz(pose.translation),'quaternion_xyzw':[q.x,q.y,q.z,q.w]})
        C.require(len(plane.get_components_by_class(U.SeaplaneInstrumentComponent))==1,'Unique actual presenter required')
        result.update(data=plane.get_editor_property('data').get_path_name(),parts=rows,production_map_sha256=before[C.PRODUCTION[6:]+'.umap'],content_packages=len(before))
        N.clean(U);N.C.equal(O.observe(U,N),world,'World after read-only binding');C.require(C.files()==before,'Saved content changed')
        C.require(all(C.sha(ROOT/f)==h for f,h in result['input_sha256'].items()),'Inputs changed')
        result.update(result='VERIFIED',protected_unchanged=True)
    except Exception as e:result.update(error=str(e),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    C.require(result['result']=='VERIFIED',result.get('error','Binding failed'))
    return json.dumps({'result':result['result'],'receipt':str(run/'result.json')})
