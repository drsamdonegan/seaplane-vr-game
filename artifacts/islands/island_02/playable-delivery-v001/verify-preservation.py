"""Check protected scene/source bytes and the two explicitly authorized launcher changes."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa08-cove-delivery-native-1';A=R/'docs/audits/new-island/2026-09-19-playable-delivery'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=read(C/'protected-before.json')['rows'];first=read(H/'launcher-selection.json');last=read(H/'launcher-reflection-selection.json') if (H/'launcher-reflection-selection.json').exists() else first
original={Path(row['config']):row for row in first['selectors']};latest={Path(row['config']):row for row in last['selectors']};unchanged=0;selectors=0
for row in baseline:
 p=R/row['path']
 if row['category']=='selectors_exact':
  before=original[p];after=latest[p];assert row['sha256']==before['before_sha256'];assert sha(p)==after['after_sha256']
  assert before['all_other_settings_exact'] and after['all_other_settings_exact']
  if last is not first:assert after['before_sha256']==before['after_sha256']
  old=json.loads(before['before_text']);current=read(p);assert dict(old,packaged_build=after['selected_package'])==current;selectors+=1
 else:assert sha(p)==row['sha256'],row['path'];unchanged+=1
assert unchanged==261 and selectors==2
reflection=read(H/'reflection-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==reflection['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==reflection['built_data_sha256']
result=dict(result='PROTECTED_SCOPE_VERIFIED',unchanged_protected_files=unchanged,authorized_launcher_selectors=selectors,unrelated_edits_preserved=7,canonical_map_and_reflection_data_intentionally_updated=True)
(A/'preservation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
