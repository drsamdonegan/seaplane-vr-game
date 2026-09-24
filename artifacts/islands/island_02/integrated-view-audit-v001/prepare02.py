"""One additive exterior wash expression on a copy of the inspected material."""
import json
DEST='/Game/SeaplaneVR/Islands/Island02/CoastWash_V1Trial'
def run(N,H,name):
 assert name=='CoastWash02'
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=json.loads((H/'inspection.json').read_text())
 assert not (H/(name+'.json')).exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
 original=U.load_asset(old['parent']);assert W.graph_proof(N,original)[0]==old['signature']
 proof=json.loads((H/'shore-distance.json').read_text());image=H/'T_CoastWash02_Distance.png';assert N.sha(image)==proof['texture_sha256']
 assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/T_CoastWash02_Distance')
 task=U.AssetImportTask();task.filename=str(image);task.destination_path=DEST;task.destination_name='T_CoastWash02_Distance';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1
 texture=U.load_asset(task.imported_object_paths[0]);texture.set_editor_property('srgb',False);texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE);texture.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);texture.set_editor_property('address_y',U.TextureAddress.TA_CLAMP);texture.set_virtual_texture_streaming(False);texture.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_NO_MIPMAPS);U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(texture,False)
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_'+name);assert mat
 nodes={n.get_name():n for n in E.get_material_expressions(mat)};foam=nodes['MaterialExpressionCustom_6']
 g=N.module('build_forest_floor_materials').Graph(mat)
 atlas=g.node('TextureObject',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
 new=g.custom('Island02 measured exterior rock wash',(H/'coast-wash02.hlsl').read_text(),dict(Old=foam,P=nodes['MaterialExpressionWorldPosition_2'],Shore=atlas,T=nodes['MaterialExpressionTime_1'],Froth=nodes['MaterialExpressionTextureObject_0']),1)
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()));changed=[]
 for row in expected['nodes']:
  for i,source in enumerate(row['input_source_outputs']):
   if source['node']==foam.get_path_name():
    pin=row['input_pin_names'][i];g.link(new,nodes[row['node'].split(':')[-1]],pin);source['node']=new.get_path_name();row['input_nodes_in_native_order'][i]=new.get_path_name();changed.append([row['node'],pin])
 sig,graph=W.graph_proof(N,mat);expected['nodes'].extend(n for n in graph['nodes'] if n['node'] in (new.get_path_name(),atlas.get_path_name()));expected['nodes'].sort(key=lambda n:n['node']);V.C.equal(graph,expected,'One additive measured wash expression, texture object and declared downstream links only')
 assert len(changed)>2 and len(graph['nodes'])==len(old['graph']['nodes'])+2
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['sea_material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 params={}
 for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values'):
  a=[v.export_text() for v in U.load_asset(old['sea_material']).get_editor_property(key)];b=[v.export_text() for v in mi.get_editor_property(key)];V.C.equal(a,b,'Original instance '+key);params[key]=a
 stats=E.get_statistics(mi);statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
 files={}
 for asset in (mat,mi,texture):
  path=asset.get_path_name();f=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='COAST_WASH_VARIANT_SAVED',name=name,parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,changed_links=changed,instance_parameters=params,production_accepted=False)
 N.write(H/(name+'.json'),r);return {k:v for k,v in r.items() if k not in ('graph','packages','instance_parameters')}
