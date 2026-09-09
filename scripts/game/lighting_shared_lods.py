"""Inspect/test generated lightmap-sharing LODs on the existing unbound pilot."""
from pathlib import Path
import json, gzip, importlib.util, os, re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
PATH='/Game/SeaplaneVR/Environment/LightmapPilot_V1/SM_NAV_InteriorCliff_02_A'

def main(mode,run_id):
    spec=importlib.util.spec_from_file_location('_shared_lod_world',ROOT/'scripts/game/water_discontinuity.py')
    W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','GENERATE','READ','READ_0','READ_1','READ_2','READ_3','RESTORE'],'Fixed temporary pilot operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe evidence ID')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    base=ROOT/'gates/mcp/lighting-shared-baseline-1';pins=S.read(base/'result.json')['packages']
    world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    S.require(A.packages()==pins,'Every saved package must remain unchanged')
    S.compare_world(O.observe(U,N),world,N.C)
    dirty=O.dirty_package_names(U);S.require(set(dirty)<=({PATH} if mode.startswith('READ') or mode=='RESTORE' else set()),'Scoped pilot dirt only')
    mesh=U.load_asset(PATH);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    S.require(isinstance(mesh,U.StaticMesh),'Saved pilot required')
    S.require(not any(c.get_editor_property('static_mesh')==mesh for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(U.StaticMeshComponent)),'Pilot must remain unbound')
    def facts():
        descriptions=[mesh.get_static_mesh_description(i) for i in range(mesh.get_num_lods())]
        return dict(lods=mesh.get_num_lods(),source_descriptions=[None if d is None else d.get_triangle_count() for d in descriptions],
                    triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
                    screens=list(sub.get_lod_screen_sizes(mesh)),lightmap_resolution=mesh.get_editor_property('light_map_resolution'),
                    lightmap_channel=mesh.get_editor_property('light_map_coordinate_index'),
                    build=[sub.get_lod_build_settings(mesh,i).export_text() for i in range(mesh.get_num_lods())])
    result=dict(mode=mode,pid=os.getpid(),before=facts(),bake_attempted=False,production_changed=False)
    if mode=='GENERATE':
        inspected=S.read(ROOT/'gates/mcp/lighting-shared-inspect-2/result.json')
        S.require(result['before']==inspected['before'],'Exact inspected pilot required')
        settings=[]
        for pct,screen in zip([1,.5,.25,.1],result['before']['screens']):
            setting=U.StaticMeshReductionSettings();setting.percent_triangles=pct;setting.screen_size=screen;settings.append(setting)
        options=U.StaticMeshReductionOptions();options.auto_compute_lod_screen_size=False;options.reduction_settings=settings
        S.require(sub.set_lods(mesh,options)==4,'Four generated LODs required')
    if mode=='RESTORE':
        package=mesh.get_outermost()
        S.require(U.EditorLoadingAndSavingUtils.reload_packages([package],U.ReloadPackagesInteractionMode.ASSUME_POSITIVE),'Restore existing disk pilot')
        mesh=U.load_asset(PATH)
    if mode.startswith('READ_'):
        lod=int(mode[-1]);dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions();options.request_tangents=True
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
        F.world_file(out/'render.json.gz',dict(triangles=triangles));result['render_sha256']=S.sha(out/'render.json.gz')
    result['after']=facts();result['dirty']=O.dirty_package_names(U)
    if mode=='RESTORE':
        S.require(result['after']==S.read(ROOT/'gates/mcp/lighting-shared-inspect-2/result.json')['before'] and not result['dirty'],'Exact clean pilot restoration required')
    S.require(A.packages()==pins,'Never save this temporary diagnostic')
    S.compare_world(O.observe(U,N),world,N.C)
    F.write(out/'result.json',dict(result='SHARED_LOD_'+mode+'_PASS',**result))
    return json.dumps(result)
