"""Temporary flat-normal control on existing shore actors; never save candidates."""
from pathlib import Path
import importlib.util,json,gzip,copy,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(mode,run_id):
 spec=importlib.util.spec_from_file_location('_flat_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True);level=U.get_editor_subsystem(U.LevelEditorSubsystem);E=U.MaterialEditingLibrary
 base=ROOT/'gates/mcp/rock-normal-fresh-close-1';pins=S.read(base/'result.json')['packages'];expected=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
 materials=['/Game/SeaplaneVR/Environment/ShoreRocks_V1/M_'+n for n in ['coast_rocks_05','boulder_01']];dest='/Game/SeaplaneVR/Environment/Diagnostic_FlatNormal';r=dict(mode=mode,pid=os.getpid(),saved=False)
 if mode=='INSPECT':
  S.compare_world(O.observe(U,N),expected,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean baseline required');S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Empty diagnostic destination required')
  r['materials']=[];r['components']=[]
  for path in materials:
   mat=U.load_asset(path);node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL);S.require(isinstance(node,U.MaterialExpressionTextureSample),'Direct normal texture required');tex=node.get_editor_property('texture')
   r['materials'].append(dict(path=path,normal_texture=tex.get_path_name(),srgb=tex.srgb,compression=str(tex.compression_settings),flip_green=tex.flip_green_channel,tangent_space=mat.get_editor_property('tangent_space_normal')))
  for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in actor.get_components_by_class(U.StaticMeshComponent):
    mat=c.get_material(0)
    if mat and mat.get_path_name().split('.')[0] in materials:r['components'].append(dict(path=c.get_path_name(),material=mat.get_path_name().split('.')[0]))
  S.require(len(r['components'])==39,'Expected39 shore components');setattr(U,'_shore_flat_control',r)
 elif mode=='FLAT':
  p=getattr(U,'_shore_flat_control');S.require(p['pid']==os.getpid() and p['mode']=='INSPECT','Same inspected editor required');S.require(not O.dirty_package_names(U),'Clean before control required');mapping={}
  for path in materials:
   target=dest+'/'+path.rsplit('/',1)[1];mat=U.EditorAssetLibrary.duplicate_asset(path,target);S.require(mat,'Diagnostic copy failed')
   node=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector);node.set_editor_property('constant',U.LinearColor(0,0,1,1));S.require(E.connect_material_property(node,'',U.MaterialProperty.MP_NORMAL),'Flat normal connection failed');errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Diagnostic compile failed');mapping[path]=mat
  for row in p['components']:
   c=U.find_object(None,row['path']);c.get_owner().modify();c.modify();c.set_material(0,mapping[row['material']])
  level.editor_set_game_view(True);p['mode']='FLAT';r['components']=p['components'];r['diagnostic_materials']=[m.get_path_name() for m in mapping.values()]
 elif mode=='RESTORE':
  p=getattr(U,'_shore_flat_control');S.require(p['mode']=='FLAT','Existing control required');S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved bindings failed')
  for path in materials:S.require(U.EditorAssetLibrary.delete_asset(dest+'/'+path.rsplit('/',1)[1]),'Delete owned unsaved diagnostic failed')
  level.editor_set_game_view(False);S.compare_world(O.observe(U,N),expected,N.C);S.require(not O.dirty_package_names(U),'Clean restored scene required');p['mode']='RESTORED'
 else:raise ValueError('Scoped mode required')
 actual=O.observe(U,N);normal=copy.deepcopy(actual)
 if mode=='FLAT':
  for row in r['components']:
   cp=row['path'];ap=cp.rsplit('.',1)[0]
   for key in ['materials','override_materials']:normal['actors'][ap]['components'][cp][key]=expected['actors'][ap]['components'][cp][key]
 S.compare_world(normal,expected,N.C);S.require(A.packages()==pins,'No disk package may change');F.world_file(out/'world-after.json.gz',actual)
 r.update(result='ROCK_FLAT_'+mode+'_PASS',packages=pins,dirty=O.dirty_package_names(U),actors=len(actual['actors']));F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
