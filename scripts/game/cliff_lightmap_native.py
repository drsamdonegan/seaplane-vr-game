"""Serial MCP unbound cliff lightmap pilot; never binds or edits the production world."""
from pathlib import Path
import importlib.util,json,gzip,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
DEST='/Game/SeaplaneVR/Environment/LightmapPilot_V1'
NAME='SM_NAV_InteriorCliff_02_A'
PATH=DEST+'/'+NAME
ORIGINAL='/Game/SeaplaneVR/Environment/LagoonReshape_V1/'+NAME
FBX=ROOT/'artifacts/environment/cliff-lightmap-uv-v4/export-v2'/ (NAME+'.fbx')
BASE=ROOT/'gates/mcp/rock-normal-fresh-close-1'

def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def facts(mesh):
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    return dict(path=mesh.get_path_name(),lods=mesh.get_num_lods(),lightmap_channel=mesh.get_editor_property('light_map_coordinate_index'),
                lightmap_resolution=mesh.get_editor_property('light_map_resolution'),
                uv_channels=[sub.get_num_uv_channels(mesh,i) for i in range(mesh.get_num_lods())],
                triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
                build=[{k:sub.get_lod_build_settings(mesh,i).get_editor_property(k) for k in ['generate_lightmap_u_vs','recompute_normals','recompute_tangents','use_full_precision_u_vs']} for i in range(mesh.get_num_lods())])

def main(mode,run_id):
    W=module('_cliff_lm_shared','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','IMPORT','READ','READ_BASELINE','SAVE','CLOSE'],'Fixed pilot mode');S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe run ID')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),production_bound=False)
    try:
        pins=S.read(BASE/'result.json')['packages'];expected=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
        before=O.observe(U,N);S.compare_world(before,expected,N.C);current=A.packages()
        S.require(all(current.get(k)==v for k,v in pins.items()),'Production package changed')
        extra=set(current)-set(pins);owned='SeaplaneVR/Environment/LightmapPilot_V1/'+NAME+'.uasset'
        S.require(extra<= {owned},'Unrelated new package')
        if extra and mode!='SAVE':
            saved=S.read(ROOT/'gates/mcp/cliff-lightmap-save-1/result.json')
            S.require(current[owned]==saved['packages'][owned],'Saved pilot package changed')
        dirty=O.dirty_package_names(U);S.require(set(dirty)<=({PATH} if mode in ['READ','READ_BASELINE','SAVE'] else set()),'Unexpected dirty assets')
        original=U.load_asset(ORIGINAL);S.require(isinstance(original,U.StaticMesh),'Production cliff required')
        assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False));r.update(original=facts(original),destination_assets=assets)
        if mode=='INSPECT':
            S.require(not assets and not extra,'Pilot destination must be inspected before use')
            r['uv_query_doc']=U.GeometryScript_MeshQueries.get_triangle_u_vs.__doc__ if hasattr(U.GeometryScript_MeshQueries,'get_triangle_u_vs') else U.GeometryScript_MeshQueries.get_triangle_uvs.__doc__
        if mode=='IMPORT':
            inspection=S.read(ROOT/'gates/mcp/cliff-lightmap-inspect-1/result.json');S.require(inspection['result']=='CLIFF_LIGHTMAP_INSPECT_PASS' and not assets and not extra,'Fresh inspected destination required')
            source=S.read(ROOT/'artifacts/environment/cliff-lightmap-uv-v4/fbx-verification.json');S.require(source['status']=='FBX_SOURCE_PASS' and S.sha(FBX)==source['fbx_sha256'],'Verified source changed')
            I=module('_cliff_lm_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();override,settings=I.pipeline(FBX)
            task=U.AssetImportTask();task.filename=str(FBX);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1,'Exactly one mesh required');mesh=U.load_asset(task.imported_object_paths[0]);S.require(isinstance(mesh,U.StaticMesh) and mesh.get_name()==NAME,'Unexpected imported identity')
            S.require(mesh.get_num_lods()==1,'LOD0-only pilot')
            mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',2048)
            r['import_settings']=settings
        if mode in ['IMPORT','READ','READ_BASELINE','SAVE','CLOSE']:
            mesh=U.load_asset(PATH);S.require(isinstance(mesh,U.StaticMesh),'Pilot mesh missing');r['pilot']=facts(mesh)
            S.require(r['pilot']['uv_channels']==[3] and r['pilot']['triangles']==[75451],'Three UV channels and exact triangle count required')
            if mode in ['READ','READ_BASELINE']:
                if mode=='READ_BASELINE':mesh=original
                channels=U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_num_uv_channels(mesh,0)
                r['read_mesh']=mesh.get_path_name()
                d=mesh.get_static_mesh_description(0);triangles=[]
                for index in range(d.get_triangle_count()):
                    tid=U.TriangleID(id_value=index);S.require(d.is_triangle_valid(tid),'Dense source triangles required');corners=[]
                    for c in d.get_triangle_vertex_instances(tid):
                        # MeshDescription exposes positions/UVs here; actual render shading basis
                        # is read separately through Geometry Script rather than guessed accessors.
                        p=d.get_vertex_position(d.get_vertex_instance_vertex(c))
                        values=[p.x,p.y,p.z]
                        for channel in range(channels):
                            uv=d.get_vertex_instance_uv(c,channel);values.extend([uv.x,uv.y])
                        corners.append(values)
                    triangles.append(corners)
                F.world_file(out/'source.json.gz',dict(triangles=triangles));r['source_sha256']=S.sha(out/'source.json.gz')
                dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions();options.request_tangents=True
                dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,options,U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False)
                S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Render copy failed');triangles=[]
                query=getattr(U.GeometryScript_MeshQueries,'get_triangle_u_vs',None) or U.GeometryScript_MeshQueries.get_triangle_uvs
                for index in range(dynamic.get_triangle_count()):
                    valid,a,b,c=U.GeometryScript_MeshQueries.get_triangle_positions(dynamic,index)
                    dynamic,basis,n,t,bt=U.GeometryScript_MeshQueries.get_triangle_normal_tangents(dynamic,index);S.require(valid and basis,'Render basis required')
                    corners=[[p.x,p.y,p.z,nn.x,nn.y,nn.z,tt.x,tt.y,tt.z,bb.x,bb.y,bb.z] for p,nn,tt,bb in zip([a,b,c],[n.vector0,n.vector1,n.vector2],[t.vector0,t.vector1,t.vector2],[bt.vector0,bt.vector1,bt.vector2])]
                    for channel in range(channels):
                        u,v,w,valid_uv=query(dynamic,channel,index);S.require(valid_uv,'Render UVs required')
                        for row,q in zip(corners,[u,v,w]):row.extend([q.x,q.y])
                    triangles.append(corners)
                F.world_file(out/'render.json.gz',dict(triangles=triangles));r['render_sha256']=S.sha(out/'render.json.gz')
            if mode=='SAVE':
                host=S.read(ROOT/'gates/cliff-lightmap-native/correspondence.json')
                preserved=S.read(ROOT/'gates/cliff-lightmap-native/preservation.json')
                layout=S.read(ROOT/'gates/cliff-lightmap-native/native-uv/layout-verification.json')
                padding=S.read(ROOT/'gates/cliff-lightmap-native/native-padding.json')
                S.require(host['rows']['source']['pass'] and host['rows']['render']['position_error_cm']<.02
                          and max(host['rows']['render']['uv_errors'])<2e-6 and host['rows']['render']['winding_agrees'], 'Source/render geometry and all UVs must match FBX')
                S.require(preserved['status']=='PASS' and preserved['run']==host['run'],'Production render basis must remain exact; raw FBX basis discrepancy remains separately recorded')
                S.require(layout['layouts']['uv2']['overlapping_pairs']==0 and layout['layouts']['uv2']['minimum_area_density_at_4096']/2>=4
                          and padding['status']=='PASS','Native lightmap overlap/density/padding failed')
                S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit pilot save failed')
        after=O.observe(U,N);S.compare_world(after,before,N.C);current=A.packages();S.require(all(current.get(k)==v for k,v in pins.items()),'Production packages changed')
        S.require(set(current)-set(pins)<= {owned},'Unexpected saved package');dirty=O.dirty_package_names(U)
        S.require(set(dirty)<=({PATH} if mode in ['IMPORT','READ','READ_BASELINE'] else set()),'Unexpected final dirt')
        F.world_file(out/'world-after.json.gz',after);r.update(result='CLIFF_LIGHTMAP_'+mode+'_PASS',packages=current,actors=len(after['actors']),dirty=dirty)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    if mode=='CLOSE' and r['result'].endswith('_PASS'):U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in r.items() if k not in ['packages','import_settings']})
