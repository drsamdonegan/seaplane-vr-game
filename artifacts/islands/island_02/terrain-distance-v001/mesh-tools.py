"""Inspect and derive render-only distant LODs; retain original near geometry and collision."""
from pathlib import Path
import array,gc,hashlib,json
DEST='/Game/SeaplaneVR/Islands/Island02/TerrainDistance_V1Trial/SM_Island02_TerrainDistance01'
def facts(N,mesh):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');body=mesh.get_editor_property('body_setup')
 return dict(path=mesh.get_path_name(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screen_sizes=list(sub.get_lod_screen_sizes(mesh)),bounds=I.mesh_bounds(mesh),collision=I.collision_facts(mesh),collision_lod=mesh.get_editor_property('lod_for_collision'),body_flags={k:str(body.get_editor_property(k)) for k in ('collision_trace_flag','double_sided_geometry')},build=[sub.get_lod_build_settings(mesh,i).export_text() for i in range(mesh.get_num_lods())],materials=[x.material_interface.get_path_name() if x.material_interface else None for x in mesh.get_editor_property('static_materials')],material_slots=[str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')],sections=[mesh.get_num_sections(i) for i in range(mesh.get_num_lods())],uv_channels=[sub.get_num_uv_channels(mesh,i) for i in range(mesh.get_num_lods())],nanite_enabled=mesh.get_editor_property('nanite_settings').get_editor_property('enabled'))
def fingerprint(N,mesh,out):
 U=N.U;rows=[]
 for section in range(mesh.get_num_sections(0)):
  vertices,indices,normals,uvs,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);parts={}
  for label,typ,items in [('positions','f',(v for p in vertices for v in (p.x,p.y,p.z))),('indices','I',indices),('normals','f',(v for p in normals for v in (p.x,p.y,p.z))),('uv0','f',(v for p in uvs for v in (p.x,p.y))),('tangents','f',(v for p in tangents for v in (p.tangent_x.x,p.tangent_x.y,p.tangent_x.z,float(p.flip_tangent_y))))]:
   payload=array.array(typ,items);parts[label]=dict(sha256=hashlib.sha256(payload.tobytes()).hexdigest(),elements=len(payload));del payload
  rows.append(dict(section=section,vertices=len(vertices),triangles=len(indices)//3,arrays=parts));del vertices,indices,normals,uvs,tangents;gc.collect();N.write(out/'fingerprint-progress.json',dict(completed_sections=len(rows),rows=rows))
 # Vertex colors use the same render-data conversion as the previously verified terrain.
 dynamic=U.DynamicMesh();result=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0));assert result[1]==U.GeometryScriptOutcomePins.SUCCESS
 values=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);assert values[2] and not values[3];colors=U.GeometryScript_List.convert_color_list_to_array(values[1]);payload=array.array('f',(x for p in colors for x in (p.r,p.g,p.b,p.a)));color=dict(vertices=len(colors),sha256=hashlib.sha256(payload.tobytes()).hexdigest());return dict(sections=rows,colors=color)
def generate(N,H,original,out):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);cfg=json.loads((H/'lod-config.json').read_text());assert not U.EditorAssetLibrary.does_asset_exist(DEST)
 before=facts(N,original);mesh=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),DEST);assert mesh;N.write(out/'generation-progress.json',dict(result='DUPLICATED_UNASSIGNED',mesh=DEST))
 options=U.StaticMeshReductionOptions();settings=U.Array(U.StaticMeshReductionSettings)
 for fraction in cfg['triangle_fractions']:
  setting=U.StaticMeshReductionSettings();setting.percent_triangles=fraction;settings.append(setting)
 options.reduction_settings=settings;options.auto_compute_lod_screen_size=False;N.write(out/'generation-progress.json',dict(result='GENERATING_LODS',mesh=DEST,config=cfg))
 assert sub.set_lods(mesh,options)==len(settings);assert sub.set_lod_screen_sizes(mesh,cfg['screen_sizes'])
 after=facts(N,mesh)
 for key in ('bounds','collision','collision_lod','body_flags','materials','material_slots','nanite_enabled'):assert before[key]==after[key],key
 for key in ('triangles','build','sections','uv_channels'):assert before[key][0]==after[key][0],key
 assert all(0<n<before['triangles'][0] for n in after['triangles'][1:])
 assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
 package=N.ROOT/'unreal/SeaplaneVR/Content'/(DEST[6:]+'.uasset');r=dict(result='TERRAIN_DISTANCE_LODS_GENERATED_UNASSIGNED',original=before,candidate=after,config=cfg,packages={package.relative_to(N.ROOT).as_posix():N.sha(package)},lod0_full_fingerprint_pending=True,production_accepted=False)
 N.write(H/'generated.json',r);return r
