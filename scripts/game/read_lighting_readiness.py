"""Read-only production lighting build diagnostics and lightmap inventory."""
from pathlib import Path
import importlib.util,json,gzip,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(run_id,baseline='gates/mcp/rock-normal-fresh-close-1'):
 spec=importlib.util.spec_from_file_location('_lighting_ready_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh evidence required');out.mkdir(parents=True);base=(ROOT/baseline).resolve();S.require(base.is_relative_to(ROOT/'gates/mcp'),'Local native baseline required');pins=S.read(base/'result.json')['packages'];before=O.observe(U,N)
 S.compare_world(before,json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes())),N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean saved scene required')
 def props(o,keys):
  r={}
  for k in keys:
   try:
    v=o.get_editor_property(k);r[k]=v if isinstance(v,(bool,int,float,str)) else str(v)
   except Exception as e:r[k]=dict(unavailable=str(e))
  return r
 meshes={};components=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
  for c in actor.get_components_by_class(U.StaticMeshComponent):
   mesh=c.static_mesh
   if not mesh:continue
   path=mesh.get_path_name();components.append(dict(actor=actor.get_actor_label(),actor_hidden=before['actors'][actor.get_path_name()]['hidden'],component=c.get_path_name(),mesh=path,**props(c,['mobility','lightmap_type','override_light_map_res','overridden_light_map_res','cast_static_shadow','cast_shadow','visible','hidden_in_game'])))
   if path not in meshes:
    build=sub.get_lod_build_settings(mesh,0);meshes[path]=dict(uv_channels=sub.get_num_uv_channels(mesh,0),lod_count=mesh.get_num_lods(),lod_triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],lod_source_uv_channels=[sub.get_num_uv_channels(mesh,i) for i in range(mesh.get_num_lods())],**props(mesh,['light_map_resolution','light_map_coordinate_index']),build=props(build,['generate_lightmap_u_vs','src_lightmap_index','dst_lightmap_index']))
 U.log('LIGHTING_READINESS_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('LIGHTING_READINESS_END '+run_id)
 S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Diagnostic changed saved scene')
 r=dict(result='LIGHTING_READINESS_READ_PASS',pid=os.getpid(),meshes=meshes,components=components,packages=pins,actors=len(before['actors']),dirty=[]);F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),meshes=len(meshes),components=len(components)))
