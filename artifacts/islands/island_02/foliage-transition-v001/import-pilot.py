"""One saved, unassigned five-LOD native pilot; official serial Unreal MCP only."""
import json,array
def main(N,s,H,out):
 U=N.U;R=N.module('probe_production_water');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);cfg=json.loads((H/'active-pilot.json').read_text());name=cfg['name'];folder=H/cfg['folder'];export=json.loads((folder/'export-1/manifest.json').read_text());group=next(g for g in s['groups'] if g['mesh'].endswith('SM_Island02_Twig01_Crown_A01.SM_Island02_Twig01_Crown_A01'));original=U.load_asset(group['mesh']);dest=cfg['directory']+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(dest);assert N.sha(folder/json.loads((folder/'authoring-config.json').read_text())['blend_name'])==export['blend_sha256'];screens=cfg.get('screens',json.loads((H/'simplification-config.json').read_text())['lod_screens']);count=len(export['rows']);before=dict(bounds=R.encode(original.get_bounds()),screens=list(sub.get_lod_screen_sizes(original)),build=[R.encode(sub.get_lod_build_settings(original,i)) for i in range(4)],defaults=[original.get_material(i).get_path_name() if original.get_material(i) else None for i in range(len(original.get_editor_property('static_materials')))])
 mesh=U.EditorAssetLibrary.duplicate_asset(group['mesh'],dest);assert mesh;N.module('import_navigation_runtime').common.enable_interchange_fbx()
 for row in export['rows']:
  assert N.sha(N.ROOT/row['fbx'])==row['fbx_sha256'];assert sub.import_lod(mesh,row['lod'],str(N.ROOT/row['fbx']))==row['lod']
 assert len(mesh.get_editor_property('static_materials'))==4
 for i in range(4):mesh.set_material(i,original.get_material(i))
 for lod,source in enumerate(cfg.get('build_source_lods',(0,0,1,2,3)[:count])):
  sub.set_lod_build_settings(mesh,lod,sub.get_lod_build_settings(original,source))
  for sec in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,sec)
 assert sub.set_lod_screen_sizes(mesh,screens);restore_bounds(N,original,mesh);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert [mesh.get_num_triangles(i) for i in range(count)]==[r['triangles'] for r in export['rows']]
 rows=[]
 for lod in range(count):
  sections=[]
  for i in range(mesh.get_num_sections(lod)):
   data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);files={};slot=sub.get_lod_material_slot(mesh,lod,i)
   for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:
    file=out/f'lod{lod}-section{i}-{key}.bin'
    with file.open('wb') as stream:array.array(typ,values).tofile(stream)
    files[key]=dict(path=str(file),sha256=N.sha(file))
   sections.append(dict(section=i,slot=slot,vertices=len(data[0]),triangles=len(data[1])//3,files=files,collision=sub.is_section_collision_enabled(mesh,lod,i)))
  rows.append(dict(lod=lod,sections=sections))
 r=dict(result='FOLIAGE_TRANSITION_IMPORTED_UNASSIGNED',name=name,mesh=mesh.get_path_name(),rows=rows,metadata_before=before,bounds=R.encode(mesh.get_bounds()),build_after=[R.encode(sub.get_lod_build_settings(mesh,i)) for i in range(count)],screens=list(sub.get_lod_screen_sizes(mesh)),group=group,default_materials=[mesh.get_material(i).get_path_name() if mesh.get_material(i) else None for i in range(4)]);N.write(folder/'native-import.json',r);return r

def restore_bounds(N,original,mesh):
 a=original.get_bounds();b=mesh.get_bounds();lo=[x-y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];hi=[x+y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];blo=[x-y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];bhi=[x+y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];positive=N.xyz(mesh.get_editor_property('positive_bounds_extension'));negative=N.xyz(mesh.get_editor_property('negative_bounds_extension'));dp=[max(0,x-y) for x,y in zip(hi,bhi)];dn=[max(0,x-y) for x,y in zip(blo,lo)];assert max(dp+dn)<5
 if max(dp+dn)>1e-7:
  mesh.set_editor_property('positive_bounds_extension',N.U.Vector(*[x+y for x,y in zip(positive,dp)]));mesh.set_editor_property('negative_bounds_extension',N.U.Vector(*[x+y for x,y in zip(negative,dn)]))
