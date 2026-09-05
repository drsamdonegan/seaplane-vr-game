"""Fixed Unreal MCP import, two-map assignment and fresh audit of three clearance meshes."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
BUNDLE=ROOT/'artifacts/navigation/gangway-clearance-v1/cycle-2'
MANIFEST_SHA='c5fea1faf4dd47a7db80578bbfd71ec9546e296ffbde891482124a0808375593'
MANIFEST=BUNDLE/'exports-3.json'
DEST='/Game/SeaplaneVR/Island/GangwayClearance_V1'
OLD='/Game/SeaplaneVR/Island/NavRuntime_V1'
NAMES=['SM_NAV_Dock_BoardingStep_Proposed','COLQ_SM_NAV_Dock_BoardingStep_Proposed','COLV_SM_NAV_Dock_BoardingStep_Proposed']
MAPS=['/Game/SeaplaneVR/Maps/L_IslandJourney_V1','/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture']
BASE=['494413d310db8fae4264edf704c8a40204eca6889697ee57178d10973e8ac5d3','934e2e11e6d5d1f490f74f04800b496394b21e9b90a1c8f2082834472a662e5c']
IMPORT='p2-clearance-import-2'
APPLY='p2-clearance-apply-1'

def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def load(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def package(path,extension='.uasset'): return CONTENT/(path[6:]+extension)
def reference(name,folder=DEST): return folder+'/'+name+'.'+name
def without_meshes(state,paths):
    value=deepcopy(state)
    for path in paths:
        rows=[r['components'][path] for r in value['actors'].values() if path in r['components']]
        assert len(rows)==1
        rows[0]['mesh']='three_reviewed_step_references'
    return value

def main(mode,run_id):
    A=module('_clearance_assets','instruments/unreal_assets.py')
    N=module('_clearance_scene','make_navigation_scene.py')
    O=module('_clearance_observe','assign_production_cockpit.py')
    I=module('_clearance_import','import_navigation_runtime.py')
    require=A.require
    require(mode in ('IMPORT','APPLY','AUDIT'),'Unsupported mode')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Safe unique run required')
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    report={'schema':'journey-gangway-fixture-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'whole_game_acceptance':False,'maps':{},'assets':{}}
    def write(name,value): (run/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    try:
        require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        N.clean(U)
        require(A.sha(MANIFEST)==MANIFEST_SHA,'Derivative manifest changed')
        source=load(MANIFEST)
        require(all(A.sha(BUNDLE/p)==h for p,h in source['sha256'].items()),'Derivative payload changed')
        require(set(source['assets'])==set(NAMES),'Exactly three step roles required')
        bound=[Path(__file__),MANIFEST,ROOT/'scripts/game/author_gangway_clearance.py',ROOT/'scripts/game/export_gangway_clearance.py',
               ROOT/'scripts/game/import_navigation_runtime.py',ROOT/'scripts/game/import_s21.py',
               ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
               ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        report['input_sha256']={str(p.relative_to(ROOT)):A.sha(p) for p in bound}
        before_files=A.files()
        if mode=='IMPORT':
            require(run_id==IMPORT,'Pinned import operation required')
            partial=load(ROOT/'gates/mcp/p2-clearance-import-1/result.json')
            require(partial['result']=='FAIL' and partial['error']=='No imported mesh'
                    and set(partial['assets'])=={NAMES[0]},'Exact failed collider export predecessor required')
            present=list(U.EditorAssetLibrary.list_assets(DEST,True,False) or [])
            require(present==[reference(NAMES[0])] and A.sha(package(DEST+'/'+NAMES[0]))==partial['assets'][NAMES[0]]['package_sha256'],
                    'Only the verified render partial may exist')
            I.common.DEST=DEST;I.common.DEST_DIR=str(package(DEST,''))
            report['mutation_started']=True
            for name in NAMES:
                old=U.load_asset(reference(name,OLD));require(isinstance(old,U.StaticMesh),'Original mesh missing')
                old_materials=[old.get_material(i) for i in range(len(old.get_editor_property('static_materials')))]
                row=source['assets'][name]
                if name==NAMES[0]:
                    facts=I.facts(U.load_asset(reference(name)),row,run_id)
                    facts.update(package_sha256=partial['assets'][name]['package_sha256'],action='preserved_verified_import1_render')
                    report['assets'][name]=facts
                    continue
                I.common.enable_interchange_fbx()
                override,settings=I.pipeline(BUNDLE/row['file'])
                paths=I.common.import_fbx(override)
                mesh=U.load_asset(reference(name));require(isinstance(mesh,U.StaticMesh) and paths,'No imported mesh')
                editor=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                build=editor.get_lod_build_settings(mesh,0)
                for key,value in {'use_full_precision_u_vs':True,'generate_lightmap_u_vs':False,
                                  'recompute_normals':False,'recompute_tangents':False}.items(): build.set_editor_property(key,value)
                editor.set_lod_build_settings(mesh,0,build)
                require(editor.set_lod_screen_sizes(mesh,[1.0]),'LOD threshold save failed')
                if row['role']=='render':
                    mesh.set_editor_property('light_map_coordinate_index',1)
                    require(len(mesh.get_editor_property('static_materials'))==len(old_materials),'Material slot count changed')
                    for i,material in enumerate(old_materials): mesh.set_material(i,material)
                else: mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed')
                facts=I.facts(mesh,row,run_id)
                facts.update(package_sha256=A.sha(package(DEST+'/'+name)),pipeline=settings)
                report['assets'][name]=facts
            allowed={str(package(DEST+'/'+n).relative_to(CONTENT)) for n in NAMES[1:]}
            report['result']='NATIVE_READBACK_PENDING_HOST_COMPARISON'
        else:
            imported=load(ROOT/'gates/mcp'/IMPORT/'result.json')
            host_path=ROOT/'gates/p2-gangway-clearance/corner-comparison.json'
            host=load(host_path)
            require(imported['result']=='NATIVE_READBACK_PENDING_HOST_COMPARISON' and host['result']=='PASS'
                    and host['import_sha256']==A.sha(ROOT/'gates/mcp'/IMPORT/'result.json')
                    and host['manifest_sha256']==MANIFEST_SHA,'Native corner correspondence required')
            report['input_sha256'][str(host_path.relative_to(ROOT))]=A.sha(host_path)
            for name in NAMES:
                file=package(DEST+'/'+name)
                require(A.sha(file)==imported['assets'][name]['package_sha256'],'Imported package changed')
                report['input_sha256'][str(file.relative_to(ROOT))]=A.sha(file)
                report['assets'][name]=I.facts(U.load_asset(reference(name)),source['assets'][name],run_id)
            previous=load(ROOT/'gates/mcp'/APPLY/'result.json') if mode=='AUDIT' else None
            if previous:
                require(previous['result']=='SAVED_VERIFIED' and previous['pid']!=os.getpid(),'Fresh editor after successful apply required')
            else: require(run_id==APPLY,'Pinned two-map assignment required')
            for index,map_path in enumerate(MAPS):
                require(A.sha(package(map_path,'.umap'))==(previous['maps'][map_path]['sha256'] if previous else BASE[index]),'Map baseline changed')
                require(U.EditorLoadingAndSavingUtils.load_map(map_path),'Map load failed');N.clean(U)
                world=N.world(U);before=O.observe(U,N);write('world-'+str(index)+'-before.json',before)
                actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
                gangways=[a for a in actors if isinstance(a,U.SeaplaneGangway)]
                require(len(gangways)==1,'Exactly one gangway required')
                gangway=gangways[0]
                parts=[gangway.get_editor_property(p) for p in ('boarding_step_render','boarding_step_query','boarding_step_vehicle')]
                for part,name in zip(parts,NAMES):
                    require(part.get_editor_property('static_mesh').get_path_name()==reference(name,DEST if previous else OLD),'Step role/version differs')
                if not previous:
                    report['mutation_started']=True
                    for part,name in zip(parts,NAMES): require(part.set_static_mesh(U.load_asset(reference(name))),'Mesh assignment failed')
                    require(U.EditorLoadingAndSavingUtils.save_map(world,map_path),'Map save failed')
                after=O.observe(U,N);write('world-'+str(index)+'-after.json',after)
                paths=[p.get_path_name() for p in parts]
                N.C.equal(without_meshes(before,paths),without_meshes(after,paths),'Complete world outside three step references')
                if previous:
                    expected=load(ROOT/'gates/mcp'/APPLY/('world-'+str(index)+'-after.json'))
                    N.C.equal(after,expected,'Fresh complete world')
                require(all(p.get_editor_property('static_mesh').get_path_name()==reference(n) for p,n in zip(parts,NAMES)),'Saved step references differ')
                report['maps'][map_path]={'sha256':A.sha(package(map_path,'.umap')),'actor_count':len(actors),'components':paths}
                N.clean(U)
            allowed={str(package(m,'.umap').relative_to(CONTENT)) for m in MAPS} if mode=='APPLY' else set()
            report.update(result='VERIFIED' if previous else 'SAVED_VERIFIED',map=MAPS[1],
                map_sha256=report['maps'][MAPS[1]]['sha256'],production_sha256=report['maps'][MAPS[0]]['sha256'])
        after_files=A.files()
        require({k:v for k,v in before_files.items() if k not in allowed}=={k:v for k,v in after_files.items() if k not in allowed},'Other Content changed')
        require(all(A.sha(ROOT/p)==h for p,h in report['input_sha256'].items()),'Operation inputs changed')
        N.clean(U);report['protected_unchanged']=True
    except Exception as error:
        report.update(result='FAIL',error=str(error),traceback=traceback.format_exc())
    write('result.json',report)
    require(report['result']!='FAIL',report.get('error','Clearance operation failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
