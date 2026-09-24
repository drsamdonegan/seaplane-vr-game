"""Only replace the measured depth texture in current production ColumnShelf03."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/ArchFooting_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');base=read(H.with_name('horizon-water-v001')/'HorizonFiltered01.json');atlas=read(H/'atlas-manifest.json');image=H/'T_ArchFooting01_Bathymetry.png';assert N.sha(image)==atlas['image_sha256']
 assert W.graph_proof(N,U.load_asset(base['parent']))[0]==base['signature'];parent=U.load_asset(base['parent']);old=U.find_object(None,parent.get_path_name()+':MaterialExpressionTextureSample_1').get_editor_property('texture');assert old.get_path_name()=='/Game/SeaplaneVR/Islands/Island02/CoastColumn_V1Trial/T_CoastShelf03_Bathymetry.T_CoastShelf03_Bathymetry'
 assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/T_ArchFooting01_Bathymetry');task=U.AssetImportTask();task.filename=str(image);task.destination_path=DEST;task.destination_name='T_ArchFooting01_Bathymetry';task.automated=True;task.save=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0]);props={}
 for k in ('srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group'):
  value=old.get_editor_property(k);tex.set_editor_property(k,value);assert tex.get_editor_property(k)==value;props[k]=str(value)
 tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'));U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_ArchFooting01');U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1').set_editor_property('texture',tex);object3=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureObject_3');assert object3.get_editor_property('texture')==old;object3.set_editor_property('texture',tex);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()).replace(old.get_path_name(),tex.get_path_name()))
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only updated measured bathymetry differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_ArchFooting01');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 row=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,texture=tex.get_path_name(),texture_properties=props,compile_errors=errors,scope='Only the recess geometry depth texture changes. All current CoastalEnvelope20 shader equations retained; home atlas unchanged.',production_accepted=False)
 bindings={}
 for n in base['graph']['nodes']:
  if n['class']=='MaterialExpressionTextureObject' or n['class'].startswith('MaterialExpressionTextureSample'):
   suffix=n['node'].split(':')[-1];a=U.find_object(None,parent.get_path_name()+':'+suffix).get_editor_property('texture');b=U.find_object(None,mat.get_path_name()+':'+suffix).get_editor_property('texture');assert b==(tex if a==old else a),suffix;bindings[suffix]=dict(original=a.get_path_name() if a else None,candidate=b.get_path_name() if b else None)
 row['texture_bindings']=bindings;row['scope']='Only measured bathymetry sample/object changes; current HorizonFiltered01 equations, roof visibility, reflections and home atlas retained.'
 N.write(H/'water-manifest.json',row);return dict(result='SHALLOW_CORNER_MEASURED_WATER_SAVED',material=mi.get_path_name(),compile_errors=errors)
