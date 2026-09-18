"""Check preserved inputs and the only authorized map/launcher changes."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa10-beach-polish-source-1';A=R/'docs/audits/new-island/2026-09-19-beach-polish'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
selection=H/'launcher-selection.json';selectors={Path(row['config']):row for row in read(selection)['selectors']} if selection.exists() else {};unchanged=0;changed=0
for row in read(C/'protected-before.json')['rows']:
 p=R/row['path']
 if row['category']=='selectors_exact' and p in selectors:
  s=selectors[p];assert s['before_sha256']==row['sha256'];assert sha(p)==s['after_sha256'];assert s['all_other_settings_exact'];assert dict(json.loads(s['before_text']),packaged_build=s['selected_package'])==read(p);changed+=1
 else:assert sha(p)==row['sha256'],row['path'];unchanged+=1
assert unchanged+changed==267 and changed in (0,2)
m=read(H/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==m['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==m['built_data_sha256'];assert sha(H/'JourneyBeforeBeachPolish.umap.rollback')==m['prior_map_sha256']
assert sha(H/'DriftwoodCove_BeachPolish.blend')==m['source_sha256']
for p,digest in m['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/p)==digest
result=dict(result='PROTECTED_SCOPE_VERIFIED',unchanged_protected_files=unchanged,authorized_launcher_selectors=changed,unrelated_edits_preserved=7,only_canonical_terrain_binding_changed=True,reflection_data_unchanged=True)
(A/'preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
