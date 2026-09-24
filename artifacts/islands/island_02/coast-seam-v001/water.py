"""Separate column scattering from the screen-hit discontinuity, retaining shallow treatment."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoastSeam_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,label):
 assert label in ('ColumnScattering21','ColumnExtinction22')
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 record=read(H/'water-manifest.json') if (H/'water-manifest.json').exists() else dict(candidates={})
 base=read(H.with_name('coherent-offshore-v001')/'fields-manifest.json')['candidates']['CoastalEnvelope20'] if label=='ColumnScattering21' else record['candidates']['ColumnScattering21']
 assert label not in record['candidates'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];V.C.equal(graph,base['graph'],'Derivative source graph verified')
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));index=20 if label=='ColumnScattering21' else 22;node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));old=node.get_editor_property('code')
 if index==20:
  needle='float t=1-exp(-max(D.y,0)/1100);'
  change='float cosAir=saturate(D.x/max(D.y,1));float cosWater=sqrt(1-(1-cosAir*cosAir)/(1.333*1.333));float scatterPath=max(Bed*Bed*5000,0)/max(cosWater,.1);float t=1-exp(-scatterPath/1100);'
 else:
  needle='return lerp(original,optical,sharedWeight);'
  change='float columnFloor=.035+.965*(1-exp(-max(column-250,0)/650));float foreground=smoothstep(150,350,Raw.x);optical=max(optical,columnFloor*foreground);return lerp(original,optical,sharedWeight);'
 assert old.count(needle)==1;code=old.replace(needle,change);node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);V.C.equal(after,expected,'Only declared custom expression changed');assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 row=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,change=dict(node=index,before=old,after=code),production_accepted=False)
 row['scope']='Height-field column controls coastal in-scattering while the actual background path still controls transmission. Existing shallow and offshore masks preserved.' if index==20 else 'Trial absorption floor from measured water column, fading out for actual foreground within1.5-3.5m. Existing shallow and offshore masks preserved. Requires visual rejection if clarity is lost.'
 row['packages']=[dict(path=p,sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(p.split('.')[0][6:]+'.uasset'))) for p in (row['parent'],row['material'])]
 record['candidates'][label]=row;N.write(H/'water-manifest.json',record);return dict(result='COAST_SEAM_TRIAL_SAVED',candidate=label,compile_errors=errors)
