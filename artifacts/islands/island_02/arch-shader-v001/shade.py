from pathlib import Path
import json,gc
DEST='/Game/SeaplaneVR/Islands/Island02/ArchShader_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def inspect(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;Q=H.with_name('arch-continuity-v001');q=read(Q/'candidate.json');mat=U.load_asset(q['parent']);sig,graph=N.module('new_island_water_native').graph_proof(N,mat);assert sig==q['signature']
 for p,d in read(H/'baseline.json')['continuity_packages'].items():assert N.sha(N.ROOT/p)==d
 mesh=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ArchContinuity_V1Trial/SM_Island02_ArchContinuity01');assert mesh.get_num_lods()==3;assert graph['outputs']['MP_WORLD_POSITION_OFFSET']['node'] is None
 rows=[]
 for lod in range(3):
  for section in (5,6):
   x=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);lo=[min(getattr(v,k) for v in x[0]) for k in ('x','y','z')];hi=[max(getattr(v,k) for v in x[0]) for k in ('x','y','z')];rows.append(dict(lod=lod,section=section,vertices=len(x[0]),triangles=len(x[1])//3,min_cm=lo,max_cm=hi));del x;gc.collect()
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionConstant2Vector_2');rise=[node.get_editor_property('r'),node.get_editor_property('g')]
 r=dict(result='WET_SHADER_DOMAIN_INSPECTED',parent=q['parent'],signature=sig,sections=rows,rise_cm=rise,transform=s['before']['actors'][U.find_object(None,s['targets']['cliff']).get_owner().get_path_name()]['transform'],statistics='Unavailable: installed MaterialEditingLibrary has no get_material_stats; use measured native CSV',scope='All render vertices of sections5/6 at all3LODs. Bounds apply throughout triangles; WPO is absent. Material specialization must remain limited to these sections and this transform.')
 N.write(H/'domain-inspection.json',r);return r

def prepare(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');Q=H.with_name('arch-continuity-v001');q=read(Q/'candidate.json');proof=read(H/'domain-inspection.json');assert s['selected']=='Original';source=U.load_asset(q['parent']);assert W.graph_proof(N,source)[0]==q['signature']
 assert proof['transform']==s['before']['actors'][U.find_object(None,s['targets']['cliff']).get_owner().get_path_name()]['transform']
 assert proof['transform'][2]==0 and proof['transform'][7:]==[1,1,1]
 # Mesh is in the same local coordinates as the authored shader domain; fixed
 # transform rotates it into the shader's inverse basis without changing height.
 assert all(row['max_cm'][2]<-18 and row['max_cm'][1]<17700 for row in proof['sections']),proof['sections']
 assert proof['rise_cm'][0]>=0
 params=q['instances'][0]['parameters']['scalar'];assert params['CoastWetTop']==55 and params['CoastWetFade']==65
 assert not U.EditorAssetLibrary.list_assets(DEST,True,False)
 mat=U.EditorAssetLibrary.duplicate_asset(q['parent'],DEST+'/M_ArchShader01');assert mat
 # Replace entire graph edges, so dead input subgraphs can be pruned even before
 # compiler inlining. Retain all active wet shading, normals and caustic inputs.
 rules={98:('input','C'),99:('constant',0),100:('input','Old'),115:('input','C'),116:('constant',0),117:('input','A'),118:('normalize','A'),121:('constant',1),131:('constant',1),132:('constant',0)}
 graph=W.graph_proof(N,mat)[1];changes=[]
 for number,(kind,value) in rules.items():
  old=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(number));row=next(n for n in graph['nodes'] if n['node']==old.get_path_name());replacement=None;output=''
  if kind=='constant':replacement=E.create_material_expression(mat,U.MaterialExpressionConstant);replacement.set_editor_property('r',float(value))
  else:
   edge=row['input_source_outputs'][row['input_pin_names'].index(value)];replacement=U.find_object(None,edge['node']);output=edge['output']
   if kind=='normalize':
    new=E.create_material_expression(mat,U.MaterialExpressionNormalize);assert E.connect_material_expressions(replacement,output,new,'');replacement=new;output=''
  affected=[]
  for n in list(E.get_material_expressions(mat)):
   pins=list(E.get_material_expression_input_names(n));inputs=list(E.get_inputs_for_material_expression(mat,n))
   for pin,src in zip(pins,inputs):
    if src==old:assert E.connect_material_expressions(replacement,output,n,pin);affected.append(dict(node=n.get_path_name(),pin=str(pin)))
  changes.append(dict(node=old.get_path_name(),rule=kind,value=value,replacement=replacement.get_path_name(),output=output,consumers=affected,original_code=row['properties']['code']))
 # A later replacement may refer to an earlier pruned node (e.g.117->115).
 # Reapply the rewrites to their fixed point so all bypass chains resolve.
 replacements={x['node']:(x['replacement'],x['output']) for x in changes}
 for _ in range(len(changes)):
  changed=False
  for n in list(E.get_material_expressions(mat)):
   for pin,src in zip(E.get_material_expression_input_names(n),E.get_inputs_for_material_expression(mat,n)):
    if src and src.get_path_name() in replacements:
     name,output=replacements[src.get_path_name()];assert E.connect_material_expressions(U.find_object(None,name),output,n,pin);changed=True
  if not changed:break
 errors=list(E.recompile_material(mat));N.write(H/'compile.json',dict(errors=errors));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 instances=[]
 for row,name in zip(q['instances'],['MI_ArchShaderRock01','MI_ArchShaderBed01']):
  mi=U.EditorAssetLibrary.duplicate_asset(row['material'],DEST+'/'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={k:{str(n):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+k+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+k+'_parameter_names')(mi)} for k in ('scalar','vector','texture')};assert params==row['parameters'];instances.append(dict(material=mi.get_path_name(),parameters=params))
 packages={}
 for obj in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(obj.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 sig,after=W.graph_proof(N,mat);r=dict(result='WET_DOMAIN_SHADER_SAVED_UNASSIGNED',parent=mat.get_path_name(),signature=sig,graph=after,changes=changes,instances=instances,packages=packages,compile_errors=errors,statistics='Unavailable: installed MaterialEditingLibrary has no get_material_stats; use measured native CSV',scope='Ten analytically inactive/bypass branches specialized only for H168 wet slots5/6 at the unchanged transform. Same terrain/source/LODs; active wet shading retained. Await native comparisons and measured cost.')
 N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','changes','instances')}
