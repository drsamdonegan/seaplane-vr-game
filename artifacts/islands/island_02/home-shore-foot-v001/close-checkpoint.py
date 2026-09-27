"""Run after actual packaged review, launcher selection and closed delivery audit."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
b=read(R/'gates/journey-package/build-home-shore-beauty-1/build-process.json');assert b['result']=='PASS' and b['native_exit_code']==0
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');runtime=read(R/'gates/journey-package/runtime-aaa206-scenery-1/result.json');assert runtime['exit_code']==0
note=f'''**AAA206 DELIVERED — home shoreline, fuller planting and current water reflection.**
Previous turn PROGRESS:8d55a97d16c1b04d851bd374c2740daa3accb0e8.
H206=artifacts/islands/island_02/home-shore-foot-v001 (D-backed).
Combined delivery includes H205: all470home grass placements reuse the compact
island's fuller tufts/soft material. H206 corrects the straight Rear03 waterline
lip with irregular low shelf relief; original upper above2.5m/deep below-3m and
1542boundary edges retained. Initial thin-facet folds rejected and locally limited.
734234source triangles; five native levels734234/293693/110135/36712/11014.
276nearby dressing heights adjusted for support; XY/rotation/scale retained.
652static contact rays PASS max0.000565cm; no flight tests or aircraft inputs.
Home water now reflects the current fine limestone and woodland, captured into
a1024cube. New material compiles without errors. Five new native assets saved.
Map saved/reopened exact677actors: three mesh bindings,276root heights and one
water material binding; all other world fields exact, with H205 already baseline.
Map SHA {s['map_sha256']}.
Blender source saved/reopened; SHA {s['source_blends']['HomeShoreFoot.blend']}.
Clay pair, native before/candidate/water, two persisted and SIX actual packaged
views reviewed. The shelf is less uniform; angular notch/dark underface and broad
home cliff joins/upper smooth forms remain. See visual-review.json and NEXT-ART.md.
Build home-shore-beauty-1 PASS, native exit0/full archive integrity finalized.
Runtime runtime-aaa206-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {d['archive']}.
Package SHA {d['package_sha256']};
selector SHA {d['selectors'][0]['sha256']}.
Blender24124, Unreal18624, build and game owners CLOSED. Dispatcher restored,
OWNER=None;19unrelated files and17reused/old asset bytes exact. closure-audit PASS.
NI-AAA remains ACTIVE/incomplete; no fullAAA, motion or performance approval.
NEXT ART: coherent home cliff joins/upper forms. Freshly inspect render/backing
components at smooth bands seen in persisted-home_water.png against reference
photo-2.jpg; integrate natural limestone across those real joins. Retain completed
fine walls, natural shelf, fuller planting, far woodland and compact island.
Packaged beach view also reveals pebbles over the home timber apron. Inspect
built-surface footprints and remove inappropriate dressing in the next art pass.
Do not repeat this completed source/import/package work or resume flight testing.

**AAA205 DELIVERED WITH H206 — fuller home shore planting.**
H205=artifacts/islands/island_02/home-shore-planting-v001 (D-backed).
Five home groups now use BeachTufts_V2Trial A–E and GrassCoverage_V1Trial/
M_BeachGrassSoft01.470poses, cull range and collision retained in H205; required
surface-height corrections belong to H206. Settled beach/west images reviewed.
Initial opaque shrub leaves were texture warmup; settled cutouts resolve correctly.
Editor5576 closed, dispatcher restored, unrelated files exact. H205's standalone
map receipt is historical; H206 owns the combined saved map/build and closure.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA206 SAVED');end=text.index('**AAA204 DELIVERED',start);p.write_text(text[:start]+note+text[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text(encoding='utf-8').replace('Package\nhome-shore-beauty-1 is underway; GAME-STATE owns its live delivery status.','Six packaged views reviewed and both launchers now select home-shore-beauty-1.\nAll native/build/game owners closed; closure-audit passes. GAME-STATE owns delivery.');p.write_text(text,encoding='utf-8')
p=H/'REVIEW.md';text=p.read_text().replace('Packaged scenery review pending.','Six actual packaged scenery views were reviewed; build/full archive integrity pass. Both launchers select home-shore-beauty-1. All native owners closed;19unrelated files and17original/reused assets remain exact.');p.write_text(text)
(H/'checkpoint.txt').write_text(note.rstrip()+'\n')
print('Combined art delivery and next visual priority saved to GAME-STATE.')
