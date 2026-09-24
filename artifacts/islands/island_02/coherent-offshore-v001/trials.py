"""Bounded attribution and coastal-depth envelope for the rejected water trial."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoherentOffshore_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,label):
 assert label in ('AlignedEmission19','CoastalEnvelope20')
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['CoherentShallows18']
 assert label not in record['candidates'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];V.C.equal(graph,base['graph'],'Retained candidate exact before derivative')
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));changes={}
 indices=(24,) if label=='AlignedEmission19' else (3,20,22,24)
 for index in indices:
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));old=node.get_editor_property('code')
  needles={3:'return lerp(original,actual,atlasMask*smoothstep(650,1100,depth));',20:'return lerp(original,optical,smoothstep(0,0.02,min(min(UV.x,UV.y),min(1-UV.x,1-UV.y)))*smoothstep(650,1100,Bed*Bed*5000));',22:'return lerp(original,optical,mask*smoothstep(650,1100,column));',24:'return lerp(original,optical,region*smoothstep(650,1100,Bed*Bed*5000));'}
  assert old.count(needles[index])==1
  prefix='float2 sharedUV=(local-float2(-25000,-8000))/50000;' if index==24 else 'float2 sharedUV=UV;'
  bed='B' if index==3 else 'Bed'
  prefix+=f'float sharedDepth=max({bed}*{bed}*5000,0);float sharedEdge=min(min(sharedUV.x,sharedUV.y),min(1-sharedUV.x,1-sharedUV.y));'
  if label=='AlignedEmission19':prefix+='float sharedWeight=smoothstep(0,.02,sharedEdge)*smoothstep(650,1100,sharedDepth);'
  else:prefix+='float sharedWeight=smoothstep(0,.12,sharedEdge)*smoothstep(650,1100,sharedDepth)*(1-smoothstep(1800,3200,sharedDepth));'
  prefix+='return lerp(original,'+('actual' if index==3 else 'optical')+',sharedWeight);'
  code=old.replace(needles[index],prefix);node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code;changes[str(index)]=dict(before=old,after=code)
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);V.C.equal(after,expected,'Only declared custom-node formula changes')
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes=changes,scope='Emission-only mask alignment attribution' if label=='AlignedEmission19' else 'One identical bathymetry/edge envelope for all four changed outputs: old clear treatment below6.5m; coherent path above11m; converge to original offshore between18m and32m. Atlas-edge fade0.12UV. No geometry or physical height change.')
 N.write(H/'fields-manifest.json',record);return dict(result='COHERENT_OFFSHORE_TRIAL_SAVED',candidate=label,compile_errors=errors)
