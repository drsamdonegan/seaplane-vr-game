from pathlib import Path
import json
DEST='/Game/SeaplaneVR/Islands/Island02/ArchLocal_V1Trial'
def inspect(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;mat=U.load_asset(DEST+'/M_ArchLocal01');rows=[]
 for n in E.get_material_expressions(mat):
  if n.get_class().get_name() in ('MaterialExpressionTextureCoordinate','MaterialExpressionComponentMask') or (n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight'):
   rows.append(dict(node=n.get_path_name(),kind=n.get_class().get_name(),pins=[str(x) for x in E.get_material_expression_input_names(n)],inputs=[x.get_path_name() if x else None for x in E.get_inputs_for_material_expression(mat,n)]))
 r=dict(result='PARTIAL_LOCAL_BLEND_INSPECTED',nodes=rows);N.write(H/'partial-material.json',r);return r
def run(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');q=json.loads((H.with_name('arch-junction-material-v001')/'candidate02.json').read_text());assert s['selected']=='Original'
 for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d
 source=U.load_asset(q['parent']);assert W.graph_proof(N,source)[0]==q['signature']
 textures={n.get_path_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(source) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))};assert textures==q['texture_bindings'];N.write(H/'parent-reopen-proof.json',dict(result='BLEND02_FRESH_EDITOR_GRAPH_TEXTURE_PACKAGE_PASS',signature=q['signature'],packages=q['packages']))
 mat=U.load_asset(DEST+'/M_ArchLocal01')
 resume=bool(mat)
 if resume:assert (H/'partial-material.json').exists() and not (H/'candidate.json').exists()
 else:mat=U.EditorAssetLibrary.duplicate_asset(q['parent'],DEST+'/M_ArchLocal01')
 assert mat
 node=next(n for n in E.get_material_expressions(mat) if n.get_class().get_name()=='MaterialExpressionCustom' and str(n.get_editor_property('description'))=='Continuous localized arch rock to sediment weight')
 oldinputs=list(E.get_inputs_for_material_expression(mat,node))[:3]
 if resume:
  tex=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureCoordinate_0');mask=U.find_object(None,mat.get_path_name()+':MaterialExpressionComponentMask_10');assert tex and mask and list(E.get_inputs_for_material_expression(mat,node))[-1] is None
 else:
  entries=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Mask'));entries.append(entry);node.set_editor_property('inputs',entries)
  tex=E.create_material_expression(mat,U.MaterialExpressionTextureCoordinate);tex.set_editor_property('coordinate_index',1);mask=E.create_material_expression(mat,U.MaterialExpressionComponentMask);mask.set_editor_property('r',True);mask.set_editor_property('g',False);mask.set_editor_property('b',False);mask.set_editor_property('a',False)
 assert E.connect_material_expressions(tex,'',mask,'') and E.connect_material_expressions(mask,'',node,'Mask');assert list(E.get_inputs_for_material_expression(mat,node))[:-1]==oldinputs
 code=str(node.get_editor_property('code'));assert code.count('float variation=')==1;code=code.replace('float variation=','region*=saturate(Mask);\nfloat variation=');node.set_editor_property('code',code);(H/'blend-weight.hlsl').write_text(code+'\n')
 errors=list(E.recompile_material(mat));N.write(H/'compile.json',dict(errors=errors));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);instances=[]
 for row,name in zip(q['instances'],['MI_ArchLocalRock01','MI_ArchLocalBed01']):
  mi=U.EditorAssetLibrary.duplicate_asset(row['material'],DEST+'/'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  params={kind:{str(k):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,k)) for k in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};assert params==row['parameters'];instances.append(dict(material=mi.get_path_name(),parameters=params))
 sig,graph=W.graph_proof(N,mat);packages={}
 for asset in [mat]+[U.load_asset(x['material']) for x in instances]:
  p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
 r=dict(result='LOCAL_BLEND_SAVED_UNASSIGNED',parent=mat.get_path_name(),signature=sig,graph=graph,instances=instances,packages=packages,compile_errors=errors,uv_channel=1,scope='UV1.x multiplies existing wet-region influence; original section output at region boundary. Shared-sampler filtering may still differ from original underwater material. Dry sections retain original materials.');N.write(H/'candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','instances')}
