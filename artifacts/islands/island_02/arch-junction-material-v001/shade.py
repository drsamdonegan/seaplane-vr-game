from pathlib import Path
import json

def inspect(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;P=N.module('probe_production_water');P.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code');P.OUTPUTS+=('MP_EMISSIVE_COLOR','MP_AMBIENT_OCCLUSION');c=U.find_object(None,s['targets']['cliff']);errors=[];tracked=set();graphs={};textures={};materials=[]
 for i in [0,1,2,3,4]:
  a=c.get_material(i);materials.append(dict(slot=i,**P.material(U,a,errors,tracked,graphs,textures)))
 assert not errors,errors
 docs={k:getattr(E,k).__doc__ for k in ['duplicate_material_expression','create_material_expression','connect_material_expressions','get_material_expression_input_names'] if hasattr(E,k)}
 packages={}
 for path in tracked:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset')
  if p.exists():packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 r=dict(result='CURRENT_ROCK_SEABED_INSPECTED',materials=materials,graphs=graphs,textures=textures,packages=packages,api_docs=docs)
 N.write(H/'shade-inspection-complete.json',r);return dict(result=r['result'],slots=[x['path'] for x in materials],graphs=len(graphs),packages=len(packages))


def prepare(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');assert s['selected']=='Original'
 inspected=json.loads((H/'shade-inspection-complete.json').read_text());recipe=json.loads((H/'recipe.json').read_text());dest=recipe['destination'];assert not E is None
 for p,d in inspected['packages'].items():assert N.sha(N.ROOT/p)==d
 assert not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh destination required'
 rock=inspected['materials'][0];bed=inspected['materials'][1];rg=inspected['graphs'][rock['parent_chain'][-1]];bg=inspected['graphs'][bed['parent_chain'][-1]]
 assert not rg['settings']['tangent_space_normal'] and bg['settings']['tangent_space_normal']
 for row in bg['nodes']:
  assert len(row['input_pin_names'])==len(row['input_source_outputs'])
  assert not any(a['status']=='DUPLICATE_SOURCE_OUTPUT_AMBIGUOUS' for a in row['input_source_outputs'])
 mat=U.EditorAssetLibrary.duplicate_asset(rg['material'],dest+'/'+recipe['parent']);assert mat
 rockmap={n['node']:U.find_object(None,mat.get_path_name()+':'+n['node'].split(':')[-1]) for n in rg['nodes']};bedmap={}
 for row in bg['nodes']:
  src=U.find_object(None,row['node']);assert src
  obj=E.duplicate_material_expression(mat,None,src);assert obj;bedmap[row['node']]=obj
 # Reconnect every copied input to copied nodes, preserving resolved output channels.
 for row in bg['nodes']:
  node=bedmap[row['node']]
  for pin,edge in zip(row['input_pin_names'],row['input_source_outputs']):
   if edge['node']:assert E.connect_material_expressions(bedmap[edge['node']],edge['output'],node,pin),(row['node'],pin)
 # Verify all copy links stay inside the candidate and match the recorded source edges.
 for row in bg['nodes']:
  node=bedmap[row['node']];inputs=list(E.get_inputs_for_material_expression(mat,node));expected=[bedmap[a] if a else None for a in row['input_nodes_in_native_order']];assert inputs==expected,row['node']
  for edge in row['input_source_outputs']:
   if edge['node']:assert E.get_input_node_output_name_for_material_expression(node,bedmap[edge['node']])==edge['output']
 # Texture fields are not covered by the generic graph probe: verify explicitly.
 textures={}
 for mapping in [rockmap,bedmap]:
  for old,node in mapping.items():
   if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
    src=U.find_object(None,old);assert node.get_editor_property('texture')==src.get_editor_property('texture');t=node.get_editor_property('texture');textures[node.get_path_name()]=t.get_path_name() if t else None
 def node(kind,**props):
  obj=E.create_material_expression(mat,getattr(U,'MaterialExpression'+kind))
  for k,v in props.items():obj.set_editor_property(k,v)
  return obj
 def custom(label,code,inputs,width=1):
  obj=node('Custom',description=label,code=code,output_type=getattr(U.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)));entries=[]
  for key in inputs:
   a=U.CustomInput();a.set_editor_property('input_name',U.Name(key));entries.append(a)
  obj.set_editor_property('inputs',entries)
  for key,value in inputs.items():
   source,output=value if isinstance(value,tuple) else (value,'');assert E.connect_material_expressions(source,output,obj,key)
  return obj
 pos=node('WorldPosition');normal=node('VertexNormalWS');original=node('ScalarParameter',parameter_name='JunctionOriginalBed',default_value=0.0)
 r=recipe['region_m'];d=recipe['depth_fade_cm'];sd=recipe['sediment_depth_cm'];sn=recipe['sediment_slope'];origin=recipe['origin_cm']
 code=f"""float2 d=P.xy-float2({origin[0]},{origin[1]});
float2 q=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y)*.01;
float region=smoothstep({r[0]},{r[1]},q.x)*(1-smoothstep({r[2]},{r[3]},q.x))*smoothstep({r[4]},{r[5]},q.y)*(1-smoothstep({r[6]},{r[7]},q.y));
float depth=max(-P.z,0);region*=smoothstep({d[0]},{d[1]},depth)*(1-smoothstep({d[2]},{d[3]},depth));
float variation=sin(q.x*.43+sin(q.y*.31))*.035+sin(q.y*.83-q.x*.24)*.02;
float sediment=smoothstep({sn[0]},{sn[1]},N.z+variation)*smoothstep({sd[0]},{sd[1]},depth);
return lerp(saturate(Original),sediment,region);"""
 (H/'blend-weight.hlsl').write_text(code+'\n');weight=custom('Continuous localized arch rock to sediment weight',code,dict(P=pos,N=normal,Original=original))
 outputs={};props=['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS','MP_SPECULAR','MP_EMISSIVE_COLOR','MP_AMBIENT_OCCLUSION']
 def output(graph,mapping,key):
  out=graph['outputs'][key]
  if out['node']:return mapping[out['node']],out['output']
  return node('Constant',r=1.0 if key=='MP_AMBIENT_OCCLUSION' else 0.0),''
 for key in props:
  a=output(rg,rockmap,key);b=output(bg,bedmap,key)
  if key=='MP_NORMAL':
   world=node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);assert E.connect_material_expressions(b[0],b[1],world,'');b=(world,'')
  formula='if(W<=0) return A; if(W>=1) return B; return '+('normalize(lerp(A,B,W));' if key=='MP_NORMAL' else 'lerp(A,B,W);')
  out=custom('Arch continuous '+key,formula,dict(A=a,B=b,W=weight),3 if key in ('MP_BASE_COLOR','MP_NORMAL','MP_EMISSIVE_COLOR') else 1);assert E.connect_material_property(out,'',getattr(U.MaterialProperty,key));outputs[key]=out.get_path_name()
 errors=list(E.recompile_material(mat));N.write(H/'compile.json',dict(errors=errors));assert not errors,errors
 return finish(N,s,H,mat,recipe,rock,bed,len(bedmap),outputs,textures,errors)


def inspect_partial(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;recipe=json.loads((H/'recipe.json').read_text());mat=U.load_asset(recipe['destination']+'/'+recipe['parent']);assert mat;nodes=list(E.get_material_expressions(mat));rows=[]
 for n in nodes:
  if n.get_class().get_name().startswith(('MaterialExpressionTextureSample','MaterialExpressionTextureObject')):
   t=n.get_editor_property('texture');row=dict(node=n.get_path_name(),texture=t.get_path_name() if t else None,settings={})
   if t:
    for k in ('filter','address_x','address_y','srgb'):row['settings'][k]=str(t.get_editor_property(k))
   if n.get_class().get_name().startswith('MaterialExpressionTextureSample'):row['sampler_source']=str(n.get_editor_property('sampler_source'))
   rows.append(row)
 r=dict(result='PARTIAL_MATERIAL_INSPECTED',parent=mat.get_path_name(),nodes=len(nodes),textures=rows);N.write(H/'partial-inspection.json',r);return dict(result=r['result'],nodes=len(nodes),textures=len(rows))


def finish(N,s,H,mat,recipe,rock,bed,bed_count,outputs,textures,errors):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');dest=recipe['destination']
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 instances=[]
 merged={kind:{**rock['parameters'][kind],**bed['parameters'][kind]} for kind in ('scalar','vector','texture')}
 for name,value in [(recipe['rock_instance'],0.0),(recipe['bed_instance'],1.0)]:
  mi=U.load_asset(dest+'/'+name)
  if mi:
   assert name==recipe['rock_instance'] and mi.get_editor_property('parent')==mat,'Only inspected partial first instance may resume'
  else:mi=U.EditorAssetLibrary.duplicate_asset(rock['path'],dest+'/'+name);assert mi;E.set_material_instance_parent(mi,mat)
  for kind,values in merged.items():
   for key,v in values.items():
    arg=U.LinearColor(*v) if kind=='vector' else (U.load_asset(v) if kind=='texture' and v else v)
    getattr(E,'set_material_instance_'+kind+'_parameter_value')(mi,key,arg)
  E.set_material_instance_scalar_parameter_value(mi,'JunctionOriginalBed',value);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={kind:{str(k):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,k)) for k in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in merged}
  for kind,values in merged.items():
   for key,v in values.items():assert params[kind][key]==v,(key,params[kind][key],v)
  instances.append(dict(material=mi.get_path_name(),original_bed=value,parameters=params))
 packages={}
 for asset in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 sig,graph=W.graph_proof(N,mat);r=dict(result='JUNCTION_BLEND_SAVED_UNASSIGNED',parent=mat.get_path_name(),instances=instances,graph=graph,signature=sig,texture_bindings=textures,packages=packages,compile_errors=errors,bed_nodes_copied=bed_count,outputs=outputs,production_accepted=False,scope='Both section types converge on the same spatial shading inside the submerged arch region. Outside region original section output restored; world-space normal blend. Coarse concept pending art/performance qualification.')
 N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','instances','texture_bindings')}


def repair_samplers(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');recipe=json.loads((H/'recipe.json').read_text());inspected=json.loads((H/'shade-inspection-complete.json').read_text());rock=inspected['materials'][0];bed=inspected['materials'][1];rg=inspected['graphs'][rock['parent_chain'][-1]];bg=inspected['graphs'][bed['parent_chain'][-1]];mat=U.load_asset(recipe['destination']+'/'+recipe['parent']);assert mat
 nodes=list(E.get_material_expressions(mat));copied=nodes[len(rg['nodes']):len(rg['nodes'])+len(bg['nodes'])];mapping={row['node']:obj for row,obj in zip(bg['nodes'],copied)};assert len(mapping)==175
 for row in bg['nodes']:
  obj=mapping[row['node']];assert obj.get_class().get_name()==row['class'];expected=[mapping[a] if a else None for a in row['input_nodes_in_native_order']];assert list(E.get_inputs_for_material_expression(mat,obj))==expected,row['node']
 N.write(H/'copied-edges-proof.json',dict(result='ALL175COPIED_NODE_LINKS_VERIFIED',nodes={k:v.get_path_name() for k,v in mapping.items()}))
 changes=[];textures={}
 for obj in nodes:
  cls=obj.get_class().get_name()
  if cls.startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
   t=obj.get_editor_property('texture');textures[obj.get_path_name()]=t.get_path_name() if t else None
  if cls!='MaterialExpressionCustom':continue
  code=str(obj.get_editor_property('code'))
  if 'TSampler' not in code:continue
  pins=list(E.get_material_expression_input_names(obj));inputs=list(E.get_inputs_for_material_expression(mat,obj));tex=inputs[pins.index('T')].get_editor_property('texture')
  if tex.get_name() not in ('T_Limestone_Base','T_Limestone_Normal'):continue
  assert tex.get_editor_property('address_x')==U.TextureAddress.TA_WRAP and tex.get_editor_property('address_y')==U.TextureAddress.TA_WRAP
  new=code.replace('TSampler','GetMaterialSharedSampler(TSampler,View.MaterialTextureBilinearWrapedSampler)');obj.set_editor_property('code',new);changes.append(dict(node=obj.get_path_name(),before=code,after=new,texture=tex.get_path_name()))
 assert changes;N.write(H/'sampler-repair.json',dict(changes=changes,reason='Combined material exceeded SM5 sixteen-sampler limit. Existing limestone Custom samples use the shared wrap sampler, following installed UE5.8 HLSLMaterialTranslator.cpp and SceneView.h. Caustic atlas and clamped distance sampler are unchanged. Filter/mip behaviour must be visually checked; do not claim dry pixel identity.'))
 errors=list(E.recompile_material(mat));N.write(H/'compile-repaired.json',dict(errors=errors));assert not errors,errors
 outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,k)).get_path_name() for k in ['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS','MP_SPECULAR','MP_EMISSIVE_COLOR','MP_AMBIENT_OCCLUSION']}
 return finish(N,s,H,mat,recipe,rock,bed,len(mapping),outputs,textures,errors)


def finalize_instances(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;recipe=json.loads((H/'recipe.json').read_text());q=json.loads((H/'shade-inspection-complete.json').read_text());rock=q['materials'][0];bed=q['materials'][1];mat=U.load_asset(recipe['destination']+'/'+recipe['parent']);assert mat
 rows=[]
 for asset in U.EditorAssetLibrary.list_assets(recipe['destination'],True,False):
  obj=U.load_asset(asset);row=dict(asset=asset,kind=obj.get_class().get_name())
  if isinstance(obj,U.MaterialInstanceConstant):row.update(parent=obj.get_editor_property('parent').get_path_name(),scalar_names=[str(x) for x in E.get_scalar_parameter_names(obj)])
  rows.append(row)
 N.write(H/'partial-instances.json',rows)
 assert json.loads((H/'compile-repaired.json').read_text())['errors']==[]
 textures={n.get_path_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(mat) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))}
 outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,k)).get_path_name() for k in ['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS','MP_SPECULAR','MP_EMISSIVE_COLOR','MP_AMBIENT_OCCLUSION']}
 return finish(N,s,H,mat,recipe,rock,bed,175,outputs,textures,[])


def refine_mask(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');q=json.loads((H/'candidate.json').read_text());assert s['selected']=='Original'
 for path,digest in q['packages'].items():assert N.sha(N.ROOT/path)==digest
 old=U.load_asset(q['parent']);sig,graph=W.graph_proof(N,old);assert sig==q['signature']
 textures={n.get_path_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(old) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))};assert textures==q['texture_bindings']
 recipe=json.loads((H/'recipe.json').read_text());dest=recipe['destination'];target=dest+'/M_JunctionBlend02';assert not U.EditorAssetLibrary.does_asset_exist(target)
 mat=U.EditorAssetLibrary.duplicate_asset(q['parent'],target);assert mat;nodes=[n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight'];assert len(nodes)==1;node=nodes[0];code=str(node.get_editor_property('code'));assert code.count('smoothstep(25,80,depth)')==1;new=code.replace('smoothstep(25,80,depth)','smoothstep(25,50,depth)');node.set_editor_property('code',new)
 expected=json.loads(json.dumps(graph).replace(q['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node']==node.get_path_name():row['properties']['code']=new
 sig2,graph2=W.graph_proof(N,mat);assert graph2==expected,'Only depth blend endpoint may change'
 errors=list(E.recompile_material(mat));N.write(H/'compile02.json',dict(errors=errors));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);instances=[]
 for oldinfo,name in zip(q['instances'],['MI_JunctionRock02','MI_JunctionBed02']):
  source=U.load_asset(oldinfo['material']);mi=U.EditorAssetLibrary.duplicate_asset(oldinfo['material'],dest+'/'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={kind:{str(k):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,k)) for k in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};assert params==oldinfo['parameters'];instances.append(dict(material=mi.get_path_name(),original_bed=oldinfo['original_bed'],parameters=params))
 packages={}
 for a in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(a.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 textures2={k.replace(q['parent'],mat.get_path_name()):v for k,v in textures.items()}
 r=dict(result='JUNCTION_BLEND02_SAVED_UNASSIGNED',parent=mat.get_path_name(),instances=instances,graph=graph2,signature=sig2,texture_bindings=textures2,packages=packages,compile_errors=errors,production_accepted=False,change='Depth blend reaches full influence at50cm instead of80cm; dry cutoff25cm unchanged. This covers the two remaining internal seam-edge midpoint samples.',scope=q['scope']);N.write(H/'candidate02.json',r);return {k:v for k,v in r.items() if k not in ('graph','instances','texture_bindings')}


def endpoint_fix(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');q=json.loads((H/'candidate02.json').read_text());assert s['selected']=='Original';mat=U.load_asset(q['parent']);assert W.graph_proof(N,mat)[0]==q['signature']
 N.write(H/'candidate02-before-endpoint.json',q)
 for name,digest in q['packages'].items():
  p=N.ROOT/name;assert N.sha(p)==digest;(H/(p.name+'.before-endpoint.rollback')).write_bytes(p.read_bytes())
 node=next(n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight');old=str(node.get_editor_property('code'));assert old.count('smoothstep(25,50,depth)')==1;code=old.replace('smoothstep(25,50,depth)','smoothstep(25,30,depth)');node.set_editor_property('code',code)
 expected=json.loads(json.dumps(q['graph']))
 for row in expected['nodes']:
  if row['node']==node.get_path_name():row['properties']['code']=code
 sig,graph=W.graph_proof(N,mat);assert graph==expected;errors=list(E.recompile_material(mat));N.write(H/'compile02-endpoint.json',dict(errors=errors));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 q.update(signature=sig,graph=graph,change='Full influence at30cm depth, dry cutoff25cm unchanged. Corrected from midpoint-only50cm coverage to cover the shallowest33.4239cm internal rock/bed seam vertex before candidate02 visual review.',compile_errors=errors)
 q['packages']={name:N.sha(N.ROOT/name) for name in q['packages']};N.write(H/'candidate02.json',q);(H/'blend-weight02.hlsl').write_text(code+'\n');return dict(result='SEAM_ENDPOINT_FADE_CORRECTED',signature=sig,errors=errors)

def shader_stats(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;assert hasattr(E,'get_material_stats');q=json.loads((H/'shade-inspection-complete.json').read_text());paths=[q['materials'][i]['parent_chain'][-1] for i in [0,1]]+[json.loads((H/n).read_text())['parent'] for n in ['candidate.json','candidate02.json']];rows=[]
 for path in paths:
  stats=E.get_material_stats(U.load_asset(path));rows.append(dict(material=path,statistics=stats.export_text()))
 N.write(H/'shader-stats.json',dict(api=E.get_material_stats.__doc__,rows=rows,scope='Native compiled material statistics; not measured runtime GPU or stereo performance.'));return dict(result='NATIVE_SHADER_STATS_RECORDED',rows=rows)
