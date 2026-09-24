"""Save reviewed sediment depth balance as two unassigned material instances."""
from pathlib import Path
import json,copy,runpy
H=Path(__file__).parent
def run(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;R=N.module('probe_production_water');W=runpy.run_path(str(H/'water-native.py'));g=json.loads((H/'group.json').read_text());row=s['before']['actors'][g['actor']]['components'][g['component']];sources=[row['materials'][1],row['materials'][4]];dest='/Game/SeaplaneVR/Islands/Island02/ShoreDepthBalance_V1Trial';records=[]
 for source,name in zip(sources,['MI_DepthBalance01Beach','MI_DepthBalance01Volume']):
  mi=U.load_asset(source);before=W['parameters'](U,R,mi);assert before['scalar']['SandDeepDepth']==850.0;expected=copy.deepcopy(before);expected['scalar']['SandDeepDepth']=450.0
  existing=U.EditorAssetLibrary.does_asset_exist(dest+'/'+name)
  if existing:
   inspected=json.loads((H/'partial-save-inspected.json').read_text());assert name=='MI_DepthBalance01Beach' and inspected['records'][0]['exists'];candidate=U.load_asset(dest+'/'+name);assert W['parameters'](U,R,candidate)==expected==inspected['records'][0]['parameters']
  else:candidate=U.EditorAssetLibrary.duplicate_asset(source,dest+'/'+name)
  assert candidate;assert candidate.get_editor_property('parent')==mi.get_editor_property('parent')
  E.set_material_instance_scalar_parameter_value(candidate,'SandDeepDepth',450.0);E.update_material_instance(candidate)
  assert W['parameters'](U,R,candidate)==expected;assert W['parameters'](U,R,mi)==before
  assert candidate.get_editor_property('base_property_overrides').export_text()==mi.get_editor_property('base_property_overrides').export_text()
  assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
  records.append(dict(source=source,candidate=candidate.get_path_name(),parent=candidate.get_editor_property('parent').get_path_name(),before=before,after=expected,base_property_overrides_exact=True,saved=True))
 r=dict(result='DEPTH_BALANCE_CANDIDATES_SAVED',records=records,scope='Only SandDeepDepth850->450cm. Original absorption160cm, colours, texture bindings, parent graph and base overrides preserved. Instances saved unassigned; map untouched. No new shader instructions or parent graph edits.',fresh_editor_reopen=False,whole_goal_accepted=False);N.write(H/'depth-balance-manifest.json',r);return r
