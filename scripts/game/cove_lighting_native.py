"""Serial native preparation for the five adjacent cave/inner-cove meshes."""
from pathlib import Path
import gzip,importlib.util,json,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cove-lighting-v1'
BASE=ROOT/'gates/mcp/cliff01-lm-scene-fresh-close-1'
DEST='/Game/SeaplaneVR/Environment/CoveLighting_V1'
ORIGINAL_ROOT='/Game/SeaplaneVR/Environment/LagoonReshape_V1'
PROFILE=ROOT/'scripts/game/cove_lighting_profile.json'
EXPECTED_GROUPS=5
EXPECTED_SECTORS=29
RESULT_PREFIX='COVE'


def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def configure(settings):
    allowed={'SOURCE','DEST','ORIGINAL_ROOT','PROFILE','EXPECTED_GROUPS','EXPECTED_SECTORS','RESULT_PREFIX'}
    assert set(settings)==allowed and 1<=settings['EXPECTED_GROUPS']<=7 and 1<=settings['EXPECTED_SECTORS']<=100
    globals().update(settings)


def valid_mode(mode):
    if mode in ['INSPECT','VIEW','COLORS','COST_BEACH','COST_AERIAL']:return True
    match=re.fullmatch(r'(IMPORT|READ_BASE|READ)_(0|[1-9][0-9]*)',mode)
    return bool(match and int(match[2])<(EXPECTED_SECTORS if match[1]=='READ' else EXPECTED_GROUPS))


def baseline(S):
    profile=S.read(PROFILE);S.require(profile['native_ready'],'Await explicit controls GPU release and final baseline')
    base=ROOT/profile['baseline'];receipt=S.read(base/'result.json');pins=receipt['packages'] if 'packages' in receipt else S.read(base/'packages.json')
    file=base/'world-after.json.gz';world=json.loads(gzip.decompress(file.read_bytes())) if file.exists() else S.read(base/'world-after.json')
    return profile,pins,world


def inventory(S):
    proof=S.read(SOURCE/'manifest.json');groups=[];rows=[]
    S.require(S.read(SOURCE/'fbx-verification.json')['status']=='PASS','All exports verified')
    for i,g in enumerate(proof['groups']):
        p=S.read(SOURCE/g['name']/'fbx-verification.json');S.require(p['status']=='PASS','Group export proof');groups.append(dict(name=g['name'],triangles=g['original_triangles'],original=ORIGINAL_ROOT+'/'+g['name']))
        rows.extend(dict(**r,group=i,path=DEST+'/'+r['name']) for r in p['sectors'])
    S.require(len(groups)==EXPECTED_GROUPS and len(rows)==EXPECTED_SECTORS,'Bounded source batch');return groups,rows


def main(mode,run_id,settings=None):
    if settings:configure(settings)
    W=module('_cove_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F;C=module('_cove_facts','cliff_lightmap_native.py');L=module('_cove_read','cliff_lightmap_lods_native.py')
    S.require(valid_mode(mode),'Bounded cove operation');S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
    profile,pins,before=baseline(S);prefix=profile['native_run_prefix'];groups,rows=inventory(S);paths=[r['path'] for r in rows];S.require(A.packages()==pins,'Pinned production');S.compare_world(O.observe(U,N),before,N.C);S.require(set(O.dirty_package_names(U))<=set(paths),'Only candidate asset dirt')
    actors=[];originals=[]
    for g in groups:
        mesh=U.load_asset(g['original']);originals.append(mesh);targets=[ap for ap,a in before['actors'].items() if any(c.get('mesh')==mesh.get_path_name() for c in a['components'].values())];S.require(len(targets)==1,'Exactly one original render actor');actor=U.find_object(None,targets[0]);c=actor.get_component_by_class(U.StaticMeshComponent);S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Preserve separate collision');actors.append(actor)
    r=dict(mode=mode,pid=os.getpid(),originals={g['name']:C.facts(m) for g,m in zip(groups,originals)},actors={g['name']:a.get_path_name() for g,a in zip(groups,actors)},bake_attempted=False,production_bound=False)
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    if mode=='INSPECT':S.require(not U.EditorAssetLibrary.list_assets(DEST,True,False) and not O.dirty_package_names(U),'Clean empty destination inspection')
    if mode=='VIEW':U.get_editor_subsystem(U.LevelEditorSubsystem).editor_set_game_view(True)
    if mode.startswith('IMPORT_'):
        inspected=S.read(ROOT/f'gates/mcp/{prefix}-inspect-1/result.json');S.require(inspected['result']==RESULT_PREFIX+'_INSPECT_PASS','Inspection first');N.C.equal(r['originals'],inspected['originals'],'Original mesh metadata preserved');group=int(mode.split('_')[-1]);I=module('_cove_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();facts={}
        for row in [v for v in rows if v['group']==group]:
            S.require(not U.EditorAssetLibrary.does_asset_exist(row['path']),'Never replace prior imports');file=SOURCE/groups[group]['name']/'export'/(row['name']+'.fbx');S.require(S.sha(file)==row['sha256'],'Exact export');override,settings=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'One imported mesh');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name()==row['path']+'.'+row['name'],'Exact identity')
            build=sub.get_lod_build_settings(originals[group],0);build.generate_lightmap_u_vs=False;build.recompute_normals=False;build.recompute_tangents=False;build.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,0,build);mesh.set_editor_property('static_materials',originals[group].get_editor_property('static_materials'));mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',1024)
            for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,section)
            S.require(mesh.get_num_lods()==1 and mesh.get_num_triangles(0)==row['triangles'],'Retain every original triangle');facts[row['path']]=C.facts(mesh)
        r['imported']=facts
    if mode.startswith('READ_'):
        original=mode.startswith('READ_BASE_');index=int(mode.split('_')[-1]);mesh=originals[index] if original else U.load_asset(rows[index]['path']);r['readback']=L.read_lod(mesh,0,out,S,F,2 if original else 4);r['mesh']=mesh.get_path_name()
    if mode=='COLORS':
        for mesh in originals+[U.load_asset(p) for p in paths]:
            dynamic=U.new_object(U.DynamicMesh);dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False);S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Render color copy');dynamic,colors,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);S.require(valid and not gaps,'Complete colors');colors=U.GeometryScript_List.convert_color_list_to_array(colors);values=[]
            for i,c in enumerate(colors):
                p,valid=U.GeometryScript_MeshQueries.get_vertex_position(dynamic,i);S.require(valid,'Dense vertex correspondence');values.append([p.x,p.y,p.z,c.r,c.g,c.b,c.a])
            F.world_file(out/(mesh.get_name()+'.json.gz'),dict(vertices=values))
    if mode.startswith('COST_'):
        S.require(S.read(SOURCE/'native-verification.json')['status']=='PASS','Verified native batch before cost');return module('_cove_cost','lighting_sectors_cost.py').start(run_id,out,r,N.world(U),U.get_editor_subsystem(U.LevelEditorSubsystem),actors[0],[U.load_asset(p) for p in paths],before,pins,mode[5:].lower(),sum(g['triangles'] for g in groups),[actors[r['group']] for r in rows])
    S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins,'No saved mutation');r.update(result=RESULT_PREFIX+'_'+mode+'_PASS',dirty=O.dirty_package_names(U));F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],pid=r['pid'],dirty_assets=len(r['dirty']),production_bound=False))
