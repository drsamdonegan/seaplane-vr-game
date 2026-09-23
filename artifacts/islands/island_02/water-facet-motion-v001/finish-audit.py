"""Preserve the delivered scene/archive and record the specific moving review."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-aaa161-facet-motion-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];v=read(H/'motion-verified.json');assert v['result']=='PACKAGED_LOW_GLIDE_VERIFIED'
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'};changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
(H/'preservation.json').write_text(json.dumps(dict(result='PRODUCTION_AND_CURRENT_ARCHIVE_EXACT',map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],selected_packages=24,unrelated=19,external=31,selectors=2,archive_payload_files=51,package_sha256=s['package_sha256'],scope='Pre/post hashes verify selected production assets, map/BuiltData, unrelated/external files, both selectors and every archive payload byte. No editor was opened and no source/assets were changed. Historical full source/cook proof remains H160; not repeated here.',whole_goal_accepted=False),indent=2)+'\n')
print('Current production/archive exact; no authored changes')
