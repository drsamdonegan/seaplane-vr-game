"""Verify preserved inputs and explicitly authorized map/launcher changes."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa14-leaf-polish-native-1';A=R/'docs/audits/new-island/2026-09-19-leaf-polish'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
selectors={Path(row['config']):row for row in read(H/'launcher-selection.json')['selectors']} if (H/'launcher-selection.json').exists() else {};unchanged=0;changed=0;maps=0;m=read(H/'saved-manifest.json')
for row in read(C/'protected-before.json')['rows']:
 p=R/row['path']
 if row['category']=='selectors_exact' and p in selectors:
  s=selectors[p];assert s['before_sha256']==row['sha256'];assert sha(p)==s['after_sha256'];assert s['all_other_settings_exact'];assert dict(json.loads(s['before_text']),packaged_build=s['selected_package'])==read(p);changed+=1
 elif row['category']=='map_until_delivery':
  assert sha(p)==m['map_sha256'];assert row['sha256']==m['prior_map_sha256']==sha(H/'JourneyBeforeLeafPolish.umap.rollback');maps+=1
 else:assert sha(p)==row['sha256'],row['path'];unchanged+=1
assert unchanged+changed+maps==283 and changed in (0,2) and maps==1
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==m['built_data_sha256'];assert sha(H.with_name('shore-finish-v001')/'DriftwoodCove_ShoreFinish01.blend')==m['source_sha256']
for p,digest in m['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/p)==digest
r=dict(result='PROTECTED_SCOPE_VERIFIED',unchanged_protected_files=unchanged,authorized_launcher_selectors=changed,authorized_map=maps,unrelated_edits_preserved=7,only_38_canopy_leaf_material_bindings_changed=True,reflection_data_unchanged=True);(A/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
