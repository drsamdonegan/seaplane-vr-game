"""Bounded tachometer import and saved-map migration, only through Unreal MCP."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import traceback
import unreal as U
from editor_toolset.toolsets.actor import ActorTools

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'artifacts/aircraft/tachometer-v1/cycle-1'
DEST='/Game/SeaplaneVR/Aircraft/Tachometer_V1'
OLD='/Game/SeaplaneVR/Aircraft/InstrumentLettering_V1/Panel.Panel'
MANIFEST_SHA='f1043d8b0d8ebe212cc63d76bd4f46ea2f8a1a617aaa0fc1f58b4e8ab7087cd2'
PREFLIGHT='p3-tachometer-preflight-1'
APPLY='p3-tachometer-apply-1'
# Set from the read-only native inventory before APPLY is enabled.
MAPS=('/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
      '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture',
      '/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture')


def module(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def binding(A,S,actor,new):
    panel=S.panel_for(actor)
    A.require(panel.get_attach_parent()==actor.get_editor_property('physics_body'),'Panel parent changed')
    A.require(panel.get_editor_property('static_mesh').get_path_name()==(DEST+'/Panel.Panel' if new else OLD),'Unexpected Panel mesh')
    A.require(not list(panel.get_editor_property('override_materials')),'Panel material override')
    presenters=list(actor.get_components_by_class(U.SeaplaneInstrumentComponent))
    A.require(len(presenters)==1,'One instrument presenter required')
    tagged={}
    for c in actor.get_components_by_class(U.ActorComponent):
        tags=[str(t) for t in c.get_editor_property('component_tags') if str(t).startswith('seaplane-instrument:')]
        if tags:
            A.require(len(tags)==1 and tags[0] not in tagged,'Ambiguous instrument tag')
            tagged[tags[0]]=c
    names=S.NAMES+('DataFlag',)+(('RPM',) if new else ())
    A.require(set(tagged)=={'seaplane-instrument:'+n for n in names},'Instrument inventory differs')
    for c in tagged.values():
        body=c.get_editor_property('body_instance')
        A.require(isinstance(c,U.StaticMeshComponent) and c.get_attach_parent()==panel,'Needle attachment changed')
        A.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not body.get_editor_property('auto_weld')
                  and not body.get_editor_property('simulate_physics'),'Instrument must be nonphysical')
    rpm=tagged.get('seaplane-instrument:RPM')
    if rpm:
        row=next(r for r in json.loads((SOURCE/'exports-1.json').read_text())['exports'] if r['name']=='Needle_RPM')
        A.require(rpm.get_editor_property('static_mesh').get_path_name()==DEST+'/Needle_RPM.Needle_RPM','RPM mesh differs')
        A.require(max(abs(a-b) for a,b in zip(S.xyz(rpm.get_editor_property('relative_location')),row['panel_relative_unreal_cm']))<.001,'RPM pivot differs')
        rot=rpm.get_editor_property('relative_rotation')
        A.require(max(abs(rot.pitch),abs(rot.yaw),abs(rot.roll))<.001 and S.xyz(rpm.get_editor_property('relative_scale3d'))==[1,1,1],'RPM rest basis differs')
        A.require(rpm.get_editor_property('mobility')==U.ComponentMobility.MOVABLE and not list(rpm.get_editor_property('override_materials')),'RPM visual state differs')
    return {'actor':actor.get_path_name(),'panel':panel.get_path_name(),'presenter':presenters[0].get_path_name(),
            'rpm':rpm.get_path_name() if rpm else None,'instruments':{n:c.get_path_name() for n,c in tagged.items()}}


def invariant(world,b):
    value=deepcopy(world);parts=value['actors'][b['actor']]['components']
    if b['rpm']:parts.pop(b['rpm'],None)
    for key in ('mesh','materials'):parts[b['panel']][key]='reviewed_tachometer_panel'
    return value


def main(mode,run_id):
    A=module('_tach_assets','scripts/game/instruments/unreal_assets.py')
    S=module('_tach_scene','scripts/game/instruments/unreal_scene.py')
    N=module('_tach_nav','scripts/game/make_navigation_scene.py')
    O=module('_tach_world','scripts/game/assign_production_cockpit.py')
    A.require(mode in ('PREFLIGHT','IMPORT','APPLY','AUDIT'),'Unsupported operation')
    A.require(A.re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Fresh safe id required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Preserve previous run');run.mkdir(parents=True)
    report={'schema':'tachometer-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL',
            'mutation_started':False,'acceptance_eligible':False,'script_sha256':A.sha(__file__)}
    try:
        N.clean(U)
        A.require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        A.require(N.world(U).get_outermost().get_path_name()==S.MAP,'Load production map first')
        A.require(A.sha(SOURCE/'exports-1.json')==MANIFEST_SHA,'Export manifest changed')
        exports=json.loads((SOURCE/'exports-1.json').read_text())['exports']
        A.require({r['name'] for r in exports}=={'Panel','Needle_RPM'} and len(exports)==2,'Only two new meshes')
        for r in exports:
            A.require(A.sha(ROOT/r['file'])==r['sha256'] and A.sha(ROOT/r['expected_arrays'])==r['expected_arrays_sha256'],'Export changed')
        before=A.files();write(run/'content-before.json',before);allowed=set()
        if mode=='PREFLIGHT':
            report['maps']={}
            # Inspect every saved game map; no assets or scenes are saved.
            maps=sorted('/Game/'+p.relative_to(A.CONTENT).with_suffix('').as_posix() for p in (A.CONTENT/'SeaplaneVR/Maps').glob('*.umap'))
            for path in maps:
                N.clean(U);A.require(U.EditorLoadingAndSavingUtils.load_map(path) is not None,'Map load failed')
                actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
                        if a.get_components_by_class(U.SeaplaneInstrumentComponent)]
                rows=[]
                for actor in actors:rows.append(binding(A,S,actor,False))
                report['maps'][path]={'bindings':rows,'sha256':A.sha(A.CONTENT/(path[6:]+'.umap'))}
                if rows:write(run/(path.rsplit('/',1)[-1]+'.world.json'),O.observe(U,N))
            N.clean(U);U.EditorLoadingAndSavingUtils.load_map(S.MAP)
        elif mode=='IMPORT':
            I=A.module();target=A.CONTENT/DEST[6:]
            A.require(not target.exists() and not U.EditorAssetLibrary.list_assets(DEST,True,False),'New asset destination required')
            world_before=O.observe(U,N);write(run/'world-before.json',world_before)
            report['mutation_started']=True;report['meshes']={}
            for row in exports:
                override,settings=I.pipeline(ROOT/row['file'])
                task=I.task_for(ROOT/row['file'],override);task.set_editor_property('destination_path',DEST)
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                objects=list(task.get_objects())
                A.require(len(objects)==1 and isinstance(objects[0],U.StaticMesh) and objects[0].get_path_name()==DEST+'/'+row['name']+'.'+row['name'],'Unexpected import')
                mesh=objects[0]
                A.require([s['slot_name'] for s in I.common.material_slots(mesh)]==row['material_slots'],'Imported roles differ')
                for i,name in enumerate(row['material_slots']):mesh.set_material(i,U.load_asset('/Game/SeaplaneVR/Aircraft/CockpitClose_V1/'+name))
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
                report['meshes'][row['name']]=A.verify(mesh,row,I.common)
                A.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed')
                allowed.add(str((target/(row['name']+'.uasset')).relative_to(A.CONTENT)))
            world_after=O.observe(U,N);write(run/'world-after.json',world_after);N.C.equal(world_after,world_before,'Import world preservation')
        else:
            A.require(MAPS,'Pinned native map inventory required')
            pre=json.loads((ROOT/'gates/mcp'/PREFLIGHT/'result.json').read_text())
            A.require(pre['result']=='VERIFIED' and tuple(k for k,v in pre['maps'].items() if v['bindings'])==MAPS,'Pinned map set differs')
            I=A.module();report['meshes']={r['name']:A.verify(U.load_asset(DEST+'/'+r['name']),r,I.common) for r in exports}
            report['maps']={}
            for path in MAPS:
                file=A.CONTENT/(path[6:]+'.umap');name=path.rsplit('/',1)[-1]
                if mode=='APPLY':A.require(A.sha(file)==pre['maps'][path]['sha256'],'Map changed since inspection')
                N.clean(U);A.require(U.EditorLoadingAndSavingUtils.load_map(path) is not None,'Map load failed')
                actor=S.target();old_binding=binding(A,S,actor,mode=='AUDIT')
                world_before=O.observe(U,N);write(run/(name+'.before.json'),world_before)
                if mode=='APPLY':
                    A.require(run_id==APPLY,'Pinned apply run required')
                    N.C.equal(world_before,json.loads((ROOT/'gates/mcp'/PREFLIGHT/(name+'.world.json')).read_text()),'Preflight world')
                    shutil.copy2(file,run/(name+'.before.umap'));report['mutation_started']=True
                    panel=S.panel_for(actor)
                    c=ActorTools.add_component(panel,U.StaticMeshComponent.static_class(),'Needle_RPM')
                    c.set_editor_property('mobility',U.ComponentMobility.MOVABLE)
                    c.set_static_mesh(U.load_asset(DEST+'/Needle_RPM'))
                    c.set_collision_profile_name('NoCollision');c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
                    body=c.get_editor_property('body_instance');body.set_editor_property('auto_weld',False);c.set_editor_property('body_instance',body)
                    c.set_editor_property('component_tags',[U.Name('seaplane-instrument:RPM')])
                    row=next(r for r in exports if r['name']=='Needle_RPM')
                    c.set_editor_property('relative_location',U.Vector(*row['panel_relative_unreal_cm']))
                    c.set_editor_property('relative_rotation',U.Rotator(pitch=0,yaw=0,roll=0));c.set_editor_property('relative_scale3d',U.Vector(1,1,1))
                    c.set_hidden_in_game(True)
                    S.panel_for(S.target()).set_static_mesh(U.load_asset(DEST+'/Panel'))
                new_binding=binding(A,S,S.target(),True)
                world_after=O.observe(U,N);write(run/(name+'.after.json'),world_after)
                N.C.equal(invariant(world_before,new_binding),invariant(world_after,new_binding),'World outside new RPM component and Panel reference')
                if mode=='APPLY':
                    A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),path),'Map save failed')
                    allowed.add(str(file.relative_to(A.CONTENT)))
                else:
                    applied=json.loads((ROOT/'gates/mcp'/APPLY/'result.json').read_text())
                    A.require(applied['result']=='SAVED_VERIFIED' and A.sha(file)==applied['maps'][path]['sha256'],'Saved map differs')
                    N.C.equal(world_after,json.loads((ROOT/'gates/mcp'/APPLY/(name+'.after.json')).read_text()),'Fresh saved world')
                report['maps'][path]={'binding':new_binding,'sha256':A.sha(file)}
            N.clean(U);U.EditorLoadingAndSavingUtils.load_map(S.MAP)
        N.clean(U);after=A.files();write(run/'content-after.json',after)
        A.require({k:v for k,v in before.items() if k not in allowed}=={k:v for k,v in after.items() if k not in allowed},'Unrelated saved Content changed')
        report.update(result='SAVED_VERIFIED' if mode in ('IMPORT','APPLY') else 'VERIFIED',protected_unchanged=True,
                      content_packages=len(after),allowed_content_changes=sorted(allowed),manifest_sha256=MANIFEST_SHA)
    except Exception as error:report.update(error=str(error),traceback=traceback.format_exc())
    write(run/'result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Tachometer failed')+'; receipt '+str(run/'result.json'))
    return json.dumps(report)
