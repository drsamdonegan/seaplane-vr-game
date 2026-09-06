"""Unreal MCP: apply the verified wood to exactly13 existing render components."""
from pathlib import Path
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT/'unreal/SeaplaneVR/Content'
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
BASE_SHA = '4549fc4516e0c5a985c608350e5bc3bce9c311fdcc060fd123c3ebabd33c7d9c'
ASSET_AUDIT = 'p3-dock-wood-audit-1'
PREFLIGHT = 'p3-dock-scene-preflight-1'
APPLY = 'p3-dock-scene-apply-1'
TIMBER = '/Game/Generated/Island/Materials/M_Island_Timber.M_Island_Timber'


def module(name, relative):
    spec=importlib.util.spec_from_file_location(name, ROOT/relative)
    value=importlib.util.module_from_spec(spec); spec.loader.exec_module(value); return value


def main(mode, run_id):
    A=module('_dock_assets','scripts/game/instruments/unreal_assets.py')
    N=module('_dock_nav','scripts/game/make_navigation_scene.py')
    O=module('_dock_observe','scripts/game/assign_production_cockpit.py')
    C=module('_dock_profile','scripts/game/dock_wood_profile.py')
    A.require(mode in ('PREFLIGHT','APPLY','AUDIT','RESTORE_VIEW'), 'Unsupported fixed mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Unique safe run required')
    run=ROOT/'gates/mcp'/run_id; A.require(not run.exists(),'Retain earlier evidence'); run.mkdir(parents=True)
    report={'schema':'dock-wood-scene-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'whole_game_acceptance':False,'map':MAP}
    def write(name,value): (run/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    def load(name): return json.loads((ROOT/'gates/mcp'/name/'result.json').read_text(encoding='utf-8'))
    try:
        N.clean(U); world=N.world(U)
        A.require(world.get_outermost().get_path_name()==MAP,'Exact production map required')
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()
                  ==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem)
        A.require(not editor.is_in_play_in_editor(),'Stop PIE first')
        report['game_view_before']=bool(editor.editor_get_game_view())
        source_paths=[Path(__file__), ROOT/'scripts/game/import_dock_wood.py', ROOT/'scripts/game/dock_wood_profile.py',
                      ROOT/'scripts/game/assign_production_cockpit.py', ROOT/'scripts/game/make_navigation_scene.py',
                      ROOT/'scripts/game/navigation_scene_contract.py',
                      ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
        report['input_sha256']={str(p.relative_to(ROOT)):A.sha(p) for p in source_paths}
        if mode=='RESTORE_VIEW':
            editor.editor_set_game_view(load(PREFLIGHT)['game_view_before'])
            report.update(result='VIEW_RESTORED',game_view_after=bool(editor.editor_get_game_view()))
        else:
            assets=json.loads((ROOT/'gates/mcp'/ASSET_AUDIT/'builder.json').read_text(encoding='utf-8'))
            A.require(assets['result']=='AUDIT_NOOP_GRAPH_VERIFIED' and assets['ok'] is True,'Fresh saved wood proof required')
            for file,digest in assets['final_files'].items():
                A.require(A.sha(CONTENT/C.DEST[6:]/file)==digest,'Saved wood changed: '+file)
            profile=C.validate(ROOT); wanted=profile['mapping']
            protected=A.files(); map_rel=str(Path(MAP[6:]+'.umap'))
            report['map_sha256_before']=A.sha(CONTENT/map_rel)
            if mode in ('PREFLIGHT','APPLY'):
                A.require(report['map_sha256_before']==BASE_SHA,'Baseline map changed')
            before=O.observe(U,N); write('before.json',before)
            actual={}
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                for component in actor.get_components_by_class(U.StaticMeshComponent):
                    names=[str(t)[len('navruntime-part:'):] for t in component.get_editor_property('component_tags')
                           if str(t).startswith('navruntime-part:')]
                    for name in names:
                        if name in wanted:
                            A.require(name not in actual,'Duplicate dock render part: '+name)
                            actual[name]=component
            A.require(set(actual)==set(wanted) and len(actual)==13,'Exact13 render components required')
            changes=[]
            for name,component in sorted(actual.items()):
                A.require(component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
                          and not component.is_simulating_physics(),'Render-only dock component required')
                scale=component.get_component_transform().scale3d
                A.require(max(abs(v-1) for v in (scale.x,scale.y,scale.z))<1e-5,'Unit component-local wood scale required')
                path=C.DEST+'/'+wanted[name]['material']+'.'+wanted[name]['material']
                expected=path if mode=='AUDIT' else TIMBER
                A.require(component.get_num_materials()==1 and component.get_material(0).get_path_name()==expected,
                          'Unexpected dock material: '+name)
                changes.append({'name':name,'component':component.get_path_name(),'before':expected,'after':path})
            report['assignments']=changes
            if mode=='APPLY':
                A.require(run_id==APPLY and load(PREFLIGHT)['result']=='PREFLIGHT_PASS','Pinned successful preflight required')
                report['mutation_started']=True
                for change in changes:
                    material=U.load_asset(change['after']); A.require(material is not None,'Missing wood material')
                    actual[change['name']].set_material(0,material)
                    A.require(actual[change['name']].get_material(0)==material,'Native material setter readback failed')
            after=O.observe(U,N); write('after.json',after)
            normalized=json.loads(json.dumps(after))
            if mode=='APPLY':
                for change in changes:
                    parent=actual[change['name']].get_owner().get_path_name()
                    for key in ('materials','override_materials'):
                        normalized['actors'][parent]['components'][change['component']][key]=before['actors'][parent]['components'][change['component']][key]
            N.C.equal(normalized,before,'Full world outside material assignments')
            if mode=='APPLY':
                A.require(U.EditorLoadingAndSavingUtils.save_map(world,MAP),'Explicit map save failed')
            if mode=='AUDIT':
                applied=load(APPLY)
                A.require(applied['result']=='SAVED_VERIFIED' and applied['pid']!=os.getpid(),'Fresh separate editor required')
                A.require(report['map_sha256_before']==applied['map_sha256_after'],'Saved map bytes differ')
                previous=json.loads((ROOT/'gates/mcp'/APPLY/'after.json').read_text(encoding='utf-8'))
                N.C.equal(after,previous,'Fresh complete saved wood scene')
            current=A.files()
            A.require({p:h for p,h in protected.items() if p!=map_rel}=={p:h for p,h in current.items() if p!=map_rel},
                      'Other Content changed')
            N.clean(U)
            editor.editor_set_game_view(True)
            A.require(editor.editor_get_game_view(),'Game View failed')
            report.update(result={'PREFLIGHT':'PREFLIGHT_PASS','APPLY':'SAVED_VERIFIED','AUDIT':'FRESH_VERIFIED'}[mode],
                          map_sha256_after=A.sha(CONTENT/map_rel),protected_unchanged=True,game_view_after=True,
                          limits=['Materials only; no collision, geometry, route, shader cost or PSVR2 acceptance.'])
        A.require(all(A.sha(ROOT/p)==h for p,h in report['input_sha256'].items()), 'Scene authoring sources changed')
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    write('result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Wood scene failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
