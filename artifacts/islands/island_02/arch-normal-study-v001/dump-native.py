from pathlib import Path
import json,array,gc
DEST='/Game/SeaplaneVR/Islands/Island02/ArchNormalStudy_V1Trial'
def run(N,s,H,mode,out,verify):
 U=N.U;r={}
 if mode=='DUMP_CANDIDATE':
  export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);sections=[]
  for section in range(mesh.get_num_sections(0)):
   values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
   for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
    path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
    with path.open('wb') as stream:payload.tofile(stream)
    files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
   sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
  r.update(result='SHORELINE_FORM1_NATIVE_ARRAYS_DUMPED',sections=sections)
 elif mode=='DUMP_COLORS':
  export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);dynamic=U.DynamicMesh();lod=U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0)
  result=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),lod);assert result[1]==U.GeometryScriptOutcomePins.SUCCESS
  values=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);assert values[2] and not values[3];positions=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False);assert not positions[2]
  colors=U.GeometryScript_List.convert_color_list_to_array(values[1]);verts=U.GeometryScript_List.convert_vector_list_to_array(positions[1]);assert len(colors)==len(verts);files={}
  for label,numbers in [('positions',(x for p in verts for x in (p.x,p.y,p.z))),('colors',(x for p in colors for x in (p.r,p.g,p.b,p.a)))]:
   path=out/(label+'.bin');payload=array.array('f',numbers)
   with path.open('wb') as stream:payload.tofile(stream)
   files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
  r.update(result='SHORELINE_FORM1_RENDER_COLORS_DUMPED',vertices=len(verts),files=files,scope='Read-only RenderData LOD0 copied to transient DynamicMesh. No asset modification.');verify()
 return r
