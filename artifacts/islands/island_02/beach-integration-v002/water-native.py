"""Copy accepted water and replace only its destination optical-depth texture."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BeachGradingWater_V1Trial'
OLD_PARENT='/Game/SeaplaneVR/Islands/Island02/HorizonWater_V1Trial/M_HorizonFiltered01.M_HorizonFiltered01'
OLD_MI='/Game/SeaplaneVR/Islands/Island02/HorizonWater_V1Trial/MI_HorizonFiltered01.MI_HorizonFiltered01'
OLD_TEX='/Game/SeaplaneVR/Islands/Island02/CoastColumn_V1Trial/T_CoastShelf03_Bathymetry.T_CoastShelf03_Bathymetry'
PROPS=('srgb','compression_settings','address_x','address_y','virtual_texture_streaming','filter','mip_gen_settings','lod_group')
def parameters(U,R,mi):
 E=U.MaterialEditingLibrary
 return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
def inspect(N,s):
 U=N.U;W=N.module('new_island_water_native');R=N.module('probe_production_water');E=U.MaterialEditingLibrary;mi=U.load_asset(OLD_MI);mat=U.load_asset(OLD_PARENT);tex=U.load_asset(OLD_TEX);assert mi.get_editor_property('parent')==mat
 rows=[(ak,ck,c) for ak,a in s['before']['actors'].items() for ck,c in a['components'].items() if c.get('materials')==[OLD_MI]];assert len(rows)==1;ak,ck,c=rows[0];signature,graph=W.graph_proof(N,mat)
 r=dict(actor=ak,component=ck,component_record=c,parent=OLD_PARENT,material=OLD_MI,texture=OLD_TEX,graph_signature=signature,parameters=parameters(U,R,mi),texture_settings={k:R.encode(tex.get_editor_property(k)) for k in PROPS},size=[tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]);N.write(H/'water-inspection.json',r);N.write(H/'water-source-graph.json',graph);return r
def prepare(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;R=N.module('probe_production_water');q=json.loads((H/'water-inspection.json').read_text());a=json.loads((H/'atlas-manifest.json').read_text());export=json.loads((H/'export-manifest.json').read_text());assert a['source_sha256']==export['source_sha256'];path=H/'T_BeachGrading02_Bathymetry.png';assert N.sha(path)==a['image_sha256'];names=['T_BeachGrading02_Bathymetry','M_BeachGrading02_Water','MI_BeachGrading02_Water'];assert not any(U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name) for name in names)
 old=U.load_asset(OLD_TEX);parent=U.load_asset(OLD_PARENT);mi=U.load_asset(OLD_MI);assert parameters(U,R,mi)==q['parameters'];assert {k:R.encode(old.get_editor_property(k)) for k in PROPS}==q['texture_settings']
 task=U.AssetImportTask();task.filename=str(path);task.destination_path=DEST;task.destination_name=names[0];task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0])
 for k in PROPS:
  if k!='virtual_texture_streaming':tex.set_editor_property(k,old.get_editor_property(k))
 tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'));U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert {k:R.encode(tex.get_editor_property(k)) for k in PROPS}==q['texture_settings'];assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==q['size'];assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 mat=U.EditorAssetLibrary.duplicate_asset(OLD_PARENT,DEST+'/'+names[1]);assert mat;nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureSample,U.MaterialExpressionTextureObject)) and n.get_editor_property('texture')==old];assert len(nodes)==2;[n.set_editor_property('texture',tex) for n in nodes]
 before_sig,signature,before,after=N.module('new_island_water_coast_native').exact_graph(N,parent,mat,dict(old_texture=OLD_TEX,texture=tex.get_path_name()));assert before_sig==q['graph_signature'];N.write(out/'candidate-water-graph.json',after);bindings=lambda m:{n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(m) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')};expected_bindings={k:(tex.get_path_name() if v==OLD_TEX else v) for k,v in bindings(parent).items()};assert bindings(mat)==expected_bindings;N.write(out/'direct-texture-bindings.json',expected_bindings);errors=E.recompile_material(mat);assert errors is not None and not list(errors),'Water material compile failed: '+str(errors)
 for k in R.PROPERTIES+('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections'):assert mat.get_editor_property(k)==parent.get_editor_property(k)
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False);candidate=U.EditorAssetLibrary.duplicate_asset(OLD_MI,DEST+'/'+names[2]);assert candidate;E.set_material_instance_parent(candidate,mat);E.update_material_instance(candidate);assert parameters(U,R,candidate)==q['parameters'];assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
 r=dict(result='SHORELINE_FORM1_WATER_PREPARED_UNASSIGNED',source_sha256=export['source_sha256'],image_sha256=a['image_sha256'],texture=tex.get_path_name(),parent=mat.get_path_name(),material=candidate.get_path_name(),graph_signature=signature,source_graph_signature=before_sig,compile_errors=list(errors),parameters=parameters(U,R,candidate),scope='Only destination atlas texture differs in copied parent. All accepted wave/colour/scatter logic, parameters, material flags and home atlas exact.');N.write(H/'water-manifest.json',r);return r
def select(N,s,candidate,expected):
 U=N.U;q=json.loads((H/'water-inspection.json').read_text());m=json.loads((H/'water-manifest.json').read_text());path=m['material'] if candidate else q['material'];c=U.find_object(None,q['component']);assert c.get_material(0).get_path_name() in [m['material'],q['material']]
 with U.ScopedEditorTransaction('Match optical atlas to beach shelf'):
  c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path))
 for key in ('materials','override_materials'):expected['actors'][q['actor']]['components'][q['component']][key]=[path]
