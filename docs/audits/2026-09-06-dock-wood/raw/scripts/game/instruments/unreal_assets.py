"""Fixed seven-mesh import/audit, invoked through the project Unreal MCP toolset."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[3]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
SOURCE=ROOT/'artifacts/aircraft/instruments-v1/cycle-1'
DEST='/Game/SeaplaneVR/Aircraft/Instruments_V1'
MANIFEST_NAME='exports-2.json'
MANIFEST_SHA='8533ab600d1311291a5f021ebaaacdfc91417d38bfe959c9ced28281c3b733af'
NAMES={'Panel','Needle_Airspeed','Needle_Altitude','Needle_VerticalSpeed','Needle_Heading','Needle_Sideslip','InstrumentDataFlag'}


def require(value, message):
    if not value: raise RuntimeError(message)


def sha(path):
    with Path(path).open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()


def module():
    path=ROOT/'scripts/game/import_cockpit_close.py'
    spec=importlib.util.spec_from_file_location('_instrument_import_helpers',path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


def files(exclude_destination=False):
    target=CONTENT/DEST[6:]
    return {str(p.relative_to(CONTENT)):sha(p) for p in sorted(CONTENT.rglob('*'))
            if p.suffix in ('.uasset','.umap','.ubulk','.uexp') and p.is_file()
            and (not exclude_destination or not p.is_relative_to(target))}


def verify(mesh,row,common):
    require(isinstance(mesh,U.StaticMesh),'Missing static mesh '+row['name'])
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    bounds=common.mesh_bounds(mesh)
    collision=common.collision_facts(mesh)
    require(mesh.get_num_lods()==1 and mesh.get_num_triangles(0)==row['triangles'],'LOD/triangle count differs')
    require(mesh.get_num_sections(0)==row['used_sections'],'Section count differs')
    require(collision['simple_count']==0,'Unexpected simple collision')
    require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
    require(mesh.get_num_tex_coords(0)==row['uv_channels']==1,'Expected the authored metric UV channel')
    for actual,wanted in zip((bounds['min_cm'],bounds['max_cm']),row['bounds_unreal_cm']):
        require(max(abs(a-b) for a,b in zip(actual,wanted))<.015,'Wrong part-local centimetre bounds')
    slots=common.material_slots(mesh)
    require([s['slot_name'] for s in slots]==row['material_slots'],'Material slot names/order differ')
    materials=[]
    for i,name in enumerate(row['material_slots']):
        expected='/Game/SeaplaneVR/Aircraft/CockpitClose_V1/'+name+'.'+name
        require(mesh.get_material(i).get_path_name()==expected,'Wrong cockpit role material')
        materials.append(expected)
    for i in range(mesh.get_num_sections(0)):
        require(not sub.is_section_collision_enabled(mesh,0,i),'Visual section collision enabled')
    return {'path':mesh.get_path_name(),'triangles':int(mesh.get_num_triangles(0)),
            'uv_channels':int(mesh.get_num_tex_coords(0)),'uv_contract':row['uv_contract'],
            'bounds_cm':bounds,'collision':collision,'materials':materials,
            'exact_native_corner_correspondence':'UNVERIFIED'}


def main(mode, run_id):
    require(mode in ('IMPORT','AUDIT'),'Unsupported operation')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Fresh safe run id required')
    run=ROOT/'gates/mcp'/run_id
    require(not run.exists(),'Preserve earlier run')
    run.mkdir(parents=True)
    report={'schema':'instrument-assets-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','acceptance_eligible':False,'mutation_started':False}
    try:
        require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        I=module()
        require(not I.dirty() and not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(),'Clean stopped editor required')
        require(sha(SOURCE/MANIFEST_NAME)==MANIFEST_SHA,'Export manifest changed')
        exports=json.loads((SOURCE/MANIFEST_NAME).read_text())['exports']
        require({r['name'] for r in exports}==NAMES and len(exports)==7,'Exact seven visual meshes required')
        for row in exports:
            require(sha(ROOT/row['file'])==row['sha256'],'FBX source changed')
            require(sha(ROOT/row['expected_arrays'])==row['expected_arrays_sha256'],'Geometry record changed')
        before=files(True)
        (run/'protected-before.json').write_text(json.dumps(before,indent=2)+'\n')
        asset_paths=sorted(str(p).split('.')[0] for p in U.EditorAssetLibrary.list_assets(DEST,True,False))
        if mode=='IMPORT':
            require(not asset_paths and not (CONTENT/DEST[6:]).exists(),'Destination must be new')
            for name in {name for row in exports for name in row['material_slots']}:
                require(U.load_asset('/Game/SeaplaneVR/Aircraft/CockpitClose_V1/'+name) is not None,'Missing cockpit material')
            report['mutation_started']=True
            for row in exports:
                override,settings=I.pipeline(ROOT/row['file'])
                task=I.task_for(ROOT/row['file'],override)
                task.set_editor_property('destination_path',DEST)
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                objects=list(task.get_objects())
                require(len(objects)==1 and isinstance(objects[0],U.StaticMesh),'Expected one completed import mesh')
                mesh=objects[0]
                require(mesh.get_path_name()==DEST+'/'+row['name']+'.'+row['name'],'Import destination/name differs')
                slots=I.common.material_slots(mesh)
                require([s['slot_name'] for s in slots]==row['material_slots'],'Imported role names differ')
                for i,name in enumerate(row['material_slots']):
                    mesh.set_material(i,U.load_asset('/Game/SeaplaneVR/Aircraft/CockpitClose_V1/'+name))
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                for i in range(mesh.get_num_sections(0)): sub.enable_section_collision(mesh,False,0,i)
                verify(mesh,row,I.common)
                require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed '+row['name'])
        report['meshes']={r['name']:verify(U.load_asset(DEST+'/'+r['name']),r,I.common) for r in exports}
        asset_paths=sorted(str(p).split('.')[0] for p in U.EditorAssetLibrary.list_assets(DEST,True,False))
        require(asset_paths==sorted(DEST+'/'+n for n in NAMES),'Destination inventory differs')
        require(files(True)==before,'Protected Content changed')
        require(not I.dirty(),'Unexpected unsaved packages')
        report.update(result='SAVED_VERIFIED' if mode=='IMPORT' else 'AUDITED',protected_unchanged=True,
            manifest_sha256=MANIFEST_SHA,script_sha256=sha(__file__),pipeline_helper_sha256=sha(ROOT/'scripts/game/import_cockpit_close.py'),
            saved_assets={p.name:sha(p) for p in (CONTENT/DEST[6:]).glob('*.uasset')})
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    require(report['result']!='FAIL',report.get('error','instrument operation failed')+'; receipt '+str(run/'result.json'))
    return json.dumps(report)
