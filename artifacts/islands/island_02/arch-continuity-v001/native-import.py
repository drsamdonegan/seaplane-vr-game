from pathlib import Path
import json,array,gc
DEST='/Game/SeaplaneVR/Islands/Island02/ArchContinuity_V1Trial'
def finish(N,s,H):
 U=N.U;exp=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+exp['mesh']);old=U.find_object(None,s['targets']['cliff']).static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);settings=sub.get_lod_build_settings(old,0);q=json.loads((H/'candidate.json').read_text());assert s['selected']=='Original'
 assert mesh.get_num_triangles(0)==exp['triangles'] and [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['source_slots'];assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==exp['fbx_sha256'];assert sub.get_lod_build_settings(mesh,0).export_text()==settings.export_text()
 for i in range(5):assert mesh.get_material(i)==old.get_material(i)
 for i,row in enumerate(q['instances'],5):assert mesh.get_material(i).get_path_name()==row['material']
 assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);packages={}
 for path in U.EditorAssetLibrary.list_assets(DEST,True,False):
  obj=U.load_asset(path);assert U.EditorAssetLibrary.save_loaded_asset(obj,False);p=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 r=dict(result='LOCAL_FULL_MESH_IMPORTED_SAVED_UNASSIGNED',asset=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),sections=mesh.get_num_sections(0),packages=packages,materials=[mesh.get_material(i).get_path_name() for i in range(7)],build_settings=settings.export_text(),resumed_after_storage_move=True);N.write(H/'native-import.json',r);return r
def run(N,s,H):
 U=N.U;exp=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+exp['mesh'];assert s['selected']=='Original' and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(exp['fbx']))==exp['fbx_sha256']
 old=U.find_object(None,s['targets']['cliff']).static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=exp['fbx'];I.DEST=DEST;old_set=I.set_property
 def setting(obj,key,value,applied):return old_set(obj,key,True if key=='use_source_name_for_asset' else value,applied)
 I.set_property=setting
 try:override,pipeline=I.get_fbx_pipeline();N.write(H/'pipeline.json',pipeline);I.import_fbx(override)
 finally:I.set_property=old_set
 mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==exp['source_slots'];settings=sub.get_lod_build_settings(old,0);assert settings.get_editor_property('use_full_precision_u_vs') and not settings.get_editor_property('generate_lightmap_u_vs');sub.set_lod_build_settings(mesh,0,settings)
 for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
 for i in range(5):mesh.set_material(i,old.get_material(i))
 q=json.loads((H/'candidate.json').read_text())
 for i,row in enumerate(q['instances'],5):mesh.set_material(i,U.load_asset(row['material']))
 U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert mesh.get_num_triangles(0)==exp['triangles']
 packages={}
 for path in U.EditorAssetLibrary.list_assets(DEST,True,False):
  obj=U.load_asset(path);assert U.EditorAssetLibrary.save_loaded_asset(obj,False);p=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 r=dict(result='LOCAL_FULL_MESH_IMPORTED_SAVED_UNASSIGNED',asset=asset,triangles=mesh.get_num_triangles(0),sections=mesh.get_num_sections(0),packages=packages,materials=[mesh.get_material(i).get_path_name() for i in range(7)],build_settings=settings.export_text());N.write(H/'native-import.json',r);return r
def dump(N,s,H,mode,out):
 U=N.U;exp=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+exp['mesh'])
 def save(label,typ,items):
  path=out/(label+'.bin');payload=array.array(typ,items)
  with path.open('wb') as f:payload.tofile(f)
  return dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size)
 if mode=='DUMP':
  rows=[]
  for section in range(mesh.get_num_sections(0)):
   x=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
   for label,typ,items in [('positions','f',(v for p in x[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in x[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in x[3] for v in (p.x,p.y))),('indices','I',x[1])]:files[label]=save('section'+str(section)+'-'+label,typ,items)
   rows.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),triangles=len(x[1])//3,files=files));del x;gc.collect()
  r=dict(result='LOCAL_NATIVE_ARRAYS_DUMPED',sections=rows);N.write(H/'native-dump.json',r);return r
 dynamic=U.DynamicMesh();lod=U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0);result=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),lod);assert result[1]==U.GeometryScriptOutcomePins.SUCCESS
 col=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);pos=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False);uv=U.GeometryScript_UVs.get_mesh_per_vertex_u_vs(dynamic,1);assert col[2] and not col[3] and not pos[2] and uv[2] and not uv[3] and not uv[4]
 c=U.GeometryScript_List.convert_color_list_to_array(col[1]);p=U.GeometryScript_List.convert_vector_list_to_array(pos[1]);t=U.GeometryScript_List.convert_uv_list_to_array(uv[1]);assert len(c)==len(p)==len(t)
 files=dict(positions=save('positions','f',(x for v in p for x in (v.x,v.y,v.z))),colors=save('colors','f',(x for v in c for x in (v.r,v.g,v.b,v.a))),uv1=save('uv1','f',(x for v in t for x in (v.x,v.y))))
 r=dict(result='LOCAL_RENDER_COLOR_UV1_DUMPED',vertices=len(p),files=files,uv_channels=U.GeometryScript_MeshQueries.get_num_uv_sets(dynamic));N.write(H/'native-mask-colors.json',r);return r
