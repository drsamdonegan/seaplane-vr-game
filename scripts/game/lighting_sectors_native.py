"""Serial Unreal MCP import/readback for the bounded lighting sectors."""
from pathlib import Path
import gzip,json,importlib.util,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-lighting-sectors-v2'
DEST='/Game/SeaplaneVR/Environment/LightingSectors_V1'
BASE=ROOT/'gates/mcp/lighting-shared-close-1'

def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main(mode,run_id):
    W=module('_sector_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_sector_facts','cliff_lightmap_native.py');L=module('_sector_read','cliff_lightmap_lods_native.py')
    S.require(mode in ['INSPECT','IMPORT','READ_0','READ_1','READ_2','GENERATE','RETAIN_SURFACE','COLORS','COST_BEACH','COST_AERIAL'] or re.fullmatch(r'LOD_[012]_[0123]',mode),'Fixed sector operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe evidence ID');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    pins=S.read(BASE/'result.json')['packages'];world=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
    S.require(A.packages()==pins,'Saved production packages must remain unchanged')
    S.compare_world(O.observe(U,N),world,N.C)
    proof=S.read(SOURCE/'fbx-verification.json');S.require(proof['status']=='PASS','Exact source FBX proof required')
    rows=proof['sectors'];paths=[DEST+'/'+r['name'] for r in rows]
    allowed=set(paths) if mode not in ['INSPECT','IMPORT'] else set()
    S.require(set(O.dirty_package_names(U))<=allowed,'Only new sector meshes may be dirty')
    original=U.load_asset(C.ORIGINAL);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False));result=dict(mode=mode,pid=os.getpid(),source=proof,original=C.facts(original),assets_before=assets,production_changed=False,bake_attempted=False)
    if mode.startswith('COST_'):
        S.require(S.read(SOURCE/'native-lod0-verification.json')['status']=='PASS','Native source preservation required')
        actor=U.find_object(None, '/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_226')
        S.require(actor and actor.get_component_by_class(U.StaticMeshComponent).static_mesh==original,'Exact inspected production render actor')
        return module('_lighting_sectors_cost','lighting_sectors_cost.py').start(run_id,out,result,N.world(U),U.get_editor_subsystem(U.LevelEditorSubsystem),actor,[U.load_asset(p) for p in paths],world,pins,mode[5:].lower())
    if mode in ['INSPECT','IMPORT']:S.require(not assets,'Inspect empty destination before importing')
    if mode=='IMPORT':
        S.require(S.read(ROOT/'gates/mcp/lighting-sectors-inspect-1/result.json')['result']=='LIGHTING_SECTORS_INSPECT_PASS','Recorded inspection required')
        I=module('_sector_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
        for row in rows:
            f=SOURCE/'export'/(row['name']+'.fbx');S.require(S.sha(f)==row['fbx_sha256'],'Exact export required')
            override,settings=I.pipeline(f);task=U.AssetImportTask();task.filename=str(f);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1,'One sector per source file');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_name()==row['name'],'Exact sector identity')
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'));mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',1024)
            S.require(mesh.get_num_lods()==1 and mesh.get_num_triangles(0)==row['triangles'],'Preserve every source triangle')
        result['import_settings']=settings
    if mode.startswith('READ_'):
        index=int(mode[-1]);mesh=U.load_asset(paths[index]);result['readback']=L.read_lod(mesh,0,out,S,F,3);result['mesh']=paths[index]
    if mode=='COLORS':
        color_rows=[]
        for path in [C.ORIGINAL]+paths:
            mesh=U.load_asset(path);dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions()
            dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,options,U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False)
            S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Native color copy')
            dynamic,colors,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
            S.require(valid and not gaps,'Valid dense per-vertex render colors')
            colors=U.GeometryScript_List.convert_color_list_to_array(colors);values=[]
            for i,c in enumerate(colors):
                p,valid=U.GeometryScript_MeshQueries.get_vertex_position(dynamic,i);S.require(valid,'Dense color position correspondence')
                values.append([p.x,p.y,p.z,c.r,c.g,c.b,c.a])
            file=out/(mesh.get_name()+'.json.gz');F.world_file(file,dict(vertices=values));color_rows.append(dict(mesh=path,file=str(file),vertices=len(values)))
        result['colors']=color_rows
    if mode in ['GENERATE','RETAIN_SURFACE']:
        S.require(S.read(SOURCE/'native-lod0-verification.json')['status']=='PASS','Native LOD0 preservation required')
        for path in paths:
            mesh=U.load_asset(path);settings=[]
            for pct,screen in (zip([1,.5,.25,.1],[1,.5,.25,.12]) if mode=='GENERATE' else [(1,1)]):
                setting=U.StaticMeshReductionSettings();setting.percent_triangles=pct;setting.screen_size=screen;settings.append(setting)
            options=U.StaticMeshReductionOptions();options.auto_compute_lod_screen_size=False;options.reduction_settings=settings
            S.require(sub.set_lods(mesh,options)==(4 if mode=='GENERATE' else 1),'Exact diagnostic LOD count required')
    if mode.startswith('LOD_'):
        _,index,lod=mode.split('_');mesh=U.load_asset(paths[int(index)]);lod=int(lod)
        dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions();options.request_tangents=True
        dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,options,U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False)
        S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Native render copy required');triangles=[]
        for i in range(dynamic.get_triangle_count()):
            valid,a,b,c=U.GeometryScript_MeshQueries.get_triangle_positions(dynamic,i)
            dynamic,basis,n,t,bt=U.GeometryScript_MeshQueries.get_triangle_normal_tangents(dynamic,i);S.require(valid and basis,'Complete render basis')
            corners=[[p.x,p.y,p.z,nn.x,nn.y,nn.z,tt.x,tt.y,tt.z,bb.x,bb.y,bb.z] for p,nn,tt,bb in zip([a,b,c],[n.vector0,n.vector1,n.vector2],[t.vector0,t.vector1,t.vector2],[bt.vector0,bt.vector1,bt.vector2])]
            for channel in range(3):
                u,v,w,valid_uv=U.GeometryScript_MeshQueries.get_triangle_u_vs(dynamic,channel,i);S.require(valid_uv,'All three UV channels')
                for row,q in zip(corners,[u,v,w]):row.extend([q.x,q.y])
            triangles.append(corners)
        F.world_file(out/'render.json.gz',dict(triangles=triangles));result.update(mesh=paths[int(index)],lod=lod)
    if mode in ['GENERATE'] or mode.startswith('LOD_'):
        result['sharing_source_descriptions']={p:[None if U.load_asset(p).get_static_mesh_description(i) is None else U.load_asset(p).get_static_mesh_description(i).get_triangle_count() for i in range(U.load_asset(p).get_num_lods())] for p in paths}
    if mode!='INSPECT':result['sectors']={p:C.facts(U.load_asset(p)) for p in paths}
    S.require(A.packages()==pins,'No save permitted during import/diagnostics');S.compare_world(O.observe(U,N),world,N.C)
    result['dirty']=O.dirty_package_names(U);S.require(set(result['dirty'])<=set(paths),'Only owned sector dirt')
    F.write(out/'result.json',dict(result='LIGHTING_SECTORS_'+mode+'_PASS',**result))
    return json.dumps({k:v for k,v in result.items() if k not in ['source','import_settings']})
