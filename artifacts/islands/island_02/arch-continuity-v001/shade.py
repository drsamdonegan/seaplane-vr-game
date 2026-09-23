from pathlib import Path
import json
DEST='/Game/SeaplaneVR/Islands/Island02/ArchContinuity_V1Trial'
def inspect(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;mat=U.load_asset(DEST+'/M_ArchContinuity01');assert mat
 node=next(n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight')
 r=dict(result='PARTIAL_SELECTOR_GRAPH_INSPECTED',graph=N.module('new_island_water_native').graph_proof(N,mat)[1],inputs=[str(x.get_editor_property('input_name')) for x in node.get_editor_property('inputs')],original=E.get_inputs_for_material_expression(mat,node)[2].get_class().get_name());assert r['original']=='MaterialExpressionScalarParameter';N.write(H/'partial-inspection.json',r);return dict(result=r['result'],inputs=r['inputs'],original=r['original'])
def run(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');q=json.loads((H.with_name('arch-junction-local-v001')/'candidate.json').read_text());assert s['selected']=='Original'
 for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d
 source=U.load_asset(q['parent']);assert W.graph_proof(N,source)[0]==q['signature'];N.write(H/'parent-reopen-proof.json',dict(result='LOCAL01_FRESH_GRAPH_PACKAGE_PASS',signature=q['signature'],packages=q['packages']))
 mat=U.load_asset(DEST+'/M_ArchContinuity01')
 if mat:assert (H/'partial-inspection.json').exists() and not (H/'candidate.json').exists()
 else:mat=U.EditorAssetLibrary.duplicate_asset(q['parent'],DEST+'/M_ArchContinuity01')
 assert mat
 node=next(n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight');tex=next(n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionTextureCoordinate' and n.get_editor_property('coordinate_index')==1)
 original_inputs=list(E.get_inputs_for_material_expression(mat,node));assert original_inputs[2].get_class().get_name()=='MaterialExpressionScalarParameter';names=[str(x.get_editor_property('input_name')) for x in node.get_editor_property('inputs')];assert names==['P','N','Original','Mask'],names
 green=E.create_material_expression(mat,U.MaterialExpressionComponentMask);green.set_editor_property('r',False);green.set_editor_property('g',True);green.set_editor_property('b',False);green.set_editor_property('a',False);one_minus=E.create_material_expression(mat,U.MaterialExpressionOneMinus)
 assert E.connect_material_expressions(tex,'',green,'') and E.connect_material_expressions(green,'',one_minus,'') and E.connect_material_expressions(one_minus,'',node,'Original')
 after=list(E.get_inputs_for_material_expression(mat,node));assert after[:2]==original_inputs[:2] and after[3:]==original_inputs[3:] and after[2]==one_minus
 # FBX native V=1-source V; flip back to the authored selector, verified on import.
 errors=list(E.recompile_material(mat));N.write(H/'compile.json',dict(errors=errors));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);instances=[]
 for row,name in zip(q['instances'],['MI_ArchContinuityRock01','MI_ArchContinuityBed01']):
  mi=U.EditorAssetLibrary.duplicate_asset(row['material'],DEST+'/'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={kind:{str(k):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,k)) for k in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
  for kind,items in params.items():
   for key,value in items.items():assert value==row['parameters'][kind][key],(kind,key)
  instances.append(dict(material=mi.get_path_name(),parameters=params))
 sig,graph=W.graph_proof(N,mat);packages={}
 for asset in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 r=dict(result='CONTINUOUS_BLEND_SAVED_UNASSIGNED',parent=mat.get_path_name(),signature=sig,graph=graph,instances=instances,packages=packages,compile_errors=errors,scope='Only Original Custom input replaced by 1-UV1.y shared source field. UV1.x region, original shader code, all other inputs/material parameters preserved.');N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','instances')}
