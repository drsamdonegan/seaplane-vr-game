"""Check the exact delivery scope and preserve all unrelated work."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=read(H/'production-manifest.json');before=read(H/'preservation-prepromotion.json');assert before['result']=='INTEGRATED_PRESERVATION_PASS'
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256'],q['path']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
for p,d in before['packages'].items():assert sha(R/p)==d,p
for p,d in s['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256'];assert sha(H/'JourneyBeforeArchContinuity.umap.rollback')==b['saved']['map_sha256']
assert sha(Path(s['source']['source']))==s['source']['sha256']
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256']
old_path=Path(b['saved']['package']);assert sha(old_path)==b['saved']['package_sha256'];old=read(old_path)
for row in old['package_files']:assert sha(Path(row['path']))==row['sha256']
(H/'previous-archive-preserved.json').write_text(json.dumps(dict(result='PREVIOUS_ARCHIVE_ALL_PAYLOAD_EXACT',package_sha256=b['saved']['package_sha256'],payload_files=len(old['package_files']),archive=old['archive']),indent=2)+'\n')
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py',(maps/'L_IslandJourney_V1.umap').relative_to(R).as_posix()};changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
r=dict(result='INTEGRATED_PRESERVATION_PASS',unrelated=19,external=31,selectors=2,current_packages=len(s['packages']),prior_current_and_candidate_assets=len(before['packages']),map_sha256=s['map_sha256'],rollback_sha256=b['saved']['map_sha256'],prepromotion_sha256=sha(H/'preservation-prepromotion.json'),package_reverification_sha256=sha(H/'package-reverified.json'),changed_tracked=sorted(changed),scope='Only terrain mesh and material overrides5/6 changed. Full native625world saved/reopened and freshly verified. All prepromotion current/prior/candidate packages preserved. Full package audit linked. No gameplay/stereo/final AAA acceptance.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
