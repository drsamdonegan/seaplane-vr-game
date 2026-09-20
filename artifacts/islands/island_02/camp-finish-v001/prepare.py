"""Cloth01: remove broad artificial bump; filter fine threads per UV axis."""
import json

NORMAL='''// UV islands are normalized cloth panels. Thread detail is submillimetre
// on the main roof and fades before one pixel spans a quarter of a cycle.
float2 phase=UV*float2(2800,3600);
float2 footprint=max(abs(ddx(phase)),abs(ddy(phase)));
float2 aa=1-smoothstep(float2(.12,.12),float2(.25,.25),footprint);
float2 thread=sin(phase*6.2831853)*aa*.035;
return normalize(float3(thread,1));'''

def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 assert not s['candidates'] and not (H/'prepared.json').exists()
 src=next(k for k in s['materials'] if k.endswith('M_CoveArrival_canvas'));old=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==old['signature']
 dest=DEST+'/M_CampCloth01_canvas';assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat
 changed={}
 for n in E.get_material_expressions(mat):
  if n.get_name()=='MaterialExpressionCustom_1':n.set_editor_property('code',NORMAL);changed[n.get_name()]={'code':NORMAL}
  elif n.get_name()=='MaterialExpressionCustom_0':
   code=n.get_editor_property('code');assert '.90+.16*broad' in code;code=code.replace('.90+.16*broad','.95+.06*broad');n.set_editor_property('code',code);changed[n.get_name()]={'code':code}
 assert len(changed)==2
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));expected=json.loads(json.dumps(old['graph']))
 for n in expected['nodes']:
  name=n['node'].split(':')[-1]
  if name in changed:n['properties'].update(changed[name])
 V.C.equal(normalized,expected,'Only two declared custom shader code bodies changed')
 proof=dict(materials={src:mat.get_path_name()},proof={src:dict(signature=sig,graph=graph,changed_node_properties=changed,compile_errors=errors)},textures={},source_cycles=0,native_cycles=1)
 s['candidates']=proof['materials'];N.write(H/'prepared.json',proof)
 return dict(result='CAMP_CLOTH01_PREPARED_UNASSIGNED',materials=1,bindings=1,source_cycles=0,native_cycles=1)
