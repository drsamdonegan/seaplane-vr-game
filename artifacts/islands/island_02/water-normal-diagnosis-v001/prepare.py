"""One normal-only change from rejected WaterSun01; production remains untouched."""
import json,math
DEST='/Game/SeaplaneVR/Islands/Island02/WaterFacet_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def run(N,H,name):
 assert name=='WaterFacet01';U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=read(H.with_name('water-sun-response-v001')/'WaterSun01.json')
 assert not (H/(name+'.json')).exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
 original=U.load_asset(old['parent']);assert W.graph_proof(N,original)[0]==old['signature']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_'+name);assert mat
 nodes={n.get_name():n for n in E.get_material_expressions(mat)};node=nodes['MaterialExpressionCustom_14'];before=node.get_editor_property('code')
 needle=' localN=normalize(float3(';assert before.count(needle)==1
 # Slopes are comparable to the existing .18^2 GGX width, with independently filtered wavelengths.
 rows=[dict(wavelength_cm=9,angle_deg=22,slope=.032,speed_cm_s=18,offset=1.1),dict(wavelength_cm=14,angle_deg=77,slope=.0256,speed_cm_s=23,offset=5.2),dict(wavelength_cm=21,angle_deg=139,slope=.0192,speed_cm_s=28,offset=8.6)]
 lines=[' // Resolved fine lagoon facets share the surface/reflection/sun normal.']
 for row in rows:
  angle=math.radians(row['angle_deg']);x,y=math.cos(angle),math.sin(angle)
  lines.append(' g+=waves.gradient(q,T,float2(%.12g,%.12g),%.12g,%.12g,%.12g,%.12g)*shelter;'%(x,y,row['wavelength_cm'],row['slope'],row['speed_cm_s'],row['offset']))
 code=before.replace(needle,'\n'.join(lines)+'\n'+needle);node.set_editor_property('code',code)
 (H/(name+'.hlsl')).write_text(code.rstrip()+'\n')
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node']==node.get_path_name():row['properties']['code']=code
 sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only shared lagoon normal Custom14 changes from rejected sun parent')
 bindings={};original_nodes={n.get_name():n for n in E.get_material_expressions(original)}
 for key,n in nodes.items():
  if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
   t=n.get_editor_property('texture');assert t==original_nodes[key].get_editor_property('texture');bindings[key]=t.get_path_name() if t else None
 V.C.equal(bindings,old['texture_bindings'],'All11texture bindings preserved')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 params={key:[v.export_text() for v in mi.get_editor_property(key)] for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values')};V.C.equal(params,old['instance_parameters'],'All instance parameters preserved')
 stats=E.get_statistics(mi);statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')};assert statistics['num_samplers']<=16
 files={}
 for asset in (mat,mi):
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 result=dict(result='WATER_FACET01_SAVED_UNASSIGNED',name=name,parent=mat.get_path_name(),material=mi.get_path_name(),parent_candidate='WaterSun01 REJECTED',signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,instance_parameters=params,texture_bindings=bindings,fine_waves=rows,scope='One normal-only experiment relative to rejected sun candidate; keeps original six lagoon waves, direct lobe/filtering, reflection filtering and all opacity/depth unchanged. New short waves use existing phase-footprint filtering and shelter/depth/foam fades. Outside lagoon shelter unchanged.',production_accepted=False)
 N.write(H/(name+'.json'),result);return {k:v for k,v in result.items() if k not in ('graph','packages','instance_parameters','texture_bindings')}
