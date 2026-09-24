"""Persist completed delivery only after selected archive and actual visual review."""
from pathlib import Path
import json,gzip,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];B=R/'gates/journey-package/build-new-island-entrance-light-1';run=R/'gates/journey-package/runtime-entrance-light-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'runtime-retention.json')['result']=='RETAIN_ENTRANCE_LIGHT_DELIVERY'
assert read(B/'build-process.json')['native_exit_code']==0
assert read(run/'result.json')['exit_code']==0
assert read(H/'scope-verification.json')['result']=='ONLY_SEA_SLOT0_CHANGED'
assert read(H/'asset-verification-11336.json')['packages']==19
for name in ('aaa111-close-1','aaa111-fresh-close-1'):
 assert read(Path('D:/SeaplaneVR-Authoring/new-island/art-native')/name/'result.json')['result']=='ENTRANCE_PRODUCTION_CLOSED'
shutil.copyfile(B/'build-process.json',H/'build-process.json');(H/'build-package.json.gz').write_bytes(gzip.compress((B/'package.json').read_bytes(),mtime=0))
write(H/'rollback.json',dict(path=str(H/'JourneyBeforeEntranceLight.umap.rollback'),sha256=sha(H/'JourneyBeforeEntranceLight.umap.rollback'),external_on_d=True))
write(H/'ownership-released.json',dict(result='ALL_AUTHORING_BUILD_RUNTIME_OWNERS_RELEASED',editor_pids=[15008,11336],build_wrapper=4332,runtime_pid=read(run/'result.json')['pid'],ports_closed=[8000,9876]))
raw={}
for folder in list(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa111-*'))+[run]:
 for p in folder.rglob('*'):
  if p.is_file():raw[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
write(H/'raw-evidence.json',raw)
m=read(H/'production-manifest.json');m['package_pending']=False;write(H/'production-manifest.json',m)
metrics=read(run/'metrics.json');gpu={r['view']['name']:r['statistics']['GPUTime']['median'] for r in metrics['views']};write(H/'runtime-summary.json',dict(result='CURRENT_ARCH_LIGHT_RUNTIME_CHECKED',gpu_median_ms=gpu,scope=metrics['scope'],whole_goal_accepted=False))
text='''**AAA111 — entrance lighting integrated and delivered; NI-AAA ACTIVE / PROGRESS.**
Previous AAA110 saved/fresh-verified a water-lighting trial. H111=artifacts/islands/
island_02/entrance-review-v001. Three matched original/02still pairs inspected: outer
entrance, under roof and inner lagoon. Original also has the green entrance band;
02reduces overbright turquoise strips beneath the shaded arch and retains lagoon colour.
Original40frame motion000/020/039 and candidate14frame motion000/007/013 inspected.
Unequal sparse samples are not full-video/frame-rate acceptance. Compactreference6
inspected. This accepts a bounded lighting improvement, not submerged geometry completion.

Only GEN_Sea material0/override0 -> EntranceFields_V1Trial/MI_EntranceVolume02 changed
across625actors. No new source assets, shader edits, geometry/collision/C++/Blueprint
changes; all19saved trial assets remain exact. Native15008 saved/reopened map56085884;
BuiltData148e438f unchanged. Fresh11336 verified saved world,19assets/fourgraphs and
actual roof view. Rollback H111/JourneyBeforeEntranceLight.umap.rollback is byte-exact
oldmap e78959f4. All authoring owners closed. First promote failed before mutation on
missing transient flag; bounded adoption then promote2passed. First original-roof shot
has no PNG, excluded; roof-2 actual image inspected. Wait for screenshot files.

Build new-island-entrance-light-1 passed native BuildCookRun and full current package
verification. Actual selected02material/texture/graph and whole-world dependencies
verified in cook. Runtime-entrance-light-review-1 checked outer/roof/shore/home views,
600pose-verified frames each; player/independent-plane/gangway/rival startup passed.
Current source/cook/archive reverified after runtime,19unrelated files exact, both
launchers now select D:/SeaplaneVR-Builds/new-island-entrance-light-1/archive/Windows.
Previous compact-shrubs-1 archive retained. Runtime medians are in H111/runtime-summary.
This is mono diagnostic camera/startup evidence, not played flight/taxi/stereo90Hz.

New task-local motion client mcp1.12.4 works through site.addsitedir with dependencies
onD (client-requirements.txt). No system Python packages changed; failed2.2client
import was never used for native work. Fullraw54nativeframes, runtime outputs, receipts
and hashes retained. No repeating preparation/fresh/package checks without a new change.

Next: address remaining NI-V56-BED-01 submerged rock/shelf geometry, using the corrected
downward view and existing source/diagnostic findings before another change. Preserve
accepted cliffs, physical route/arch,15coastal rocks,18.5m jetty, foliage, beach and
flowing cliff light. Previous broad colour/substrate trials did not fix that geometry.
Initial streaming, normal played arrival/taxi/escape, stereo budgets and final user
review also remain open. Full AAA01..08 active; no final AAA/headset approval claimed.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA111 LIVE');j=s.index('**AAA110',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8');(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
preserved=read(H/'preservation.json');assert preserved['result']=='INTEGRATED_PRESERVATION_PASS'
write(H/'preservation-before-select.json',preserved)
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
preserved.update(selected_new_package=True,selector_verification='Both current selectors match reviewed selection receipt; earlier full preservation checks retained.')
write(H/'preservation.json',preserved)
print(json.dumps(dict(raw_files=len(raw),gpu_median_ms=gpu,map_sha256=m['map_sha256'])))
