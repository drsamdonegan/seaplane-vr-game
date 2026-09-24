"""Controlled lagoon column trial; original exterior and home formulas retained."""
from pathlib import Path
import json
H=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/CoastSubstrate_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 base=read(H.with_name('coast-column-v001')/'water-manifest.json')['candidates']['ColumnShelf03'];label='RefractedColumn11'
 sig,graph=W.graph_proof(N,U.load_asset(base['parent']));assert sig==base['signature'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);expected=json.loads(json.dumps(graph).replace(base['parent'],mat.get_path_name()))
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');code=node.get_editor_property('code')
 needle='return lerp(raw,float2(depth,depth/cosine),smoothstep(0,0.02,edge)*coverage*smoothstep(20,150,raw.x));';assert code.count(needle)==1
 code=code.replace(needle,'float cosAir=saturate(abs(normalize(Eye-P).z));float cosWater=sqrt(max(1-(1-cosAir*cosAir)/(1.333*1.333),0.001));return lerp(raw,float2(depth,depth/cosWater),smoothstep(0,0.02,edge)*coverage);')
 node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_3'))['properties']['code']=code
 errors=list(E.recompile_material(mat));assert not errors,errors;sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only lagoon/passage depth equation changed');assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 row=dict(parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,compile_errors=errors,production_accepted=False,scope='Lagoon/passage measured atlas column, approximate refracted path using Snell cosine for flat water. Removes scene-hit threshold in coverage. Not a full ray march, exterior/home equations original.')
 N.write(H/'trials-manifest.json',dict(candidates={label:row}));return dict(result='REFRACTED_COLUMN_TRIAL_SAVED',candidate=label)
