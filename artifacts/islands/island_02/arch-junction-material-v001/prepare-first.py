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
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 instances=[]
 merged={kind:{**rock['parameters'][kind],**bed['parameters'][kind]} for kind in ('scalar','vector','texture')}
 for name,value in [(recipe['rock_instance'],0.0),(recipe['bed_instance'],1.0)]:
  mi=U.EditorAssetLibrary.duplicate_asset(rock['path'],dest+'/'+name);assert mi;E.set_material_instance_parent(mi,mat)
  for kind,values in merged.items():
   for key,v in values.items():
    arg=U.LinearColor(*v) if kind=='vector' else (U.load_asset(v) if kind=='texture' and v else v)
    assert getattr(E,'set_material_instance_'+kind+'_parameter_value')(mi,key,arg),(kind,key)
  assert E.set_material_instance_scalar_parameter_value(mi,'JunctionOriginalBed',value);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={kind:{str(k):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,k)) for k in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in merged}
  for kind,values in merged.items():
   for key,v in values.items():assert params[kind][key]==v,(key,params[kind][key],v)
  instances.append(dict(material=mi.get_path_name(),original_bed=value,parameters=params))
 packages={}
 for asset in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 sig,graph=W.graph_proof(N,mat);r=dict(result='JUNCTION_BLEND_SAVED_UNASSIGNED',parent=mat.get_path_name(),instances=instances,graph=graph,signature=sig,texture_bindings=textures,packages=packages,compile_errors=errors,bed_nodes_copied=len(bedmap),outputs=outputs,production_accepted=False,scope='Both section types converge on the same spatial shading inside the submerged arch region. Outside region original section output restored; world-space normal blend. Coarse concept pending art/performance qualification.')
 N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','instances','texture_bindings')}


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
