"""Use measured scene-hit optical path consistently near the second island."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoastBoundary_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,label):
 if label=='Transmission15':return transmission(N,label)
 if label=='ClearDepth14':return clarity(N,label)
 if label=='RefractedPath13':return refracted(N,label)
 assert label in ('OpticalPath12',)
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');base=read(H.with_name('coast-column-v001')/'water-manifest.json')['candidates']['ColumnShelf03'];record=read(H/'fields-manifest.json');assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()))
 mask='smoothstep(0,0.02,min(min(UV.x,UV.y),min(1-UV.x,1-UV.y)))'
 changes={}
 def alter(i,transform):
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(i));old=node.get_editor_property('code');code=transform(old);assert code!=old;node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_'+str(i)))['properties']['code']=code;changes[str(i)]=dict(before=old,after=code)
 def depth(old):
  head=old[:old.index('raw.x=lerp')]
  tail=old[old.index('raw.x=lerp'):].replace('return ','float2 original=',1)
  return head+'float2 measured=float2(min(raw.x,depth),raw.y);'+tail+'return lerp(original,measured,'+mask+');'
 alter(3,depth)
 def color(old):
  old=old.replace('return lerp(Old,','float3 original=lerp(Old,')
  return old+'float t=1-exp(-max(D.y,0)/2200);float3 optical=lerp(float3(.008,.145,.115),float3(.002,.027,.061),t);return lerp(original,optical,'+mask+');'
 alter(20,color)
 def alpha(old):
  old=old.replace('return lerp(A,1,extinction*mask);','float original=lerp(A,1,extinction*mask);')
  return old+'float optical=(.035+.965*(1-exp(-max(Raw.y,0)/1600)))*smoothstep(0,12,Raw.x);return lerp(original,optical,mask);'
 alter(22,alpha)
 def volume(old):
  old=old.replace('return E+C*','float3 original=E+C*')
  return old+'float3 optical=(E*.35+C*.65)*smoothstep(0,80,D.x)*(1-saturate(F));return lerp(original,optical,region);'
 alter(24,volume)
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only four specified optical nodes changed');assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,production_accepted=False,changes=changes,scope='Actual underwater scene-hit path controls tint and extinction; atlas caps contact vertical depth. No geometry changes. Original outside second-island masks. Artistic optical approximation, not refracted volume transport.')
 N.write(H/'fields-manifest.json',record);return dict(result='OPTICAL_PATH_TRIAL_SAVED',candidate=label,compile_errors=errors)

def refracted(N,label):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['OpticalPath12'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code');code=original.replace('return lerp(original,measured,','float2 prior=lerp(original,measured,')
 code+='''
float atlasMask=smoothstep(0,.02,edge);
[branch] if(atlasMask<=0) return prior;
float3 R=refract(normalize(P-Eye),float3(0,0,1),1.0/1.333);
float2 dUV=float2(.8*R.x-.6*R.y,.6*R.x+.8*R.y)/50000;
float dz=max(-R.z,.1),lo=0,hi=6500;
[loop] for(int i=1;i<=16;i++) {
 float q=(float)i/16,t=6500*q*q;
 float b=Texture2DSampleLevel(BedTex,BedTexSampler,UV+dUV*t,0).r;
 float bed=b*b*5000;
 if(t*dz>=bed) {hi=t;break;}
 lo=t;
}
[unroll] for(int j=0;j<5;j++) {
 float mid=(lo+hi)*.5;
 float b=Texture2DSampleLevel(BedTex,BedTexSampler,UV+dUV*mid,0).r;
 if(mid*dz>=b*b*5000)hi=mid;else lo=mid;
}
float optical=(lo+hi)*.5;
// Very shallow contacts retain actual foreground-object intersection.
optical=lerp(min(optical,measured.y),optical,smoothstep(20,80,measured.x));
return lerp(prior,float2(measured.x,optical),atlasMask);
'''
 entries=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('BedTex'));entries.append(entry);node.set_editor_property('inputs',entries);node.set_editor_property('code',code)
 tex=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1').get_editor_property('texture');obj=E.create_material_expression(mat,U.MaterialExpressionTextureObject);obj.set_editor_property('texture',tex);assert E.connect_material_expressions(obj,'',node,'BedTex')
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat)
 expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));beforeNodes={n['node']:n for n in expected['nodes']};afterNodes={n['node']:n for n in after['nodes']};assert len(afterNodes)==len(beforeNodes)+1
 for key,value in beforeNodes.items():
  if key!=node.get_path_name():V.C.equal(afterNodes[key],value,'All other optical nodes unchanged')
 V.C.equal(after['settings'],expected['settings'],'Material settings exact');V.C.equal(after['outputs'],expected['outputs'],'Outputs exact');assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes={'3':dict(before=original,after=code)},scope='16 expanding depth-atlas ray steps and five bisections along Snell-refracted view direction. OpticalPath12 tint/extinction. Height-field approximation; overhead surfaces/foreground contacts need review.')
 N.write(H/'fields-manifest.json',record);return dict(result='REFRACTED_PATH_TRIAL_SAVED',candidate=label,compile_errors=errors)

def clarity(N,label):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['RefractedPath13'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));changes={}
 for index,old,new in [(20,'float t=1-exp(-max(D.y,0)/2200)','float t=1-exp(-max(D.y,0)/1100)'),(22,'1-exp(-max(Raw.y,0)/1600)','1-exp(-max(Raw.y,0)/800)')]:
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index));code=node.get_editor_property('code');assert code.count(old)==1;changes[str(index)]=dict(before=code,after=code.replace(old,new));node.set_editor_property('code',code.replace(old,new));next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code.replace(old,new)
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only optical tint/absorption lengths changed');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,production_accepted=False,changes=changes,scope='RefractedPath13 with 11m tint decay and 8m absorption. Inspect shallow clarity and deep silhouette leakage before acceptance.')
 N.write(H/'fields-manifest.json',record);return dict(result='CLEAR_DEPTH_TRIAL_SAVED',candidate=label,compile_errors=errors)

def transmission(N,label):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=read(H/'fields-manifest.json');base=record['candidates']['ClearDepth14'];assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');old=node.get_editor_property('code');needle='1-exp(-max(Raw.y,0)/800)';assert old.count(needle)==1;code=old.replace(needle,'1-exp(-max(max(Raw.y,Actual.y),0)/800)');entries=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Actual'));entries.append(entry);node.set_editor_property('inputs',entries)
 source=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_0');assert E.connect_material_expressions(source,'',node,'Actual');node.set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,after=W.graph_proof(N,mat);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()));beforeNodes={n['node']:n for n in expected['nodes']};afterNodes={n['node']:n for n in after['nodes']};assert set(beforeNodes)==set(afterNodes)
 for key,value in beforeNodes.items():
  if key!=node.get_path_name():V.C.equal(afterNodes[key],value,'Only transmission alpha node changes')
 V.C.equal(after['settings'],expected['settings'],'Settings exact');V.C.equal(after['outputs'],expected['outputs'],'Outputs exact');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=after,compile_errors=errors,production_accepted=False,changes={'22':dict(before=old,after=code)},scope='Refracted scattering path retained; transmission uses longer of refracted bed path and actual un-refracted scene-hit path to avoid distant vertical-wall leakage. Conservative screen-space approximation; no refraction of background image.')
 N.write(H/'fields-manifest.json',record);return dict(result='TRANSMISSION_TRIAL_SAVED',candidate=label,compile_errors=errors)
