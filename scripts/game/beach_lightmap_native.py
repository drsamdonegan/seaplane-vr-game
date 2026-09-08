"""Serial unbound four-LOD beach pilot; production geometry and bindings are protected."""
from pathlib import Path
import json,gzip,os,re,traceback
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
DEST='/Game/SeaplaneVR/Environment/LightmapPilot_V1'
NAME='SM_NAV_Beach'
PATH=DEST+'/'+NAME
ORIGINAL='/Game/SeaplaneVR/Island/NavRuntime_V1/'+NAME
PACKAGE='SeaplaneVR/Environment/LightmapPilot_V1/'+NAME+'.uasset'
BASE=ROOT/'gates/mcp/lightmap-allocation-close-1'
SOURCE=ROOT/'artifacts/environment/beach-lightmap-uv-v1'
COUNTS=[47441,23719,11859,4743]

def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m

def main(mode,run_id):
    W=module('_beach_lm_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_beach_lm_facts','cliff_lightmap_native.py');L=module('_beach_lm_read','cliff_lightmap_lods_native.py')
    S.require(mode in ['INSPECT','IMPORT','SAVE','CLOSE']+['READ_'+str(i) for i in range(4)]+['BASE_'+str(i) for i in range(4)],'Fixed operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe ID');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),production_bound=False)
    try:
        pins=S.read(BASE/'result.json')['packages'];expected=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
        before=O.observe(U,N);S.compare_world(before,expected,N.C);current=A.packages()
        S.require(all(current.get(k)==v for k,v in pins.items()) and set(current)-set(pins)<={PACKAGE},'Production packages changed')
        if PACKAGE in current:
            saved=S.read(ROOT/'gates/mcp/beach-lm-save-1/result.json');S.require(current[PACKAGE]==saved['packages'][PACKAGE],'Saved pilot changed')
        dirty_allowed={PATH} if mode.startswith(('READ_','BASE_')) or mode=='SAVE' else set()
        S.require(set(O.dirty_package_names(U))<=dirty_allowed,'Unexpected initial dirty packages')
        original=U.load_asset(ORIGINAL);S.require(isinstance(original,U.StaticMesh),'Original required')
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);r['original']=C.facts(original)
        r['original_screens']=list(sub.get_lod_screen_sizes(original))
        S.require(r['original']['triangles']==COUNTS and r['original']['uv_channels']==[2]*4,'Inspected source topology required')
        if mode=='INSPECT':
            S.require(not U.EditorAssetLibrary.does_asset_exist(PATH) and PACKAGE not in current,'New pilot only')
        if mode=='IMPORT':
            inspection=S.read(ROOT/'gates/mcp/beach-lm-inspect-1/result.json')
            S.require(inspection['result']=='BEACH_LIGHTMAP_INSPECT_PASS' and not U.EditorAssetLibrary.does_asset_exist(PATH),'Inspected empty path required')
            report=S.read(SOURCE/'fbx-verification.json');S.require(report['status']=='PASS' and len(report['lods'])==4,'All verified exports required')
            for row in report['lods']:S.require(S.sha(SOURCE/'export'/(row['name']+'.fbx'))==row['fbx_sha256'],'Verified FBX changed')
            I=module('_beach_lm_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
            file=SOURCE/'export'/(NAME+'.fbx');override,settings=I.pipeline(file)
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1,'Exactly one imported asset');mesh=U.load_asset(task.imported_object_paths[0])
            S.require(isinstance(mesh,U.StaticMesh) and mesh.get_path_name()==PATH+'.'+NAME and mesh.get_num_lods()==1,'Imported identity required')
            for lod in range(1,4):S.require(sub.import_lod(mesh,lod,str(SOURCE/'export'/(NAME+'_LOD'+str(lod)+'.fbx')))==lod,'Authored LOD import failed')
            for lod in range(4):
                build=sub.get_lod_build_settings(mesh,lod);build.generate_lightmap_u_vs=False;build.recompute_normals=False;build.recompute_tangents=False;build.use_full_precision_u_vs=True
                sub.set_lod_build_settings(mesh,lod,build)
                for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
            S.require(sub.set_lod_screen_sizes(mesh,r['original_screens']),'Original LOD screens required')
            mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',2048)
        if mode!='INSPECT':
            mesh=U.load_asset(PATH);S.require(isinstance(mesh,U.StaticMesh),'Pilot required');r['pilot']=C.facts(mesh)
            S.require(r['pilot']['triangles']==COUNTS and r['pilot']['uv_channels']==[3]*4,'Four exact LODs required')
            S.require(r['pilot']['lightmap_channel']==2 and r['pilot']['lightmap_resolution']==2048,'Provisional source allocation required')
            S.require(all(not x['generate_lightmap_u_vs'] and not x['recompute_normals'] and not x['recompute_tangents'] and x['use_full_precision_u_vs'] for x in r['pilot']['build']),'Source basis/UV contract required')
            if mode.startswith(('READ_','BASE_')):
                lod=int(mode[-1]);target=original if mode.startswith('BASE_') else mesh
                r.update(L.read_lod(target,lod,out,S,F,sub.get_num_uv_channels(target,lod)));r.update(lod=lod,read_mesh=target.get_path_name())
            if mode=='SAVE':
                host=S.read(ROOT/'gates/beach-lightmap-native/integration.json');S.require(host['status']=='PASS' and len(host['lods'])==4,'Complete host integration required')
                for row in host['lods']:
                    receipt=S.read(ROOT/'gates/mcp'/row['run']/'result.json')
                    S.require(receipt['source_sha256']==row['source_sha256'] and receipt['render_sha256']==row['render_sha256'],'Readback evidence changed')
                S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit pilot save failed')
        after=O.observe(U,N);S.compare_world(after,before,N.C);current=A.packages()
        S.require(all(current.get(k)==v for k,v in pins.items()) and set(current)-set(pins)<={PACKAGE},'Unexpected saved changes')
        if mode in ['INSPECT','IMPORT']:S.require(current==pins,'No implicit saves')
        dirty=O.dirty_package_names(U);S.require(set(dirty)<=({PATH} if mode.startswith(('READ_','BASE_')) or mode=='IMPORT' else set()),'Unexpected final dirt')
        F.world_file(out/'world-after.json.gz',after);r.update(result='BEACH_LIGHTMAP_'+mode+'_PASS',actors=len(after['actors']),packages=current,dirty=dirty)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    if mode=='CLOSE' and r['result'].endswith('_PASS'):U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in r.items() if k!='packages'})
