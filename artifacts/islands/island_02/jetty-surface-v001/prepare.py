"""Photographed paint weathering at physical UV scale, plus existing scanned wood roughness."""
import json
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');content=N.ROOT/'unreal/SeaplaneVR/Content';proof=dict(materials={},proof={},textures={});textures={}
 assert not s['candidates'] and not (H/'prepared.json').exists()
 source=json.loads((H/'rust-source/manifest.json').read_text())
 for row in source['files']:
  f=H/'rust-source'/row['file'];assert N.sha(f)==row['sha256'];role='Base' if '_diff_' in f.name else 'Normal' if '_nor_dx_' in f.name else 'ARM';name='T_JettyRust_'+role;assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name)
  task=U.AssetImportTask();task.filename=str(f);task.destination_path=DEST;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;t=U.load_asset(task.imported_object_paths[0]);assert isinstance(t,U.Texture2D)
  t.set_editor_property('srgb',role=='Base');t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_MASKS);t.set_editor_property('max_texture_size',2048);t.set_editor_property('flip_green_channel',False);t.set_virtual_texture_streaming(False);U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(t,False);textures[role]=t;proof['textures'][role]=dict(path=t.get_path_name(),source_sha256=row['sha256'],max_size=2048,source_size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()])
 for role in ('wood','pale_barrel','blue_barrel'):
  src=next(k for k in s['materials'] if k.endswith('M_CoveArrival_'+role));original=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==original['signature'];dest=DEST+'/M_JettySurface01_'+role;assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat;G=N.module('build_forest_floor_materials').Graph(mat)
  if role=='wood':
   arm=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and 'T_DockWood_ARM.' in n.get_editor_property('texture').get_path_name());rough=G.custom('Weathered wood grain roughness','return clamp(.60+.34*R.g,.64,.94);',dict(R=arm),1);G.out(rough,'ROUGHNESS');outputs=['MP_ROUGHNESS']
  else:
   uv=G.node('TextureCoordinate');samples={}
   for key,t in textures.items():
    sample=G.node('TextureSample',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if key=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if key=='Base' else U.MaterialSamplerType.SAMPLERTYPE_MASKS,sampler_source=U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);G.link(uv,sample,'UVs');samples[key]=sample
   tint='float3(.65,.62,.45)' if role=='pale_barrel' else 'float3(.068,.20,.25)'
   color=G.custom('Photographed paint and corrosion, preserve barrel palette',f'float rust=smoothstep(.32,.72,(B.r-B.b)/max(B.r,.04));return lerp(B*{tint},B*.45,rust);',dict(B=samples['Base']),3);G.out(color,'BASE_COLOR')
   normal=G.custom('Subtle pitted paint normal','return normalize(float3(N.xy*.40,lerp(1.0,N.z,.40)));',dict(N=samples['Normal']),3);G.out(normal,'NORMAL')
   rough=G.custom('Paint and oxidation roughness','return clamp(R.g*.94,.48,.94);',dict(R=samples['ARM']),1);G.out(rough,'ROUGHNESS');outputs=['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS']
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));nodes={n['node']:n for n in normalized['nodes']}
  for row in original['graph']['nodes']:V.C.equal(nodes[row['node']],row,'Every original material node exact')
  for key,value in original['graph']['outputs'].items():
   if key not in outputs:V.C.equal(normalized['outputs'][key],value,'Undeclared material output exact')
  V.C.equal(normalized['settings'],original['graph']['settings'],'All material settings exact');proof['materials'][src]=mat.get_path_name();proof['proof'][src]=dict(signature=sig,graph=graph,changed_outputs=outputs,compile_errors=errors);s['candidates'][src]=mat.get_path_name();N.write(H/'prepared.json',proof)
 return dict(result='JETTY_SURFACE01_PREPARED_UNASSIGNED',materials=len(s['candidates']),textures=len(textures),source_cycles=0,native_cycles=1)
