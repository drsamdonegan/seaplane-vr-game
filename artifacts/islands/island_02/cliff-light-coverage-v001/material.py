"""Duplicate current cliff receiver and change only Custom99 coverage."""
from pathlib import Path
import json,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/LightCoverage_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');params=runpy.run_path(str(H.with_name('shore-edge-analysis-v001')/'water-native.py'))['parameters'];old=read(H/('inspection-'+str(s['pid'])+'.json'));case=read(H/'Coverage01-case.json');mi=U.load_asset(old['source']);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
 def bindings(mat):return {n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(mat) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))}
 assert sig==old['signature']==case['source_signature'];V.C.equal(params(U,R,mi),old['parameters'],'Current parameters');V.C.equal(bindings(parent),old['texture_bindings'],'Current texture bindings');assert not any(U.EditorAssetLibrary.does_asset_exist(DEST+'/'+n) for n in ('M_Coverage01','MI_Coverage01'));(out/'executed-material.py').write_bytes(Path(__file__).read_bytes())
 mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_Coverage01');assert mat;nodes={n.get_name():n for n in E.get_material_expressions(mat)};expected=json.loads(json.dumps(graph).replace(parent.get_path_name(),mat.get_path_name()))
 for key,code in case['changes'].items():
  nodes[key].set_editor_property('code',code);next(row for row in expected['nodes'] if row['node']==nodes[key].get_path_name())['properties']['code']=code
 sig2,graph2=W.graph_proof(N,mat);V.C.equal(graph2,expected,'Only declared Custom99 coverage edit');V.C.equal(bindings(mat),old['texture_bindings'],'All direct texture fields exact');errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 candidate=U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),DEST+'/MI_Coverage01');assert candidate;E.set_material_instance_parent(candidate,mat);E.update_material_instance(candidate);assert candidate.get_editor_property('base_property_overrides').export_text()==old['base_overrides'];V.C.equal(params(U,R,candidate),old['parameters'],'All effective instance parameters exact');assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
 files={}
 for a in (mat,candidate):
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(a.get_path_name().split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 record=dict(result='CLIFF_COVERAGE_SAVED_UNASSIGNED',material=candidate.get_path_name(),parent=mat.get_path_name(),signature=sig2,graph=graph2,changes=case['changes'],parameters=params(U,R,candidate),texture_bindings=bindings(mat),base_overrides=candidate.get_editor_property('base_property_overrides').export_text(),packages=files,compile_errors=errors,production_accepted=False);N.write(H/'Coverage01.json',record);return {k:v for k,v in record.items() if k not in ('graph','changes','parameters','texture_bindings','base_overrides')}
