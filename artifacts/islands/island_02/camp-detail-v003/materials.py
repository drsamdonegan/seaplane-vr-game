"""Weathered canvas copies; preserves existing weave, creases and material settings."""
import json,copy
COLOR='''
// P is existing tent-local centimetres. Metre-scale bleaching, rain tracks and
// dirt at the hem are distinct from the separately filtered fibre normal.
float cloud=v.n(P/46+float3(2,7,3));
float grain=v.n(P/5.5+float3(17,1,8));
float streak=v.n(float3(P.y*.12,P.z*.007,abs(P.x)*.006));
float edgeNoise=v.n(float3(P.x*.07,P.y*.07,3));
float hem=1-smoothstep(1+edgeNoise*7,19+edgeNoise*12,P.z);
float bleach=smoothstep(.22,.82,cloud)*.48;
float3 cloth=lerp(float3(.55,.405,.215),float3(.68,.555,.355),bleach);
cloth*=.94+.10*grain-.15*pow(saturate(streak),3);
cloth=lerp(cloth,float3(.235,.169,.088),hem*.53);
return cloth;
'''
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 assert not s['applied'] and not (H/'prepared.json').exists()
 src=s['cloth']['path'];old=U.load_asset(src);assert W.graph_proof(N,old)[0]==s['cloth']['signature']
 code=next(n['properties']['code'] for n in s['cloth']['graph']['nodes'] if n['node'].endswith(':MaterialExpressionCustom_0'))
 prefix=code[:code.index('Noise v;')]+ 'Noise v;'
 materials={};proof={}
 for role,name in [('canvas','M_CampCanvas03'),('repair','M_CampRepair03')]:
  path=DEST+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src,path);assert mat
  body=prefix+COLOR
  if role=='repair':body=body.replace('float3(.55,.405,.215)','float3(.42,.335,.215)').replace('float3(.68,.555,.355)','float3(.54,.465,.325)').replace('bleach);','bleach*.45);')
  node=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionCustom_0');node.set_editor_property('code',body)
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  sig,graph=W.graph_proof(N,mat);expected=copy.deepcopy(s['cloth']['graph']);next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_0'))['properties']['code']=body
  V.C.equal(json.loads(json.dumps(graph).replace(mat.get_path_name(),src)),expected,'Only canvas base-colour code differs; weave/creases/roughness/settings retained')
  materials[role]=mat.get_path_name();proof[role]=dict(signature=sig,graph=graph,compile_errors=errors)
  (H/(name+'.hlsl')).write_text(body)
 result=dict(result='CAMP03_CANVAS_PREPARED_UNASSIGNED',materials=materials,proof=proof,source_material=src,scope='Localized fabric weathering and replacement cloth tone; no textures, WPO or shared material changes.')
 N.write(H/'prepared.json',result);return dict(result=result['result'],materials=materials,compile_errors=[])

def refine_patch(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 assert not s['applied'] and not (H/'prepared2.json').exists()
 p=json.loads((H/'prepared.json').read_text());src=p['materials']['repair'];assert W.graph_proof(N,U.load_asset(src))[0]==p['proof']['repair']['signature']
 path=DEST+'/M_CampRepair04';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src,path);assert mat
 code='''float2 phase=UV*float2(900,1200);
float2 footprint=max(abs(ddx(phase)),abs(ddy(phase)));
float2 aa=1-smoothstep(float2(.12,.12),float2(.25,.25),footprint);
return normalize(float3(sin(phase*6.2831853)*aa*.045,1));'''
 next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionCustom_1').set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 sig,g=W.graph_proof(N,mat);expected=copy.deepcopy(p['proof']['repair']['graph']);next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_1'))['properties']['code']=code
 V.C.equal(json.loads(json.dumps(g).replace(mat.get_path_name(),src)),expected,'Only repair cloth normal removes compressed roof creases')
 p['materials']['repair']=mat.get_path_name();p['proof']['repair']=dict(signature=sig,graph=g,compile_errors=errors);p['refinement']='The small repair retains filtered weave but no full-roof elongated crease pattern.';N.write(H/'prepared2.json',p)
 return dict(result='CAMP03_REPAIR_REFINED_UNASSIGNED',material=mat.get_path_name(),compile_errors=[])
