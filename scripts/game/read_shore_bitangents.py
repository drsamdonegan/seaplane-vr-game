"""Read actual render-data tangent overlays via Geometry Script, not ProcMesh flip flags."""
from pathlib import Path
import importlib.util,json,gzip,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(run_id,gi_only=False):
 spec=importlib.util.spec_from_file_location('_bitangent_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh evidence required');out.mkdir(parents=True);base=ROOT/'gates/mcp/rock-normal-fresh-close-1';pins=S.read(base/'result.json')['packages'];before=O.observe(U,N)
 S.compare_world(before,json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes())),N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean current baseline required');rows=[]
 if gi_only:
  ws=N.world(U).get_world_settings();level=ws.get_outer()
  try:
   data=level.get_editor_property('map_build_data');build_data=dict(available=True,value=data.get_path_name() if data else None)
  except Exception as e:build_data=dict(available=False,error=str(e))
  r=dict(result='SHORE_GI_INSPECT_PASS',pid=os.getpid(),world_settings=ws.get_path_name(),force_no_precomputed_lighting=ws.get_editor_property('force_no_precomputed_lighting'),level=level.get_path_name(),map_build_data=build_data,cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.AllowStaticLighting','r.DynamicGlobalIlluminationMethod','r.ForwardShading','r.SSGI.Quality']},packages=pins,dirty=O.dirty_package_names(U))
  F.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='packages'})
 for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
  mesh=U.load_asset('/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+name)
  for lod in range(4):
   dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions();options.request_tangents=True
   dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,options,U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False)
   S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Render copy failed');triangles=[]
   for index in range(dynamic.get_triangle_count()):
    valid,a,b,c=U.GeometryScript_MeshQueries.get_triangle_positions(dynamic,index);dynamic,valid_basis,n,t,bt=U.GeometryScript_MeshQueries.get_triangle_normal_tangents(dynamic,index);S.require(valid and valid_basis,'Complete native triangle basis required')
    triangles.append([[v.x,v.y,v.z,nn.x,nn.y,nn.z,tt.x,tt.y,tt.z,bb.x,bb.y,bb.z] for v,nn,tt,bb in zip([a,b,c],[n.vector0,n.vector1,n.vector2],[t.vector0,t.vector1,t.vector2],[bt.vector0,bt.vector1,bt.vector2])])
   rows.append(dict(name=name,lod=lod,triangles=triangles))
 S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Read changed native state');F.world_file(out/'basis.json.gz',dict(lods=rows));F.write(out/'result.json',dict(result='SHORE_BITANGENT_READ_PASS',pid=os.getpid(),sha256=S.sha(out/'basis.json.gz'),packages=pins,dirty=[]));return json.dumps(dict(result='SHORE_BITANGENT_READ_PASS',receipt=str(out/'result.json')))
