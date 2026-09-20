"""Enable the actual forward MSAA coverage path; retain every graph and texture."""
from pathlib import Path
import json,copy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/LeafSilhouette_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,s,mode,out,observe):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 if mode in ('PREPARE_NEAR','PREPARE_ALL'):
  proof=read(H/'coverage-prepared.json') if (H/'coverage-prepared.json').exists() else {};count=0
  for src,row in s['materials'].items():
   if src in proof or not row['extra_outputs']['MP_OPACITY_MASK']['node'] or (mode=='PREPARE_NEAR' and not any('T_Crown_Leaves_Base.' in p for p in row['textures'].values())):continue
   old=U.load_asset(src);assert str(old.get_editor_property('use_alpha_to_coverage'))=='False';assert W.graph_proof(N,old)[0]==row['signature'];dest=DEST+'/'+old.get_name()+'_Coverage01';assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat;mat.set_editor_property('use_alpha_to_coverage',True);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));V.C.equal(normalized,row['graph'],'All material graph nodes/settings/outputs exact')
   for key,value in row['extras'].items():assert str(mat.get_editor_property(key))==('True' if key=='use_alpha_to_coverage' else value)
   for name,wanted in row['extra_outputs'].items():
    prop=getattr(U.MaterialProperty,name);node=E.get_material_property_input_node(mat,prop);actual=dict(node=node.get_path_name().replace(mat.get_path_name(),src) if node else None,output=E.get_material_property_input_node_output_name(mat,prop));V.C.equal(actual,wanted,'Mask/subsurface/AO output exact')
   proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')),use_alpha_to_coverage=True);s['candidates'][src]=mat.get_path_name();N.write(H/'coverage-prepared.json',proof);count+=1
   if count==3:break
  return dict(result='LEAF_COVERAGE_COPIES_SAVED',materials=len(proof),changed_property='use_alpha_to_coverage',graphs_unchanged=True)
 if mode=='PREPARE_EDGE':
  proof=read(H/'edge-prepared.json') if (H/'edge-prepared.json').exists() else {};count=0;s.setdefault('edge_candidates',{})
  for src,row in s['materials'].items():
   if src in proof or not row['extra_outputs']['MP_OPACITY_MASK']['node']:continue
   old=U.load_asset(src);dest=DEST+'/'+old.get_name()+'_Coverage02';assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat;mat.set_editor_property('use_alpha_to_coverage',True);prop=U.MaterialProperty.MP_OPACITY_MASK;input_node=E.get_material_property_input_node(mat,prop);output=E.get_material_property_input_node_output_name(mat,prop);clip=float(mat.get_editor_property('opacity_mask_clip_value'))
   custom=E.create_material_expression(mat,U.MaterialExpressionCustom,-650,1800);custom.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1);pin=U.CustomInput();pin.set_editor_property('input_name',U.Name('A'));custom.set_editor_property('inputs',[pin]);code='float width=max(abs(ddx(A))+abs(ddy(A)),1.0/255.0);\nreturn saturate((A-'+repr(clip)+')/width*'+repr(1-clip)+'+'+repr((1+clip)/2)+');';custom.set_editor_property('code',code);custom.set_editor_property('description','One-pixel MSAA leaf-edge coverage centred on the original mask threshold');assert E.connect_material_expressions(input_node,output,custom,'A');assert E.connect_material_property(custom,'',prop)
   errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));nodes={n['node']:n for n in normalized['nodes']}
   for node in row['graph']['nodes']:V.C.equal(nodes[node['node']],node,'Every original expression unchanged')
   V.C.equal(normalized['outputs'],row['graph']['outputs'],'Base/normal/WPO/surface outputs unchanged');V.C.equal(normalized['settings'],row['graph']['settings'],'Material settings unchanged')
   for key,value in row['extras'].items():assert str(mat.get_editor_property(key))==('True' if key=='use_alpha_to_coverage' else value)
   for name in ('MP_SUBSURFACE_COLOR','MP_AMBIENT_OCCLUSION'):
    prop=getattr(U.MaterialProperty,name);node=E.get_material_property_input_node(mat,prop);V.C.equal(dict(node=node.get_path_name().replace(mat.get_path_name(),src) if node else None,output=E.get_material_property_input_node_output_name(mat,prop)),row['extra_outputs'][name],'Subsurface and AO retained')
   proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')),use_alpha_to_coverage=True,code=code,original_mask=row['extra_outputs']['MP_OPACITY_MASK']);s['edge_candidates'][src]=mat.get_path_name();N.write(H/'edge-prepared.json',proof);count+=1
   if count==3:break
  return dict(result='LEAF_EDGE_WIDTH_COPIES_SAVED',materials=len(proof),extra_texture_samples=0)
 if mode in ('SELECT_NEAR','SELECT_ALL','SELECT_EDGE','SELECT_ORIGINAL'):
  mapping=s['edge_candidates'] if mode=='SELECT_EDGE' else s['candidates'] if mode=='SELECT_ALL' else {src:path for src,path in s['candidates'].items() if any('T_Crown_Leaves_Base.' in p for p in s['materials'][src]['textures'].values())} if mode=='SELECT_NEAR' else {};assert len(mapping)==(10 if mode in ('SELECT_ALL','SELECT_EDGE') else 5 if mode=='SELECT_NEAR' else 0);expected=copy.deepcopy(s['working_before']);bindings=0
  for g in s['groups']:
   c=U.find_object(None,g['component']);target=expected['actors'][g['actor']]['components'][g['component']]
   for i,src in enumerate(g['materials']):
    if src not in s['candidates']:continue
    c.get_owner().modify();c.modify();c.set_material(i,U.load_asset(mapping.get(src,src)));bindings+=int(src in mapping)
   for key in ('materials','override_materials'):target[key]=[mapping.get(src,src) for src in target[key]]
  V.C.equal(observe(),expected,'Only leaf material bindings changed');s.update(after=expected,selected={'SELECT_NEAR':'CoverageNear01','SELECT_ALL':'CoverageAll01','SELECT_EDGE':'CoverageEdge02','SELECT_ORIGINAL':'Original'}[mode]);return dict(result='LEAF_COVERAGE_SELECTED',selected=s['selected'],bindings=bindings,plants=sum(g['count'] for g in s['groups']))
 raise ValueError(mode)
