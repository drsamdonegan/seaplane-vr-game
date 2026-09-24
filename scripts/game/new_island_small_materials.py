"""Island-only wood textures and simple source-faithful small-plant materials."""
def prepare(N,cfg,out,textures):
 U=N.U;p=cfg['leaf_cluster_materials']['wood_textures'];rows=[];wood={}
 for maps in p.values():
  for item in maps.values():
   if N.sha(N.ROOT/item['file'])!=item['sha256']:raise RuntimeError('Pinned small-tree source texture changed')
 for role,maps in p.items():
  wood[role]={}
  for channel,item in maps.items():
   name='T_Island02_'+role+'_'+channel;path=cfg['native_directory']+'/'+name
   if U.EditorAssetLibrary.does_asset_exist(path):raise RuntimeError('Fresh wood texture destination required')
   task=U.AssetImportTask();task.filename=str(N.ROOT/item['file']);task.destination_path=cfg['native_directory'];task.destination_name=name
   task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
   if len(task.imported_object_paths)!=1:raise RuntimeError('One source wood texture expected')
   tex=U.load_asset(task.imported_object_paths[0]);tex.set_editor_property('srgb',channel=='Base');tex.set_editor_property('flip_green_channel',channel=='Normal')
   tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_NORMALMAP if channel=='Normal' else U.TextureCompressionSettings.TC_GRAYSCALE if channel=='Roughness' else U.TextureCompressionSettings.TC_DEFAULT)
   tex.set_virtual_texture_streaming(False);U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
   if [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]!=item['size']:raise RuntimeError('Wood texture dimensions differ')
   if not U.EditorAssetLibrary.save_loaded_asset(tex,False):raise RuntimeError('Wood texture save failed')
   wood[role][channel]=tex;rows.append(dict(role=role,channel=channel,path=tex.get_path_name(),source=item))
 textures['_wood']=wood;N.write(out/'small-wood-textures.json',rows)
def configure(N,cfg,role,mat,textures,out):
 U=N.U;E=U.MaterialEditingLibrary;p=cfg['leaf_cluster_materials'];source=textures['_wood'][role]
 for expression in list(E.get_material_expressions(mat)):E.delete_material_expression(mat,expression)
 mat.set_editor_property('two_sided',False);mat.set_editor_property('blend_mode',U.BlendMode.BLEND_OPAQUE);mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_DEFAULT_LIT)
 def node(kind,**properties):
  n=E.create_material_expression(mat,getattr(U,'MaterialExpression'+kind))
  for key,value in properties.items():n.set_editor_property(key,value)
  return n
 for channel,prop in [('Base','BASE_COLOR'),('Normal','NORMAL'),('Roughness','ROUGHNESS')]:
  sampler=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if channel=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE if channel=='Roughness' else U.MaterialSamplerType.SAMPLERTYPE_COLOR
  n=node('TextureSample',texture=source[channel],sampler_type=sampler)
  if not E.connect_material_property(n,'R' if channel=='Roughness' else 'RGB',getattr(U.MaterialProperty,'MP_'+prop)):raise RuntimeError('Wood material connection failed')
 if not E.connect_material_property(node('Constant',r=p['specular']),'',U.MaterialProperty.MP_SPECULAR):raise RuntimeError('Wood specular connection failed')
 N.write(out/(role+'-source-material.json'),dict(role=role,textures={k:v.get_path_name() for k,v in source.items()},specular=p['specular']))
def verify(N,cfg,out):
 U=N.U;E=U.MaterialEditingLibrary;rows=[]
 for role,maps in cfg['leaf_cluster_materials']['wood_textures'].items():
  material=U.load_asset(cfg['native_directory']+'/M_Island02_'+role)
  actual={n.get_editor_property('texture').get_path_name():n for n in E.get_material_expressions(material) if isinstance(n,U.MaterialExpressionTextureSample)}
  if len(actual)!=3:raise RuntimeError('Exactly three wood maps expected')
  for channel,item in maps.items():
   path=cfg['native_directory']+'/T_Island02_'+role+'_'+channel;tex=U.load_asset(path)
   if tex.get_path_name() not in actual:raise RuntimeError('Source wood texture binding differs')
   if bool(tex.get_editor_property('srgb'))!=(channel=='Base') or bool(tex.get_editor_property('flip_green_channel'))!=(channel=='Normal') or tex.get_editor_property('virtual_texture_streaming'):raise RuntimeError('Wood colour/normal settings differ')
   if [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]!=item['size']:raise RuntimeError('Wood texture size differs')
   if N.sha(N.ROOT/item['file'])!=item['sha256']:raise RuntimeError('Source wood input changed')
  signature,graph=N.module('new_island_water_native').graph_proof(N,material);N.write(out/(role+'-wood-graph.json'),graph);rows.append(dict(role=role,graph_signature=signature))
 return rows
