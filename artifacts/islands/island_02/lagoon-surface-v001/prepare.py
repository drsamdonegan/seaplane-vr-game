"""Sheltered wave hierarchy and matching reflection roughness inside the lagoon."""
from pathlib import Path
import json,copy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water')
 base=read(H.with_name('coherent-offshore-v001')/'fields-manifest.json')['candidates']['CoastalEnvelope20']
 assert not (H/'candidate.json').exists() and not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_LagoonSurface01')
 original=U.load_asset(base['parent']);sig,graph=W.graph_proof(N,original);assert sig==base['signature'];V.C.equal(graph,base['graph'],'Accepted source graph exact')
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_LagoonSurface01');assert mat
 expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()))
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_14');old=node.get_editor_property('code');code=old
 marker=' float2 q=P.xy-float2(243669.6,324892.8);'
 assert code.count(marker)==1
 code=code.replace(marker,marker+'\n float2 local=float2(.8*q.x-.6*q.y,.6*q.x+.8*q.y);\n float shelter=1-smoothstep(.75,1.15,length(local/float2(9500,10500)));')
 waves=[(190,.075,38,360,.035,35),(137,.060,32,190,.026,28),(91,.055,26,110,.019,23),(64,.045,22,70,.012,19),(43,.035,18,43,.006,17),(29,.025,15,29,.003,15)]
 old_tokens=['190,.075,38','137,.060,32','91,.055,26','64,.045,22','43,.035,18','29,.025,15']
 for token,(w,s,v,nw,ns,nv) in zip(old_tokens,waves):
  assert code.count(token)==1
  code=code.replace(token,f'lerp({w},{nw},shelter),lerp({s},{ns},shelter),lerp({v},{nv},shelter)')
 needle='N.xy/max(N.z,.1)*.08+g*1.5*smoothstep(12,90,D.x)';assert code.count(needle)==1
 code=code.replace(needle,'N.xy/max(N.z,.1)*lerp(.08,.035,shelter)+g*lerp(1.5,1.4,shelter)*smoothstep(12,lerp(90,180,shelter),D.x)')
 node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code
 # Reuse the existing lagoon mask. It returns zero at the home island and includes
 # foam/depth fades, keeping the original water and foam finish outside this basin.
 g=N.module('build_forest_floor_materials').Graph(mat)
 oldrough=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)
 mask=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_25')
 pos=U.find_object(None,mat.get_path_name()+':MaterialExpressionWorldPosition_5')
 roughcode='''[branch] if(M<=0)return Old;
struct Patch {
 float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
 float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Patch patch;
float calm=patch.n((P.xy-float2(243669.6,324892.8))/1400);
return lerp(Old,lerp(.16,.20,calm),saturate(M));'''
 rough=g.custom('Sheltered lagoon reflection roughness',roughcode,dict(Old=oldrough,M=mask,P=pos),1);g.out(rough,'ROUGHNESS')
 for index in (27,30):
  reflection=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));g.link(rough,reflection,'Rough');entry=next(n for n in expected['nodes'] if n['node']==reflection.get_path_name());j=entry['input_pin_names'].index('Rough');entry['input_nodes_in_native_order'][j]=rough.get_path_name();entry['input_source_outputs'][j]['node']=rough.get_path_name()
 expected['outputs']['MP_ROUGHNESS']['node']=rough.get_path_name()
 errors=list(E.recompile_material(mat));assert not errors,errors
 sig,actual=W.graph_proof(N,mat);new=next(n for n in actual['nodes'] if n['node']==rough.get_path_name());assert new['class']=='MaterialExpressionCustom' and new['properties']==dict(description='Sheltered lagoon reflection roughness',code=roughcode);assert new['input_pin_names']==['Old','M','P'];assert new['input_nodes_in_native_order']==[oldrough.get_path_name(),mask.get_path_name(),pos.get_path_name()];assert [v['node'] for v in new['input_source_outputs']]==new['input_nodes_in_native_order'];assert [v['output'] for v in new['input_source_outputs']]==['','','XYZ']
 expected['nodes'].append(new);expected['nodes'].sort(key=lambda n:n['node']);V.C.equal(actual,expected,'Only declared local wave formulas, lagoon roughness and reflection roughness links changed')
 for prop in ('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections'):assert mat.get_editor_property(prop)==original.get_editor_property(prop)
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_LagoonSurface01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
 def params(asset):return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)} for kind in ('scalar','vector','texture')}
 values=params(U.load_asset(base['material']));V.C.equal(params(mi),values,'Water parameters and provider collection unchanged');assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 packages=[]
 for asset in (mat,mi):
  file=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages.append(dict(path=file.relative_to(N.ROOT).as_posix(),sha256=N.sha(file)))
 statistics=E.get_statistics(mat);r=dict(result='LAGOON_SURFACE_CANDIDATE_SAVED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=actual,packages=packages,compile_errors=errors,parameters=values,normal_before=old,normal_after=code,roughness_code=roughcode,statistics={k:int(statistics.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_samplers')},scope='Six existing wave bands keep exact original behavior outside local lagoon shelter. Inside, dominant wavelengths lengthen and fine slopes weaken; lagoon-only roughness drives both BRDF and cubemap mip. Depth/colour/opacity/foam/refraction/displacement and physical waves unchanged.',whole_goal_accepted=False)
 N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','parameters','normal_before','normal_after','roughness_code')}
