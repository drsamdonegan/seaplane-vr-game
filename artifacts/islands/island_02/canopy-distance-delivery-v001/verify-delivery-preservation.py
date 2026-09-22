"""Bind the prior broad audit to post-build checks without rehashing untouched history."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=read(H/'preservation-prepromotion.json');assert before['result']=='INTEGRATED_PRESERVATION_PASS'
b=read(H/'baseline.json');saved=read(H/'production-manifest.json');assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(R/'gates/mcp/aaa138-canopy-package-1/unrelated-restored.json')['result']=='ALL_19_UNRELATED_FILES_EXACT'
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for name,digest in saved['packages'].items():assert sha(R/name)==digest,name
mapfile=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';assert sha(mapfile)==saved['map_sha256']
assert sha(H/'JourneyBeforeCanopyDistance.umap.rollback')==b['saved']['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py',mapfile.relative_to(R).as_posix()}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
result={**before,'map_sha256':saved['map_sha256'],'post_build':dict(result='AFFECTED_AND_UNRELATED_FILES_EXACT',scope='Fresh affected/source audit and its link to the prior full historical audit are retained in the pre-promotion receipt. Fresh complete package/source/cook/archive check covers build inputs. Post-build checks cover current map/BuiltData/material+mesh packages, rollback, all19unrelated and31external files, both launchers, and exact tracked change scope. Untouched historical Blender evidence is not rehashed a second time.',prior_audit_sha256=sha(H/'preservation-prepromotion.json'),package_reverification_sha256=sha(H/'package-reverified.json'),changed_tracked=sorted(changed))}
(H/'preservation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print('Post-build affected files, external files and unrelated work verified.')
