"""Duplicate fine shrubs and import versioned compact geometry in every LOD."""
from pathlib import Path
import json,array,hashlib,re
H=Path(__file__).parent
def main(N,index,out):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);R=N.module('probe_production_water');name='SM_Island02_ShrubSprays01_'+index;original=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShrubDetail_V1Trial/'+name);newname=name.replace('ShrubSprays01','CompactShrubs01');dest='/Game/SeaplaneVR/Islands/Island02/CompactShrubs_V1Trial/'+newname
 assert original and not U.EditorAssetLibrary.does_asset_exist(dest)
 def dump(mesh,lod,folder=None):
  sections=[]
  for i in range(mesh.get_num_sections(lod)):
   data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);files={};slot=sub.get_lod_material_slot(mesh,lod,i)
   for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:
    payload=array.array(typ,values).tobytes();record=dict(sha256=hashlib.sha256(payload).hexdigest())
    if folder:
     file=folder/f'lod{lod}-section{i}-{key}.bin';file.write_bytes(payload);record['path']=str(file)
    files[key]=record
   sections.append(dict(section=i,slot=slot,vertices=len(data[0]),triangles=len(data[1])//3,files=files,collision=sub.is_section_collision_enabled(mesh,lod,i)))
  return dict(lod=lod,sections=sections)
 stable=lambda v:re.sub(r'0x[0-9A-Fa-f]+','ADDR',R.encode(v))
 metadata=dict(bounds=stable(original.get_bounds()),screens=list(sub.get_lod_screen_sizes(original)),build=[stable(sub.get_lod_build_settings(original,i)) for i in range(4)],materials=[original.get_material(i).get_path_name() for i in range(3)],unchanged_lods=[dump(original,i) for i in (0,1,3)])
 export=json.loads((H/'export-1/manifest.json').read_text());rows=sorted([x for x in export['rows'] if x['name']==newname],key=lambda x:x['lod']);assert len(rows)==4
 assert N.sha(H/'CompactShrubs01.blend')==export['blend_sha256'];N.write(out/'before.json',metadata)
 mesh=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest);assert mesh;N.module('import_navigation_runtime').common.enable_interchange_fbx()
 for row in rows:
  lod=row['lod'];assert N.sha(N.ROOT/row['fbx'])==row['fbx_sha256'];assert sub.import_lod(mesh,lod,str(N.ROOT/row['fbx']))==lod
  sub.set_lod_build_settings(mesh,lod,sub.get_lod_build_settings(original,lod))
  for i in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,sub.is_section_collision_enabled(original,lod,i),lod,i)
 assert len(mesh.get_editor_property('static_materials'))==3
 for i in range(3):mesh.set_material(i,original.get_material(i))
 assert sub.set_lod_screen_sizes(mesh,metadata['screens']);assert [mesh.get_num_triangles(i) for i in range(4)]==[31907,22874,8285,1587]
 assert [stable(sub.get_lod_build_settings(mesh,i)) for i in range(4)]==metadata['build'];assert list(sub.get_lod_screen_sizes(mesh))==metadata['screens'];assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
 record=dict(result='COMPACT_SHRUB_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),index=index,original=original.get_path_name(),lods=[dump(mesh,i,out) for i in range(4)],metadata_before=metadata,bounds_after=stable(mesh.get_bounds()),asset_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CompactShrubs_V1Trial'/(newname+'.uasset')))
 N.write(H/('native-import-'+index+'.json'),record);return dict(result=record['result'],mesh=record['mesh'])
