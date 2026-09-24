from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BeachLight_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=read(H/'inspection.json')['materials'][0];assert not (H/'candidate.json').exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_BeachLight01');assert W.graph_proof(N,U.load_asset(old['parent']))[0]==old['signature'];assert N.sha(H/'T_LagoonWaterDistance01.png')==read(H/'field.json')['sha256']
 task=U.AssetImportTask();task.filename=str(H/'T_LagoonWaterDistance01.png');task.destination_path=DEST;task.destination_name='T_LagoonWaterDistance01';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);tex=U.load_asset(DEST+'/T_LagoonWaterDistance01');assert tex
 for name,value in dict(srgb=False,compression_settings=U.TextureCompressionSettings.TC_MASKS,never_stream=True,address_x=U.TextureAddress.TA_CLAMP,address_y=U.TextureAddress.TA_CLAMP,filter=U.TextureFilter.TF_BILINEAR,virtual_texture_streaming=False).items():tex.set_editor_property(name,value)
 U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_BeachLight01');assert mat;g=N.module('build_forest_floor_materials').Graph(mat);nodes={n.get_name():n for n in E.get_material_expressions(mat)};oldout=old['graph']['outputs']['MP_EMISSIVE_COLOR'];source=nodes[oldout['node'].split(':')[-1]]
 term=g.custom('Measured separation from lagoon water softens dry beach caustics',(H/'shore-receiver.hlsl').read_text(),dict(Old=source,P=g.node('WorldPosition'),T=g.node('TextureObject',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS)),3);g.out(term,'EMISSIVE_COLOR')
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()));sig,graph=W.graph_proof(N,mat);known={n['node'] for n in expected['nodes']};V.C.equal([n for n in graph['nodes'] if n['node'] in known],expected['nodes'],'All existing limestone/caustic nodes exact');V.C.equal(graph['settings'],expected['settings'],'Existing material settings exact')
 for name,connection in expected['outputs'].items():
  if name!='MP_EMISSIVE_COLOR':V.C.equal(graph['outputs'][name],connection,'Preserved '+name)
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_BeachLight01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 R=N.module('probe_production_water')
 def params(asset):return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)} for kind in ('scalar','vector','texture')}
 values=params(U.load_asset(old['material']));V.C.equal(params(mi),values,'All inherited cliff/caustic parameters exact');statistics={}
 for asset in (U.load_asset(old['material']),mi):
  stats=E.get_statistics(asset);statistics[asset.get_path_name()]={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
 assert statistics[mi.get_path_name()]['num_samplers']<=16
 packages=[]
 for asset in (tex,mat,mi):
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages.append(dict(path=p.relative_to(N.ROOT).as_posix(),sha256=N.sha(p)))
 record=dict(result='BEACH_LIGHT_CANDIDATE_SAVED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,packages=packages,statistics=statistics,parameters=values,compile_errors=errors,scope='Additional multiplier only on reflected cliff emissive, behind beach. Existing caustic shape/time, limestone material, beach, water, geometry, home and controls unchanged.',whole_goal_accepted=False);N.write(H/'candidate.json',record);return {k:v for k,v in record.items() if k not in ('graph','parameters')}
