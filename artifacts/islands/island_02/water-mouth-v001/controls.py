from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/WaterMouth_V1Trial'
def prepare(N,s,out,name):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=json.loads((H/'water-manifest.json').read_text());old=record['candidates']['MouthBlend01' if name=='MouthBlend02' else 'Grazing08'];assert name not in record['candidates'];path=DEST+'/M_Mouth_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path)
 source=U.load_asset(old['parent']);sig,g=W.graph_proof(N,source);assert sig==old['signature'];V.C.equal(g,old['graph'],'Fresh source graph inspected');changes={}
 if name=='NoInterior':changes={'27':'return E;'}
 elif name=='NoExterior':changes={'30':'return E;'}
 elif name=='NoBoth':changes={'27':'return E;','30':'return E;'}
 elif name=='NoReflections':changes={'27':'return E;','30':'return E;','29':'return 0;'}
 elif name=='UniformEngineMask':changes={'26':'return S;','29':'return S;'}
 elif name=='MouthBlend01':
  for i in ['28','30']:
   code=U.find_object(None,source.get_path_name()+':MaterialExpressionCustom_'+i).get_editor_property('code');needle='float valid=disc>0&&farT>0?1:0;';assert code.count(needle)==1
   tangent='sqrt(max(dot(c,c)-bb*bb/max(aa,1e-10),0))' if i=='28' else 'sqrt(max(dot(q,q)-b*b/max(a,1e-10),0))'
   changes[i]=code.replace(needle,'float valid=(disc>0&&farT>0?1:0)*smoothstep(0,2400,farT)*(1-smoothstep(.92,1.0,'+tangent+'));')
 elif name=='MouthBlend02':
  for i,angle in [('3','abs(normalize(Eye-P).z)'),('22','Raw.x/max(Raw.y,1)'),('24','D.x/max(D.y,1)')]:
   code=U.find_object(None,source.get_path_name()+':MaterialExpressionCustom_'+i).get_editor_property('code');needle='*(1-smoothstep(.30,.45,'+angle+'))';assert code.count(needle)==1;changes[i]=code.replace(needle,'').replace('smoothstep(800,1800,','smoothstep(1500,2600,')
 elif name=='NoProjection':
  for i in ['27','30']:
   code=U.find_object(None,source.get_path_name()+':MaterialExpressionCustom_'+i).get_editor_property('code');assert code.count('CubeSampler,direction,')==1;changes[i]=code.replace('CubeSampler,direction,','CubeSampler,R,')
 else:raise ValueError(name)
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],path)
 for i,code in changes.items():U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+i).set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for node in expected['nodes']:
  i=node['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
  if i in changes:node['properties']['code']=changes[i]
 V.C.equal(graph,expected,'Only declared diagnostic code differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_Mouth_'+name);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][name]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,changes=changes,diagnostic_only=not name.startswith('MouthBlend'));N.write(H/'water-manifest.json',record);return dict(result='MOUTH_CONTROL_SAVED_UNASSIGNED',name=name,material=mi.get_path_name(),signature=sig)
