"""Persist this delivery only after native, package and selection receipts pass."""
from pathlib import Path
import json, hashlib
H=Path(__file__).parent; R=H.parents[3]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
for name,result in {
    'package-reverified.json':'CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED',
    'island-cook-verification.json':'INTEGRATED_COOK_DEPENDENCIES_PASS',
    'launcher-selection.json':'CURRENT_INTEGRATED_BUILD_SELECTED',
    'preservation.json':'INTEGRATED_PRESERVATION_PASS',
    'native-evidence-manifest.json':'EVERY_ARCHIVE_MEMBER_VERIFIED',
    'runtime-visual-review.json':'PACKAGED_INTEGRATED_VISUALLY_REVIEWED',
}.items(): assert read(H/name)['result']==result,name
saved=read(H/'production-manifest.json'); assert saved['package_pending'] is False
assert read(H/'preservation.json')['selected_new_package'] is True
package=read(Path(saved['package'])); assert package['result']=='PASS'
assert sha(Path(saved['package']))==saved['package_sha256']
metrics=read(H/'runtime-metrics.json'); archive=read(H/'native-evidence-manifest.json')
timings='; '.join(v['view']['name']+' '+format(v['statistics']['GPUTime']['median'],'.2f')+' ms' for v in metrics['views'])
block=f'''**AAA170 - continuous arch-foot terrain delivered in the playable build.**
H170=artifacts/islands/island_02/arch-delivery-v001; parent dbc32474. This turn PROGRESS.
H170 production-manifest.json / production-world.json.gz now own authored authority:
map {saved['map_sha256']}, BuiltData148e438f unchanged.
Native20628 saved/reopened625 actors; independent full-world comparison found only
terrain mesh, effective materials and override-materials changed. Slots0..4 exact;
wet slots5/6 append the qualified H169 materials. Rollback retains H160 map1a1251f9.
Source H168 ArchContinuity01.blend9d67657d, FBXf0270d68, native997982fc,
three LODs3049728/1524864/762432; H169 shader71e2f717.30 selected/default packages.
Fresh15856 verified the entire scene, import metadata, LODs, graph, parameters and
explicit texture bindings. Four native frame20 captures passed pose/FOV; final opened.
Both editors closed normally. Existing flowing cliff light and water retained.
Build new-island-arch-continuity-1 PASS exit0,0 cook errors/5 warnings (HMD, MCP notice,
three slow-cache reads). Cook verification contains {len(read(H/'island-cook-verification.json')['cooked_dependencies'])} dependencies.
Runtime-arch-continuity-review-1 exited0; four original1600x900 images opened and
all2400 CSV rows verified at actual poses. GPU medians: {timings}.
Normal player/aircraft/gangway and rival initialization verified. MonoD3D11 only;
no new played arrival/taxi/berth/escape, stereo or90Hz claim.
Complete source/cook/stage/archive inventory reverified after runtime. Both launchers
now select {package['archive']}.
Package receipt SHA256 {saved['package_sha256']}.
Prior51 payload files and old sourcebbca346d preserved;19 unrelated/31 external files,
all prior/current packages exact. Only two launcher selectors changed externally.
All {len(archive['files'])} raw evidence members archived/rehashed. Read REVIEW.md and STATE.json.
All native owners closed. H168 collision/LOD/motion and H169 ABAB qualification remain
linked evidence; no new shape/material study required. Full NI-AAA remains ACTIVE.
NEXT compare current packaged inside/down views with the references and address the
remaining water-reflection boundary and beach appearance in one bounded art pass.
Preserve delivered arch continuity, accepted cliffs, home, caustics and route clearance.
Final user review and played/stereo acceptance remain open. Heavy outputs stay on D.
'''
state=R/'docs/goals/GAME-STATE.md'; text=state.read_text(encoding='utf-8')
start=text.index('**AAA170 WIP'); end=text.index('**AAA164',start)
state.write_text(text[:start]+block+'\n\n'+text[end:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
(H/'WIP.md').write_text('# Historical work-in-progress marker\n\nSuperseded by STATE.json, REVIEW.md and the current AAA170 block in GAME-STATE.\nBoth native editors and the package/runtime owners have exited. The verified new archive is selected.\n',encoding='utf-8')
record=dict(result='ARCH_CONTINUITY_PLAYABLE_DELIVERED',parent='dbc32474',goal_status='active',
    map_sha256=saved['map_sha256'],package=saved['package'],package_sha256=saved['package_sha256'],
    archive=package['archive'],all_native_owners_closed=True,build_run='new-island-arch-continuity-1',
    runtime_run='runtime-arch-continuity-review-1',evidence_archive_sha256=archive['archive_sha256'],
    evidence_members=len(archive['files']),next='Bounded current-package reference review of water reflection boundary and beach. Preserve delivered arch continuity.',
    limitations=['Four stationary mono packaged views, not played arrival/taxi/berth/escape.','No stereo/90Hz pass.','Final user visual approval remains open.'],whole_goal_accepted=False)
for name in ('STATE.json','continuation.json'):(H/name).write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
review=H/'REVIEW.md'; old=review.read_text(encoding='utf-8'); marker='Package build and runtime verification pending.'
assert marker in old
review.write_text(old[:old.index(marker)]+f'''The native package build completed with exit0 and0 cook errors. Five warnings were retained: unavailable HMD usage in this flat build, the MCP license notice and three slow-cache reads. All direct world/selected graph dependencies were found in the cook and IoStore response. The complete source, cook, staging and archive inventory passed again after runtime review.

The packaged process exited normally. All four original1600x900 views (frame20, inside, down, home_water) were opened; exact findings are in runtime-visual-review.json. All2400 CSV rows and camera poses were checked. GPU medians: {timings}. These stationary monoD3D11 samples do not establish headset or90Hz performance. Normal player/aircraft/gangway startup and rival initialization passed; no new combat or played-flight claim.

Both launchers now select {package['archive']}. Previous archive51 payload files, historical source, all prior/current assets,19 unrelated files and31 external files were preserved. All{len(archive['files'])} raw evidence files were archived and individually rehashed. See preservation.json, launcher-selection.json and native-evidence-manifest.json.

Remaining work: separate water-reflection boundary and beach appearance, user visual review, played arrival/taxi/berthing/escape and stereo performance. The broad NI-AAA goal remains active. All native owners are closed; no task is running in the background.
''',encoding='utf-8')
print(json.dumps(record))
