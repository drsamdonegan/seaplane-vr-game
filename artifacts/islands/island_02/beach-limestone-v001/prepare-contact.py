"""Retain current beach shading; replace only its static stone-contact texture."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V2Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');old=read(H/'ground-materials.json')['1'];source=read(H/'contact02-manifest.json');assert source['saved_reopened'] and source['device']=='CUDA';assert N.sha(Path(source['texture']))==source['texture_sha256'];assert N.sha(Path(source['source']))==source['sha256'];assert W.graph_proof(N,U.load_asset(old['parent']))[0]==old['signature'];assert not (H/'contact-candidate.json').exists()
 texpath=DEST+'/T_BeachContactScanned02';matpath=DEST+'/M_MineralBeachScanned02';mipath=DEST+'/MI_MineralBeachScanned02'
 for path in (texpath,matpath,mipath):assert not U.EditorAssetLibrary.does_asset_exist(path)
 task=U.AssetImportTask();task.filename=source['texture'];task.destination_path=DEST;task.destination_name='T_BeachContactScanned02';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);tex=U.load_asset(texpath);assert tex
 for name,value in dict(srgb=False,compression_settings=U.TextureCompressionSettings.TC_GRAYSCALE,mip_gen_settings=U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,address_x=U.TextureAddress.TA_CLAMP,address_y=U.TextureAddress.TA_CLAMP).items():tex.set_editor_property(name,value)
 U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],matpath);assert mat;oldtex='/Game/SeaplaneVR/Islands/Island02/BeachOcclusion_V1Trial/T_BeachContactOcclusion02.T_BeachContactOcclusion02';changed=[]
 for n in E.get_material_expressions(mat):
  if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture') and n.get_editor_property('texture').get_path_name()==oldtex:n.set_editor_property('texture',tex);changed.append(n.get_name())
 assert changed==['MaterialExpressionTextureSample_14'];expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()).replace(oldtex,tex.get_path_name()));sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only contact texture pointer changes in the entire beach shader graph')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],mipath);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 def params(asset):return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)} for kind in ('scalar','vector','texture')}
 values=params(U.load_asset(old['material']));V.C.equal(params(mi),values,'Beach shading parameters unchanged');statistics={}
 for asset in (U.load_asset(old['material']),mi):
  stats=E.get_statistics(asset);statistics[asset.get_path_name()]={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
 assert len(set(tuple(x.values()) for x in statistics.values()))==1
 packages=[]
 for asset in (tex,mat,mi):
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages.append(dict(path=p.relative_to(N.ROOT).as_posix(),sha256=N.sha(p)))
 r=dict(result='SCANNED_STONE_CONTACT_MATERIAL_SAVED',material=mi.get_path_name(),parent=mat.get_path_name(),texture=tex.get_path_name(),signature=sig,graph=graph,packages=packages,statistics=statistics,parameters=values,compile_errors=errors,scope='Existing MineralBeach02 unchanged except contact-occlusion texture from exact new1855stone silhouettes. No whiten/tint/normal/roughness changes. Not yet promoted.',whole_goal_accepted=False);N.write(H/'contact-candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','parameters')}
