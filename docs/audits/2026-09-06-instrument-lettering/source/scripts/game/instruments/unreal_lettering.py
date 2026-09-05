"""One Panel derivative through Unreal MCP, with complete scene preservation."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'artifacts/aircraft/instruments-v1/cycle-2'
MANIFEST_SHA='76d4ddf622ddd2748fbee29b3115ecce1d621aef8255f7e9daa8cd776ab05e83'
DEST='/Game/SeaplaneVR/Aircraft/InstrumentLettering_V1'
OLD='/Game/SeaplaneVR/Aircraft/Instruments_V1/Panel.Panel'
NEW=DEST+'/Panel.Panel'
MAP_SHA='1124ae75d9b434a0dd13b3cbde94f808f663b3114a71d5e240ce1443c15d2212'
APPLY_RUN='p2-lettering-apply-1'


def module(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def main(mode,run_id):
    A=module('_lettering_assets','scripts/game/instruments/unreal_assets.py')
    S=module('_lettering_scene','scripts/game/instruments/unreal_scene.py')
    N=module('_lettering_nav','scripts/game/make_navigation_scene.py')
    O=module('_lettering_world','scripts/game/assign_production_cockpit.py')
    A.require(mode in ('PREFLIGHT','IMPORT','APPLY','AUDIT','ROLLBACK'),'Unsupported lettering operation')
    A.require(A.re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Safe fresh id required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Preserve previous run');run.mkdir(parents=True)
    report={'schema':'instrument-lettering-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'acceptance_eligible':False,'script_sha256':A.sha(__file__)}
    try:
        N.clean(U)
        A.require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        A.require(N.world(U).get_outermost().get_path_name()==S.MAP,'Production map required')
        A.require(A.sha(SOURCE/'exports-3.json')==MANIFEST_SHA,'Export manifest changed')
        exports=json.loads((SOURCE/'exports-3.json').read_text(encoding='utf-8'))['exports']
        A.require(len(exports)==1 and exports[0]['name']=='Panel','Only Panel may be imported')
        row=exports[0]
        for file,digest in ((row['file'],row['sha256']),(row['expected_arrays'],row['expected_arrays_sha256'])):
            A.require(A.sha(ROOT/file)==digest,'Export payload changed')
        I=A.module()
        actor=S.target();panel=S.panel_for(actor)
        expected=NEW if mode in ('AUDIT','ROLLBACK') else OLD
        A.require(panel.get_editor_property('static_mesh').get_path_name()==expected,'Unexpected current Panel')
        A.require(panel.get_attach_parent()==actor.get_editor_property('physics_body') and not list(panel.get_editor_property('override_materials')),'Panel attachment/material override differs')
        before=O.observe(U,N)
        (run/'world-before.json').write_text(json.dumps(before,indent=2)+'\n',encoding='utf-8')
        protected=A.files();map_key=str(S.MAP_FILE.relative_to(A.CONTENT));old_hash=A.sha(S.MAP_FILE)
        report['map_sha256_before']=old_hash
        report['actor']=actor.get_path_name();report['panel']=panel.get_path_name()
        target=A.CONTENT/DEST[6:]
        assets=sorted(str(p).split('.')[0] for p in U.EditorAssetLibrary.list_assets(DEST,True,False))
        if mode in ('PREFLIGHT','IMPORT','APPLY'):
            A.require(old_hash==MAP_SHA,'Production baseline differs')
        else:
            applied=json.loads((ROOT/'gates/mcp'/APPLY_RUN/'result.json').read_text(encoding='utf-8'))
            A.require(applied['result']=='SAVED_VERIFIED' and old_hash==applied['map_sha256_after'],'Applied baseline differs')
        if mode in ('PREFLIGHT','IMPORT'):
            A.require(not assets and not target.exists(),'New destination required')
            override,settings=I.pipeline(ROOT/row['file'])
            report['pipeline_settings']=settings
            task=I.task_for(ROOT/row['file'],override);task.set_editor_property('destination_path',DEST)
            if mode=='IMPORT':
                report['mutation_started']=True
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                objects=list(task.get_objects())
                A.require(len(objects)==1 and isinstance(objects[0],U.StaticMesh) and objects[0].get_path_name()==NEW,'One completed Panel import required')
                mesh=objects[0]
                A.require([s['slot_name'] for s in I.common.material_slots(mesh)]==row['material_slots'],'Role names/order differs')
                for i,name in enumerate(row['material_slots']):mesh.set_material(i,U.load_asset('/Game/SeaplaneVR/Aircraft/CockpitClose_V1/'+name))
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
                report['mesh']=A.verify(mesh,row,I.common)
                A.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Panel save failed')
        else:
            A.require(assets==[DEST+'/Panel'],'Only one derivative asset expected')
            report['mesh']=A.verify(U.load_asset(NEW),row,I.common)
        if mode in ('APPLY','ROLLBACK'):
            if mode=='APPLY':A.require(run_id==APPLY_RUN,'Pinned first apply run required')
            shutil.copy2(S.MAP_FILE,run/'L_IslandJourney_V1.before.umap')
            report['mutation_started']=True
            panel.set_static_mesh(U.load_asset(NEW if mode=='APPLY' else OLD))
        after=O.observe(U,N)
        (run/'world-after.json').write_text(json.dumps(after,indent=2)+'\n',encoding='utf-8')
        def outside_panel(world):
            copy=deepcopy(world)
            copy['actors'][report['actor']]['components'][report['panel']]['mesh']='reviewed_panel_mesh'
            return copy
        N.C.equal(outside_panel(after),outside_panel(before),'All world state except Panel mesh')
        if mode in ('APPLY','ROLLBACK'):
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),S.MAP),'Map save failed')
        after_files=A.files()
        allowed={map_key} if mode in ('APPLY','ROLLBACK') else set()
        if mode=='IMPORT':allowed.add(str((target/'Panel.uasset').relative_to(A.CONTENT)))
        A.require({k:v for k,v in after_files.items() if k not in allowed}=={k:v for k,v in protected.items() if k not in allowed},'Unrelated saved Content changed')
        N.clean(U)
        if mode=='AUDIT':
            applied_world=json.loads((ROOT/'gates/mcp'/APPLY_RUN/'world-after.json').read_text(encoding='utf-8'))
            N.C.equal(after,applied_world,'Fresh saved world')
        report.update(result='SAVED_VERIFIED' if mode in ('IMPORT','APPLY','ROLLBACK') else 'VERIFIED',
                      protected_unchanged=True,map_sha256_after=A.sha(S.MAP_FILE),
                      saved_panel_sha256=A.sha(target/'Panel.uasset') if (target/'Panel.uasset').exists() else None)
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    A.require(report['result']!='FAIL',report.get('error','Lettering operation failed')+'; receipt '+str(run/'result.json'))
    return json.dumps(report)
