"""Copy current water, change only the local cubemap's pixel-footprint filtering."""
import json,copy
DEST='/Game/SeaplaneVR/Islands/Island02/ReflectionFilter_V1Trial'
def run(N,H,name):
 assert name=='ReflectionFilter01'
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=json.loads((H/'inspection.json').read_text())
 assert not (H/(name+'.json')).exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
 original=U.load_asset(old['parent']);assert W.graph_proof(N,original)[0]==old['signature']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_'+name);assert mat
 nodes={n.get_name():n for n in E.get_material_expressions(mat)};node=nodes['MaterialExpressionCustom_27'];before=node.get_editor_property('code')
 needle='float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7).rgb;'
 assert before.count(needle)==1
 replacement='''// Filter only the local lagoon cubemap by its actual screen footprint.
uint width,height,levels;Cube.GetDimensions(0,width,height,levels);
float footprint=.5*float(width)*max(length(ddx(direction)),length(ddy(direction)));
float sampleMip=clamp(max(rough*7,log2(max(footprint,1.0))),0,float(levels-1));
float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,sampleMip).rgb;'''
 code=before.replace(needle,replacement);node.set_editor_property('code',code)
 (H/(name+'.hlsl')).write_text(code+'\n')
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node']==node.get_path_name():row['properties']['code']=code
 sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only local lagoon reflection Custom27 code; all graph inputs/outputs/settings unchanged')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['sea_material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 params={}
 for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values'):
  a=[v.export_text() for v in U.load_asset(old['sea_material']).get_editor_property(key)];b=[v.export_text() for v in mi.get_editor_property(key)];V.C.equal(a,b,'Preserved original instance '+key);params[key]=a
 stats=E.get_statistics(mi);statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
 files={}
 for asset in (mat,mi):
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='LOCAL_REFLECTION_FILTER_SAVED_UNASSIGNED',name=name,parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,instance_parameters=params,changed_node=node.get_path_name(),production_accepted=False)
 N.write(H/(name+'.json'),r);return {k:v for k,v in r.items() if k not in ('graph','packages','instance_parameters')}
