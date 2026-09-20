"""Cloth02 adds gentle directional creases to the filtered canvas surface."""
import json,copy
NORMAL='''float2 phase=UV*float2(900,1200);
float2 footprint=max(abs(ddx(phase)),abs(ddy(phase)));
float2 aa=1-smoothstep(float2(.12,.12),float2(.25,.25),footprint);
float2 thread=sin(phase*6.2831853)*aa*.05;
// Low-amplitude elongated creases run up the fabric towards its ridge.
// Their uneven spacing avoids the previous round cellular bump pattern.
float v=UV.y*61+sin(UV.y*17)*1.3+UV.x*3.5;
float env=.18+.82*sin(saturate(UV.x)*3.14159265);
float2 crease=float2(.012*cos(v),.075*cos(v)+.023*cos(v*1.83+2))*env;
return normalize(float3(thread+crease,1));'''
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 assert s['selected']=='Original' and not (H/'prepared2.json').exists()
 p=json.loads((H/'prepared.json').read_text());src=next(iter(p['materials']));first=p['materials'][src];assert W.graph_proof(N,U.load_asset(first))[0]==p['proof'][src]['signature']
 dest=DEST+'/M_CampCloth02_canvas';assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(first,dest);assert mat
 node=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionCustom_1');node.set_editor_property('code',NORMAL)
 errors=list(E.recompile_material(mat));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 sig,g=W.graph_proof(N,mat);expected=copy.deepcopy(p['proof'][src]['graph']);expected=json.loads(json.dumps(expected).replace(first,src));next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_1'))['properties']['code']=NORMAL
 V.C.equal(json.loads(json.dumps(g).replace(mat.get_path_name(),src)),expected,'Only refined directional normal code differs from Cloth01')
 row=p['proof'][src];row.update(signature=sig,graph=g,compile_errors=errors);row['changed_node_properties']['MaterialExpressionCustom_1']['code']=NORMAL;p.update(materials={src:mat.get_path_name()},native_cycles=2)
 s['candidates']=p['materials'];N.write(H/'prepared2.json',p)
 return dict(result='CAMP_CLOTH02_PREPARED_UNASSIGNED',materials=1,source_cycles=0,native_cycles=2)
