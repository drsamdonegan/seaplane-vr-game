"""Fixed Unreal MCP control2: match the backing material, inspect pixels, restore."""
from pathlib import Path
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
MAP_SHA='91038c1c25f7949ea5dab32387716957440834c92b68ed5bb50577de768f3625'
BEGIN='p3-water-backing-begin-2'
MATERIALS='/Game/SeaplaneVR/Environment/Materials/'
ORIGINAL=MATERIALS+'MI_DeepOcean.MI_DeepOcean'
MATCHED=MATERIALS+'MI_Sand_Island.MI_Sand_Island'


def module(name, relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value


def main(mode,run_id):
    A=module('_backing_assets','scripts/game/instruments/unreal_assets.py')
    N=module('_backing_nav','scripts/game/make_navigation_scene.py')
    O=module('_backing_observer','scripts/game/assign_production_cockpit.py')
    A.require(mode in ('BEGIN','MATCH','RESTORE','FINISH'),'Unsupported fixed control mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Unique safe run required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Retain prior evidence');run.mkdir(parents=True)
    report={'schema':'water-backing-control2-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'whole_game_acceptance':False}
    write=lambda name,data:(run/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    read=lambda path:json.loads(path.read_text(encoding='utf-8'))
    try:
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem)
        A.require(not editor.is_in_play_in_editor(),'Stop PIE first')
        world=N.world(U);A.require(world.get_outermost().get_path_name()==MAP,'Exact production map required')
        A.require(A.sha(A.CONTENT/(MAP[6:]+'.umap'))==MAP_SHA,'Saved production map changed')
        dirty=lambda:sorted({p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())})
        A.require(set(dirty())<={MAP},'Unexpected dirty content')
        sources=[Path(__file__),ROOT/'scripts/game/assign_production_cockpit.py',ROOT/'scripts/game/make_navigation_scene.py',
                 ROOT/'scripts/game/navigation_scene_contract.py',ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
        report['source_sha256']={p.relative_to(ROOT).as_posix():A.sha(p) for p in sources}
        owners=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='GEN_DeepOcean']
        A.require(len(owners)==1,'Unique observed backing required')
        actor=owners[0];components=actor.get_components_by_class(U.StaticMeshComponent)
        A.require(len(components)==1,'Expected single backing render component');component=components[0]
        A.require(component.static_mesh.get_path_name()=='/Engine/BasicShapes/Plane.Plane','Backing geometry changed')
        A.require(component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not component.is_simulating_physics(),'Render-only backing required')
        A.require(component.get_num_materials()==1,'Single material slot required')
        current=component.get_material(0).get_path_name()
        report.update(component=component.get_path_name(),material_before=current,game_view_before=bool(editor.editor_get_game_view()),dirty_before=dirty())
        before=O.observe(U,N);write('before.json',before)
        if mode=='BEGIN':
            A.require(run_id==BEGIN and current==ORIGINAL and not dirty(),'Clean original baseline required')
            report['content_sha256']=A.files()
            raw=U.SystemLibrary.get_console_variable_string_value('r.VertexFoggingForOpaque')
            typed=U.SystemLibrary.get_console_variable_int_value('r.VertexFoggingForOpaque')
            A.require(raw in ('0','1') and int(raw)==typed,'Native opaque fog CVar read is unavailable/inconsistent')
            report['opaque_vertex_fog']={'native_string':raw,'native_int':typed,'read_only':True}
            material=U.load_asset(MATERIALS+'M_Water_Island')
            report['surface_fog']={key:bool(material.get_editor_property(key)) for key in ('bComputeFogPerPixel','bUseTranslucencyVertexFog','bApplyCloudFogging')}
            A.require(report['surface_fog']=={'bComputeFogPerPixel':True,'bUseTranslucencyVertexFog':True,'bApplyCloudFogging':False},'Surface fog correction changed')
            editor.editor_set_game_view(True)
            A.require(editor.editor_get_game_view(),'Game View enable failed')
        else:
            base=read(ROOT/'gates/mcp'/BEGIN/'result.json')
            A.require(base['result']=='BEGIN_VERIFIED' and base['pid']==os.getpid(),'Same active baseline editor required')
            A.require(base['source_sha256']==report['source_sha256'],'Sources changed during control')
            initial=read(ROOT/'gates/mcp'/BEGIN/'before.json')
            if mode=='MATCH':
                A.require(current==ORIGINAL,'Backing must start original')
                N.C.equal(before,initial,'Complete original world before material control')
                target=MATCHED
            else:
                A.require(current==(MATCHED if mode=='RESTORE' else ORIGINAL),'Unexpected control/restoration material')
                target=ORIGINAL
            report['mutation_started']=mode in ('MATCH','RESTORE')
            if report['mutation_started']:
                component.set_material(0,U.load_asset(target))
                A.require(component.get_material(0).get_path_name()==target,'Native slot setter failed')
            if mode=='FINISH':
                editor.editor_set_game_view(base['game_view_before'])
                A.require(editor.editor_get_game_view()==base['game_view_before'],'Game View restoration failed')
            after=O.observe(U,N);write('after.json',after)
            normalized=read(run/'after.json')
            if mode=='MATCH':
                for key in ('materials','override_materials'):
                    normalized['actors'][actor.get_path_name()]['components'][component.get_path_name()][key]=initial['actors'][actor.get_path_name()]['components'][component.get_path_name()][key]
            N.C.equal(normalized,initial,'Complete world outside the single backing material control')
            A.require(A.files()==base['content_sha256'],'Saved Content changed during unsaved control')
        A.require({p.relative_to(ROOT).as_posix():A.sha(p) for p in sources}==report['source_sha256'],'Source changed during call')
        report.update(result=mode+'_VERIFIED',material_after=component.get_material(0).get_path_name(),game_view_after=bool(editor.editor_get_game_view()),dirty_after=dirty(),saved=False)
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    write('result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Control failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
