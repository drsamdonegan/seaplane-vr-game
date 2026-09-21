"""Recover shallow water transmission using measured bathymetry."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/ShallowTransmission_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,label):
 if label=='CoherentShallows18':return coherent_shallows(N,label)
 if label=='ScenePath17':return scene_path(N,label)
 assert label=='ShallowPath16'
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['Transmission15'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');old=node.get_editor_property('code')
 needle='float optical=(.035+.965*(1-exp(-max(max(Raw.y,Actual.y),0)/800)))*smoothstep(0,12,Raw.x);'
 replacement='''float column=max(Bed*Bed*5000,0);
float deepWater=smoothstep(450,1100,column);
float transmissionPath=lerp(max(Raw.y,0),max(max(Raw.y,Actual.y),0),deepWater);
float absorptionLength=lerp(2400,800,deepWater);
float optical=(.035+.965*(1-exp(-transmissionPath/absorptionLength)))*smoothstep(0,12,Raw.x);'''
 assert old.count(needle)==1;code=old.replace(needle,replacement);node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);V.C.equal(after,expected,'Only measured-depth transmission formula changes');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes={'22':dict(before=old,after=code)},scope='Measured vertical depth blends from refracted-only transmission and24m absorption below4.5m to conservative scene/refracted transmission and8m absorption above11m. Original exterior/home masks and all other nodes exact.')
 N.write(H/'fields-manifest.json',record);return dict(result='SHALLOW_TRANSMISSION_TRIAL_SAVED',candidate=label,compile_errors=errors)

def scene_path(N,label):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['ShallowPath16'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));changes={}
 for index in (3,22):
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));old=node.get_editor_property('code')
  if index==3:
   needle='float2 measured=float2(min(raw.x,depth),raw.y);';assert old.count(needle)==1
   code=old.replace(needle,'float2 actual=raw;'+needle)
   needle='return lerp(prior,float2(measured.x,optical),atlasMask);';assert code.count(needle)==1
   code=code.replace(needle,'return lerp(original,actual,atlasMask);')
  else:
   needle='float transmissionPath=lerp(max(Raw.y,0),max(max(Raw.y,Actual.y),0),deepWater);';assert old.count(needle)==1
   code=old.replace(needle,'float transmissionPath=max(Actual.y,0);')
  node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code;changes[str(index)]=dict(before=old,after=code)
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);V.C.equal(after,expected,'Only two coherent scene-path formulas change');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes=changes,scope='Use actual scene-hit vertical/ray depth consistently for scattering/contact/transparency inside the existing atlas. Retain depth-dependent24m/8m absorption. Snell march remains in code but its output is unused; no runtime cost claim without measurement.')
 N.write(H/'fields-manifest.json',record);return dict(result='SCENE_PATH_TRIAL_SAVED',candidate=label,compile_errors=errors)

def coherent_shallows(N,label):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['ScenePath17'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));changes={};bed=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1')
 replacements={3:('return lerp(original,actual,atlasMask);','return lerp(original,actual,atlasMask*smoothstep(650,1100,depth));'),20:('return lerp(original,optical,smoothstep(0,0.02,min(min(UV.x,UV.y),min(1-UV.x,1-UV.y))));','return lerp(original,optical,smoothstep(0,0.02,min(min(UV.x,UV.y),min(1-UV.x,1-UV.y)))*smoothstep(650,1100,Bed*Bed*5000));'),22:('return lerp(original,optical,mask);','return lerp(original,optical,mask*smoothstep(650,1100,column));'),24:('return lerp(original,optical,region);','return lerp(original,optical,region*smoothstep(650,1100,Bed*Bed*5000));')}
 for index,(needle,replacement) in replacements.items():
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));old=node.get_editor_property('code');assert old.count(needle)==1;code=old.replace(needle,replacement);node.set_editor_property('code',code);changes[str(index)]=dict(before=old,after=code)
  if index in (20,24):
   inputs=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Bed'));inputs.append(entry);node.set_editor_property('inputs',inputs);assert E.connect_material_expressions(bed,'R',node,'Bed')
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);before_nodes={n['node']:n for n in expected['nodes']};after_nodes={n['node']:n for n in after['nodes']};assert before_nodes.keys()==after_nodes.keys()
 for key,value in before_nodes.items():
  actual=after_nodes[key];index=next((i for i in replacements if key.endswith(':MaterialExpressionCustom_'+str(i))),None)
  if index is None:V.C.equal(actual,value,'Other nodes unchanged');continue
  value['properties']['code']=changes[str(index)]['after']
  if index in (20,24):
   value['input_pin_names'].append('Bed');value['input_nodes_in_native_order'].append(bed.get_path_name());value['input_source_outputs'].append(dict(node=bed.get_path_name(),output='R',status='NATIVE_HELPER_RETURN'))
  V.C.equal(actual,value,'Only declared formula and bathymetry input changed')
 V.C.equal(after['settings'],expected['settings'],'Settings exact');V.C.equal(after['outputs'],expected['outputs'],'Outputs exact');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes=changes,scope='Original depth/color/opacity/emission below6.5m vertical bathymetry, smooth shared transition to scene-coherent path above11m; same masks outside atlas. Two added bathymetry inputs only.')
 N.write(H/'fields-manifest.json',record);return dict(result='COHERENT_SHALLOWS_TRIAL_SAVED',candidate=label,compile_errors=errors)
