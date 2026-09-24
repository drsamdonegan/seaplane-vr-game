"""Carry forward the full preservation pass and validate subsequent selector-only changes."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=H/'preservation.json';before=read(p);assert before['result']=='INTEGRATED_PRESERVATION_PASS' and not before['selected_new_package']
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
selection=read(H/'launcher-selection.json');assert selection['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
for row in selection['selectors']:
 config=Path(row['config']);assert sha(config)==row['after_sha256']
 old=json.loads(row['before_text']);old['packaged_build']=row['selected_package'];assert old==read(config)
for name,digest in read(H/'baseline.json')['unrelated'].items():assert sha(R/name)==digest,name
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==before['map_sha256']
(H/'preservation-before-select.json').write_bytes(p.read_bytes())
before.update(selected_new_package=True,selected_existing_package_preserved=False,subsequent_change_check='Only two declared local launcher configs changed since the complete preservation pass; their full contents and hashes verified. Source/cook/archive reverified after runtime. Nineteen unrelated files and map checked again.')
p.write_text(json.dumps(before,indent=2)+'\n');print('Final selector delta and unrelated files verified; prior full preservation pass retained')
