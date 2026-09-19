"""Destination-only beach contact materials; originals never edited."""
import json
def prepare(N,H,DEST,variant):
 U=N.U;E=U.MaterialEditingLibrary;G=N.module('build_forest_floor_materials').Graph;W=N.module('new_island_water_native')
 assert variant=='DIAG';name='M_BeachContactDiagnostic';assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name)
 mat=U.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,U.Material,U.MaterialFactoryNew());assert mat
 g=G(mat);g.out(g.node('Constant3Vector',constant=U.LinearColor(.24,.38,.6,1)),'BASE_COLOR');g.out(g.node('Constant3Vector',constant=U.LinearColor(0,0,1,1)),'NORMAL');g.out(g.node('Constant',r=1),'ROUGHNESS');g.out(g.node('Constant',r=0),'SPECULAR')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 sig,graph=W.graph_proof(N,mat);receipt=dict(result='BEACH_FOOT1_DIAGNOSTIC_MATERIAL_SAVED',material=mat.get_path_name(),compile_errors=errors,signature=sig,graph=graph,scope='Uniform blue lit sand sections with flat tangent normal; diagnosis only.')
 N.write(H/'material-diag.json',receipt);return {k:v for k,v in receipt.items() if k!='graph'}
