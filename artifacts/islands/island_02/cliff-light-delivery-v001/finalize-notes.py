"""Persist delivery only after launcher selection and verification have completed."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'preservation.json')['selected_new_package']
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
saved=read(H/'production-manifest.json');assert not saved['package_pending']
assert read(H/'packaged-motion-verified.json')['native_exit_code_verified']
state='''**AAA179 — flowing cliff light delivered in the current playable build.**
H179=artifacts/islands/island_02/cliff-light-delivery-v001; parent07d81b58. PROGRESS.
Production map266e4c7bcd4e0db111fcf39ed2856c4f55d5e8196ff00d480475eb76b12c335b
binds reviewed Coverage01 to terrain slot0; graph4970b7c7. Exact625actor world diff:
only slot0 material/override changed. Geometry/collision, other materials, water,
1757plants, beach, jetty, home and controls unchanged. BuiltData148e438f exact.
33selected packages; source remains H168ArchContinuity01, sha9d67657d.
Editors4180/19172 saved/reopened exact scene and exited normally. Fresh cliff image
reviewed. New build new-island-cliff-coverage-1: nativeexit0,351.75s,0errors/6warnings,
659required cook dependencies, full source/cook/archive hashes reverified after runtime.
Package receipt a1fad7232c5a5f991dd9000574301a1147d3fbb11c063077b518be83a1c799fd.
Both launcher configs now select D:/SeaplaneVR-Builds/new-island-cliff-coverage-1/archive/Windows.
Previous shallow-blend-1 archive51files preserved. Rollback: H179/JourneyBeforeCliffCoverage.umap.rollback
(oldmap e7c640e1), old cliff binding and launcher settings in baseline/launcher-selection.
Runtime952exit0: west/arch/beach/home_water native1600x900 stills all opened;
2400CSVrows exact requested camera poses; startup/gangway/rival contracts pass.
Runtime17856exit0:420explicit named native SHOT frames with420distinct actual poses
in exact450CSVsequence. Fourteen seconds at fixed30fps; no invented/interpolated imagery.
All420lossless-master frames decoded pixel-exact. Preview packaged-motion-review.mp4
sha2ca4e78f, queued to open. Two full native frames and15contact-sheet samples opened;
this is sampled visual review, not user approval or input-driven flight/stereo.
H179/native-evidence.zip retains487native/build/runtime files with each member rehashed.
69pins,19unrelatedtracked/31externalfiles, selected old/new assets and old payload exact.
All native owners closed. H179/REVIEW.md,STATE.json,continuation.json own details.
Pacing: westGPUmedian9.0926ms,arch10.4115,beach6.913,home12.63055 at1600x900 mono.
Beach noninitial row384Frame111.2237ms,rows386/387GPU94.9965ms retained/unattributed.
Earlier H173/H176/H178 outliers remain open; typical shader-cost ABBA evidence inH178
is comparable, not stereo/90Hz acceptance. NI-SKY-STREAK-01 still visible above arch.
NEXT prioritize user review of this delivered light. Continue remaining NI-AAA art from
current33package manifest: deeper beach-bank silhouette NI-SHORE-01 remains open;
inspect current source and references before a bounded shore change. Preserve accepted
cliffs/light; do not restart closed wet/cavity/AO/fairing/foam or caustic-coverage sweeps.
Full NI-AAA ACTIVE: final user visual acceptance, played arrival/taxi/berth/escape,
stereo and resolved pacing remain open. Do not manufacture technical or visual approval.
'''
review='''# AAA179 — delivered flowing cliff caustics

The current playable Journey build includes the reviewed Coverage01 cliff material.
The moving light forms separated, softly fading patches near the lagoon waterline,
with readable dark stone between them. This is an authored animated caustic shader,
not a claim of physically traced reflected sunlight.

Only the terrain's cliff material slot changed. The full saved-world comparison retained
all625 actors and every other material/geometry/collision field. The production source,
arch, shortened barrel jetty, outer rocks, trees, beach and controls remain intact.
The new material's pattern speed, scale, intensity and texture bindings match the
qualified H178 candidate; this stage integrates and packages it without further tuning.

## Evidence and limits

- Two editor sessions explicitly saved/reopened the production scene, inspected its
  exact bindings and closed normally. The fresh screenshot was visually inspected.
- BuildCookRun completed in351.75s with exit0, zeroerrors and six recorded warnings.
 659 direct dependencies and complete source/cook/archive inventories were verified.
- Four native1600x900 packaged views were opened. All2400stationary CSV poses match.
  Initial player, aircraft, ramp and rival contracts passed; this is not a played flight.
- The14second preview contains420 consecutive native screenshots at fixed30fps.
  The camera's420distinct poses occupy exact adjacent rows in a450row CSV. Explicit
  screenshot names avoid inference from asynchronous log frame numbers. Exit0 observed.
- All420 lossless-master frames decoded pixel-exact against the original PNGs.
  Visual inspection covered full frames0/200 and15contact-sheet samples. The preview
  was queued to open; user playback/approval has not been assumed.
- Typical stationary GPU medians were9.09/10.41/6.91/12.63ms west/arch/beach/home.
  A beach frame spike111.2237ms and subsequent GPU94.9965ms outliers remain unattributed.
  Earlier pacing issues remain open. These monoscopic figures do not establish VR90Hz.

Both launchers select the verified new archive. Previous archive, rollback map, exact
asset bindings and previous launcher settings are retained. All unrelated combat/source
changes were preserved and remain outside this commit. No C++ was changed in this stage.

The broad NI-AAA goal remains active. Outstanding work includes the deeper shoreline
bank silhouette, the already tracked sky streak, final environment review, real played
arrival/taxi/berth/escape and headset/performance acceptance. This delivery completes
the requested reflected-light integration; it does not declare the whole island final.
'''
(H/'REVIEW.md').write_text(review,encoding='utf-8')
(H/'STATE.json').write_text(json.dumps(dict(stage='AAA179',result='CLIFF_CAUSTIC_DELIVERY_COMPLETE',whole_goal_accepted=False,production_manifest='production-manifest.json',package=saved['package'],package_sha256=saved['package_sha256'],owners='all native owners closed',preview='packaged-motion-review.mp4',next='User review of delivered light; remaining NI-AAA shore bank, pacing and playable/headset acceptance.'),indent=2)+'\n',encoding='utf-8')
(H/'continuation.json').write_text(json.dumps(dict(read_first=['CLAUDE.md','docs/goals/NEW-ISLAND-AAA-GOAL.md','docs/goals/GAME-STATE.md','artifacts/islands/island_02/cliff-light-delivery-v001/REVIEW.md'],current_source=saved['source'],active_goal='NI-AAA',cliff_light='delivered; preserve unless user requests adjustment',next_bounded_art='Inspect deeper shoreline-bank silhouette NI-SHORE-01 from current source and reference views.',do_not_restart=['closed cliff/foam/fairing experiments','caustic coverage tuning without new evidence'],open_acceptance=['user visual review','played arrival/taxi/berth/escape','stereo','unattributed frame-pacing outliers']),indent=2)+'\n',encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA179 WIP');z=s.index('**AAA164',a);s=s[:a]+state+'\n\n'+s[z:];s=s.replace('**NI-AAA priority: flowing cliff light delivered; softer coverage reviewed for integration.**','**NI-AAA priority: flowing cliff light delivered; user review and remaining environment work.**');p.write_bytes(s.replace('\r\n','\n').replace('\n','\r\n').encode())
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s='# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+state;p.write_bytes(s.replace('\n','\r\n').encode())
print('Current delivery and continuation persisted.')
