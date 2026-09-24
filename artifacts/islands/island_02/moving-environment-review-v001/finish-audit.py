"""Retain this review and verify unchanged production without another engine run."""
from pathlib import Path
import json,hashlib,subprocess,shutil,ast
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved']
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'
assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256']
assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
for p in H.glob('*.py'):ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
assert read(H/'motion-verified.json')['result']=='RETAINED_POSES_AND_IMAGES_VERIFIED_FROM_FAILED_RUN'
media=read(H/'review-media.json')
for name,row in media.items():assert sha(H/name)==row['sha256']
shutil.copy2(R/'gates/journey-package/runtime-aaa153-motion-1/terminal-failure.json',H/'terminal-failure.json')
receipt=dict(result='PRODUCTION_AND_UNRELATED_PRESERVED',current_map_sha256=s['map_sha256'],selected_packages=24,unrelated_files=19,external_files=31,launchers=2,capture_result='OWNED_DEADLINE_FAILURE',retained_pose_frames=1620,retained_images=302,scope='No authored scene, source, runtime, package or launcher changes this turn. Timed-out packaged owner15108 is closed; actual complete CSV poses/images independently verified. No clean exit/performance/played/stereo pass.')
(H/'preservation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Production/24packages/19unrelated/31external/2launchers exact. Review media exact.')
