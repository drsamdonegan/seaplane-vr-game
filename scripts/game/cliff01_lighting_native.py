"""Serial MCP native inspection/import/readback and bounded geometry-cost review."""
from pathlib import Path
import gzip,importlib.util,json,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff01-lighting-v1'
BASE=ROOT/'gates/mcp/beach-lm-scene-fresh-close-1'
ORIGINAL='/Game/SeaplaneVR/Environment/LagoonReshape_V1/SM_NAV_InteriorCliff_01'
DEST='/Game/SeaplaneVR/Environment/Cliff01Lighting_V1'
EXPECTED_SECTORS=7
ORIGINAL_TRIANGLES=13499
PREFIX='cliff01-lm'
RESULT_PREFIX='CLIFF01'


def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def main(mode,run_id):
    W=module('_cliff01_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_cliff01_facts','cliff_lightmap_native.py');L=module('_cliff01_lod','cliff_lightmap_lods_native.py')
    S.require(mode in ['INSPECT','IMPORT','READ_BASE','COLORS','COST_BEACH','COST_AERIAL'] or (re.fullmatch(r'READ_[0-9]+',mode) and int(mode.split('_')[-1])<EXPECTED_SECTORS),'Bounded unbound candidate operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain previous evidence');out.mkdir(parents=True)
    pins=S.read(BASE/'result.json')['packages'];world=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));S.require(A.packages()==pins,'Pinned saved production');S.compare_world(O.observe(U,N),world,N.C)
    proof=S.read(SOURCE/'fbx-verification.json');S.require(proof['status']=='PASS' and len(proof['sectors'])==EXPECTED_SECTORS,'Exact verified source exports');rows=proof['sectors'];paths=[DEST+'/'+r['name'] for r in rows]
    S.require(set(O.dirty_package_names(U))<=set(paths),'Only new candidate mesh dirt');original=U.load_asset(ORIGINAL);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    targets=[ap for ap,a in world['actors'].items() if any(c.get('mesh')==ORIGINAL+'.'+ORIGINAL.rsplit('/',1)[-1] for c in a['components'].values())];S.require(len(targets)==1,'One original renderer');actor=U.find_object(None,targets[0]);component=actor.get_component_by_class(U.StaticMeshComponent);S.require(component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Preserve separate collision geometry')
    assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False));r=dict(mode=mode,pid=os.getpid(),original=C.facts(original),actor=targets[0],assets_before=assets,bake_attempted=False,production_bound=False)
    if mode in ['INSPECT','IMPORT']:S.require(not assets and not O.dirty_package_names(U),'Empty inspected destination')
    if mode=='IMPORT':
        S.require(S.read(ROOT/f'gates/mcp/{PREFIX}-inspect-1/result.json')['result']==RESULT_PREFIX+'_INSPECT_PASS','Inspection first');I=module('_cliff01_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
        for row,path in zip(rows,paths):
            file=SOURCE/'export'/(row['name']+'.fbx');S.require(S.sha(file)==row['sha256'],'Pinned source file');override,settings=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'One source mesh');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name()==path+'.'+row['name'],'Exact imported identity')
            build=sub.get_lod_build_settings(original,0);build.generate_lightmap_u_vs=False;build.recompute_normals=False;build.recompute_tangents=False;build.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,0,build)
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'));mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',1024)
            for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,section)
            S.require(mesh.get_num_lods()==1 and mesh.get_num_triangles(0)==row['triangles'],'Exact source triangle count')
        r['imported']={p:C.facts(U.load_asset(p)) for p in paths}
    if mode.startswith('READ_'):
        mesh=original if mode=='READ_BASE' else U.load_asset(paths[int(mode.split('_')[-1])]);r['readback']=L.read_lod(mesh,0,out,S,F,2 if mode=='READ_BASE' else 4);r['mesh']=mesh.get_path_name()
    if mode=='COLORS':
        records=[]
        for path in [ORIGINAL]+paths:
            mesh=U.load_asset(path);dynamic=U.new_object(U.DynamicMesh);dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False);S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Native color copy')
            dynamic,colors,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);S.require(valid and not gaps,'Complete colors');colors=U.GeometryScript_List.convert_color_list_to_array(colors);values=[]
            for i,c in enumerate(colors):
                p,valid=U.GeometryScript_MeshQueries.get_vertex_position(dynamic,i);S.require(valid,'Dense color correspondence');values.append([p.x,p.y,p.z,c.r,c.g,c.b,c.a])
            F.world_file(out/(mesh.get_name()+'.json.gz'),dict(vertices=values));records.append(dict(mesh=path,vertices=len(values)))
        r['colors']=records
    if mode.startswith('COST_'):
        S.require(S.read(SOURCE/'native-verification.json')['status']=='PASS','Native preservation and layout before cost')
        return module('_cliff01_cost','lighting_sectors_cost.py').start(run_id,out,r,N.world(U),U.get_editor_subsystem(U.LevelEditorSubsystem),actor,[U.load_asset(p) for p in paths],world,pins,mode[5:].lower(),ORIGINAL_TRIANGLES)
    S.compare_world(O.observe(U,N),world,N.C);S.require(A.packages()==pins,'No saved mutation');r.update(result=RESULT_PREFIX+'_'+mode+'_PASS',dirty=O.dirty_package_names(U));F.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k not in ['original','imported','colors']})
