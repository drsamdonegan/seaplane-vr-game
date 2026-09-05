"""Fixed production instrument attachment via Unreal MCP; full world preservation."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import traceback
import unreal as U
from editor_toolset.toolsets.actor import ActorTools

ROOT=Path(__file__).resolve().parents[3]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
MAP_FILE=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
OLD_MAP_SHA='466e7f6de1dbe01187c04c4d546ed13b16f31c13d4928cc766255ca051d6e2c5'
OLD_PANEL='/Game/SeaplaneVR/Aircraft/CockpitClose_V1/Panel.Panel'
NAMES=('Airspeed','Altitude','VerticalSpeed','Heading','Sideslip')


def module(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value


def target():
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
    matches=[a for a in actors if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
    if len(matches)!=1 or not isinstance(matches[0],U.SeaplaneJourneyAircraft): raise RuntimeError('One production aircraft required')
    return matches[0]


def panel_for(actor):
    matches=[c for c in actor.get_components_by_class(U.StaticMeshComponent)
             if 'seaplane-part:Panel' in [str(t) for t in c.get_editor_property('component_tags')]]
    if len(matches)!=1: raise RuntimeError('One existing Panel required')
    return matches[0]


def xyz(value): return [float(value.x),float(value.y),float(value.z)]


def verify(A, exports, present):
    actor=target();panel=panel_for(actor)
    A.require(panel.get_attach_parent()==actor.get_editor_property('physics_body'),'Panel parent changed')
    A.require(max(abs(a-b) for a,b in zip(xyz(panel.get_editor_property('relative_location')),[160,0,69.99999904632568]))<.001,'Panel pivot changed')
    rot=panel.get_editor_property('relative_rotation')
    A.require(max(abs(rot.pitch),abs(rot.yaw),abs(rot.roll))<.001 and xyz(panel.get_editor_property('relative_scale3d'))==[1,1,1],'Panel basis changed')
    expected=A.DEST+'/Panel.Panel' if present else OLD_PANEL
    A.require(panel.get_editor_property('static_mesh').get_path_name()==expected,'Unexpected Panel mesh')
    A.require(not list(panel.get_editor_property('override_materials')),'Panel material override unexpected')
    components=list(actor.get_components_by_class(U.ActorComponent))
    instruments={}
    for c in components:
        tags=[str(t) for t in c.get_editor_property('component_tags') if str(t).startswith('seaplane-instrument:')]
        if tags:
            A.require(len(tags)==1 and tags[0] not in instruments,'Ambiguous instrument tags')
            instruments[tags[0]]=c
    presenters=list(actor.get_components_by_class(U.SeaplaneInstrumentComponent))
    if not present:
        A.require(not instruments and not presenters,'Instrument components already exist')
        return {'actor':actor.get_path_name(),'panel':panel.get_path_name(),'added_paths':[]}
    A.require(set(instruments)=={'seaplane-instrument:'+n for n in NAMES+('DataFlag',)},'Exact six instrument mesh tags required')
    A.require(len(presenters)==1,'One native instrument presenter required')
    rows={}
    for name in NAMES+('DataFlag',):
        c=instruments['seaplane-instrument:'+name]
        meshname='InstrumentDataFlag' if name=='DataFlag' else 'Needle_'+name
        row=next(r for r in exports if r['name']==meshname)
        A.require(isinstance(c,U.StaticMeshComponent) and c.get_attach_parent()==panel,'Instrument parent differs')
        A.require(c.get_editor_property('static_mesh').get_path_name()==A.DEST+'/'+meshname+'.'+meshname,'Instrument mesh differs')
        A.require(max(abs(a-b) for a,b in zip(xyz(c.get_editor_property('relative_location')),row['panel_relative_unreal_cm']))<.001,'Instrument pivot differs')
        rot=c.get_editor_property('relative_rotation');body=c.get_editor_property('body_instance')
        A.require(max(abs(rot.pitch),abs(rot.yaw),abs(rot.roll))<.001 and xyz(c.get_editor_property('relative_scale3d'))==[1,1,1],'Needle rest basis differs')
        A.require(c.get_editor_property('mobility')==U.ComponentMobility.MOVABLE and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
                  and not body.get_editor_property('simulate_physics') and not body.get_editor_property('auto_weld'),'Nonphysical needle contract differs')
        rows[name]={'component':c.get_path_name(),'parent':c.get_attach_parent().get_path_name(),
                    'mesh':c.get_editor_property('static_mesh').get_path_name(),'relative_cm':xyz(c.get_editor_property('relative_location'))}
    return {'actor':actor.get_path_name(),'panel':panel.get_path_name(),'instruments':rows,
            'presenter':presenters[0].get_path_name(),
            'added_paths':[c.get_path_name() for c in instruments.values()]+[presenters[0].get_path_name()]}


def invariant(snapshot,binding):
    result=deepcopy(snapshot)
    components=result['actors'][binding['actor']]['components']
    for path in binding['added_paths']: components.pop(path,None)
    for key in ('mesh','materials'): components[binding['panel']][key]='reviewed_panel_derivative'
    return result


def main(mode,run_id):
    A=module('_instrument_scene_assets','scripts/game/instruments/unreal_assets.py')
    A.require(mode in ('PREFLIGHT','APPLY','AUDIT'),'Unsupported scene operation')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Safe fresh run id required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Preserve previous scene run');run.mkdir(parents=True)
    report={'schema':'instrument-scene-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'acceptance_eligible':False}
    try:
        N=module('_instrument_nav','scripts/game/make_navigation_scene.py')
        O=module('_instrument_observer','scripts/game/assign_production_cockpit.py')
        N.clean(U)
        A.require(N.world(U).get_outermost().get_path_name()==MAP,'Load production map first')
        A.require(A.sha(A.SOURCE/A.MANIFEST_NAME)==A.MANIFEST_SHA,'Instrument source changed')
        exports=json.loads((A.SOURCE/A.MANIFEST_NAME).read_text())['exports']
        I=A.module()
        for row in exports: A.verify(U.load_asset(A.DEST+'/'+row['name']),row,I.common)
        before=O.observe(U,N)
        (run/'world-before.json').write_text(json.dumps(before,indent=2)+'\n')
        protected=A.files();map_key=str(MAP_FILE.relative_to(A.CONTENT));protected.pop(map_key)
        (run/'protected-before.json').write_text(json.dumps(protected,indent=2)+'\n')
        binding=verify(A,exports,mode=='AUDIT')
        report['before_binding']=binding
        report['map_sha256_before']=A.sha(MAP_FILE)
        if mode!='AUDIT': A.require(A.sha(MAP_FILE)==OLD_MAP_SHA,'Production baseline map changed')
        if mode=='APPLY':
            shutil.copy2(MAP_FILE,run/'L_IslandJourney_V1.before.umap')
            report['mutation_started']=True
            # Reacquire the actor/Panel after every SubobjectDataSubsystem edit;
            # construction can invalidate earlier component wrappers.
            for name in NAMES+('DataFlag',):
                panel=panel_for(target())
                meshname='InstrumentDataFlag' if name=='DataFlag' else 'Needle_'+name
                row=next(r for r in exports if r['name']==meshname)
                c=ActorTools.add_component(panel,U.StaticMeshComponent.static_class(),meshname)
                c.set_editor_property('mobility',U.ComponentMobility.MOVABLE)
                c.set_static_mesh(U.load_asset(A.DEST+'/'+meshname))
                c.set_collision_profile_name('NoCollision')
                c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
                body=c.get_editor_property('body_instance')
                body.set_editor_property('auto_weld',False)
                c.set_editor_property('body_instance',body)
                c.set_editor_property('component_tags',[U.Name('seaplane-instrument:'+name)])
                c.set_editor_property('relative_location',U.Vector(*row['panel_relative_unreal_cm']))
                c.set_editor_property('relative_rotation',U.Rotator(pitch=0,yaw=0,roll=0))
                c.set_editor_property('relative_scale3d',U.Vector(1,1,1))
                c.set_hidden_in_game(name!='DataFlag')
            ActorTools.add_component(target(),U.SeaplaneInstrumentComponent.static_class(),'FlightInstruments')
            panel_for(target()).set_static_mesh(U.load_asset(A.DEST+'/Panel'))
            binding=verify(A,exports,True)
        report['binding']=binding
        after=O.observe(U,N)
        (run/'world-after.json').write_text(json.dumps(after,indent=2)+'\n')
        if mode=='APPLY': N.C.equal(invariant(after,binding),invariant(before,binding),'World outside seven additions and Panel reference')
        else: N.C.equal(after,before,'Read-only world')
        if mode=='APPLY':
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),MAP),'Production map save failed')
        final=A.files();final.pop(map_key)
        A.require(final==protected,'Other saved Content changed')
        N.clean(U)
        report.update(result='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED',protected_unchanged=True,
                      map_sha256_after=A.sha(MAP_FILE),script_sha256=A.sha(__file__))
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    A.require(report['result']!='FAIL',report.get('error','scene operation failed')+'; receipt '+str(run/'result.json'))
    return json.dumps(report)
