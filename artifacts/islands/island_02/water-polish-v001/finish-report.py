"""Describe only the verified saved/package result and preserve the next work queue."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-water-polish';run=R/'gates/journey-package/runtime-water-polish-review-1';build=R/'gates/journey-package/build-new-island-water-polish-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED';assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(A/'preservation.json')['result']=='PROTECTED_SCOPE_VERIFIED'
metrics=read(run/'metrics.json');prior=read(R/'gates/journey-package/runtime-cove-reflection-review-1/metrics.json');old={v['view']['name']:v for v in prior['views']};rows=[];deltas=[]
for v in metrics['views']:
 name=v['view']['name'];g=v['statistics']['GPUTime'];delta=g['median']-old[name]['statistics']['GPUTime']['median'];deltas.append(dict(view=name,gpu_delta_ms=delta));rows.append(f"| {name.replace('_',' ')} | {g['median']:.4f} ms | {g['p95']:.4f} ms | {delta:+.4f} ms |")
(A/'packaged-comparison.json').write_text(json.dumps(dict(result='MATCHED_POSE_DESKTOP_COMPARISON',prior_run=prior['run'],current_run=metrics['run'],deltas=deltas,scope='Separate runs at verified poses/resolution. Animated water phase differs. No statistical speedup/equivalence or VR acceptance.'),indent=2)+'\n')
receipt=hashlib.sha256((build/'package.json').read_bytes()).hexdigest();table='\n'.join(rows)
report=f'''# Softer lagoon water in the wooded cove

2026-09-19. Current art review build: **new-island-water-polish-1**. Both existing local
PSVR2 launchers select this verified archive; previous builds remain intact. NI-AAA is
ACTIVE, classification PROGRESS. The accepted cliffs, fuller wooded rim, detailed beach,
small camp and floating barrel jetty are retained. This pass changes one water binding.

![Current lagoon from the beach](packaged-beach_to_water.png)

![Current wooded island](packaged-whole_island.png)

![Beach and camp](packaged-camp_arrival.png)

More actual packaged views: [overhead](packaged-lagoon_overhead.png),
[offshore](packaged-offshore_approach.png), [arch](packaged-arch_passage.png),
[inner wall](packaged-inner_wall.png), [canopy](packaged-canopy_detail.png).

The lagoon has a softer turquoise/teal response across the sun/shadow boundary and less
regular ripples. Compare the [previous packaged beach](../2026-09-19-playable-delivery/reflection-beach_to_water.png)
or the matched native [baseline](baseline-beach.png), [light-only](light-beach.png) and
[retained ripples](ripples-beach.png). The water-only diffuse/scatter change is local to
the destination. The new footprint-filtered advected normal detail uses no new textures.
The shader's original expression is retained outside the destination mask. Physical
water height, refraction/depth/foam, reflection flags and all instance parameters remain exact.
The warm [home baseline](warm-baseline-home.png) and [home candidate](warm-retained-home.png)
were reviewed with textures loaded. The initial unstreamed home image is retained only
as attempt history. No home-world change was needed.

[Actual moving water review](saved-motion.webp) contains44 native editor-camera frames,
losslessly encoded at their captured timings with no interpolation. This was captured
before save; the saved and fresh-reopened world is exactly the same reviewed candidate.
It is sparse monoscopic art evidence, not a played taxi, full-frame-rate aliasing test or
headset recording. [Frame/timing proof](motion-export.json) records decoded-pixel checks.
The earlier high-resolution method stalled and produced only2 frames; it is not used as
successful motion evidence. All callbacks, camera/settings and scene state were restored.

Fresh editor reopen verified all584 actors/components, both saved water versions and
their graphs, all parameters and reflection settings. Every accepted light/caustic,
beach scalar and canopy custom-data/LOD/velocity field matched. There are1,162 plants in
21 canopy groups. Only GEN_Sea's material slot differs from the previous production world.
No C++, Blueprint, controls, aircraft, collision or jetty physics changes. Explicit same-path
save preserved the reflection BuiltData hash; the prior map rollback is retained.

Four alternating600-frame editor beach captures measured GPU14.7651/14.7763/14.7702/14.7456ms.
Paired candidate deltas+0.0113/-0.0246ms show no material measured change in that workload.
The second run has native camera readback at each capture start/end; the first parser's
incorrect expectation of editor CSV View/Pos columns is retained as attempt history.
Editor system-resolution metadata is1920x1080, not proof of actual viewport render size.

The current packaged diagnostic run exited zero. Eight camera pairs and eight complete
600-frame CSVs verify native poses and1600x900 resolution. Only DebugCameraController's
spectator moved. Normal initial startup verified one explorer, one independent aircraft
and boarding ramp state0. This is startup/render evidence, not normal-control arrival.

| Packaged view,600 frames each | Median GPU | GPU p95 | Change from reflections-1 |
|---|---:|---:|---:|
{table}

Monoscopic D3D11/SM5 on RTX3070. Separate-run differences are not a statistical speedup,
equivalence, native90Hz or stereo acceptance. Editor and packaged timings use different
workloads and must not be compared as a speedup. Full source/cook/IoStore/stage/archive
verification passed after runtime review. Package receipt SHA256:`{receipt}`.

Current native map SHA256:`349adbd489f377358d7f6e8b499e6d2ec996080ceb68f69cb67d53f54cfc6677`.
BuiltData remains`148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
[Manifest](saved-manifest.json), [packaged metrics](packaged-metrics.json),
[cook dependencies](island-cook-verification.json), [archive recheck](package-reverified.json),
[startup](packaged-startup-contract.json), [preservation](preservation.json),
[launcher selection](launcher-selection.json) and [raw native evidence](native-build-runtime-evidence.zip)
retain the checks. evidence-manifest.json verifies every retained ZIP entry and copied file.
261 protected files and all seven unrelated edits remain byte-exact. Only two authorized
local launcher package paths changed. Build-generated log edits were restored from the
inspected pre-build copies. No engine/game/Blender owner or MCP listener remains.

The editor's existing CustomDepthWorldUnits debug shader produced a D3D11 fallback warning;
new water-parent compile errors were empty and the independent package checks passed.
Do not claim the editor log or every engine shader was error-free. The raw fresh-reopen
receipt inherited SAVE's pid/mode, but records the actual fresh_pid; the clarified manifest
and corrected helper distinguish save and fresh-session metadata.

Remaining work: WP-01 flat distant water/arch reflection and sea-to-lagoon transition;
WP-02 the steep faceted shoreline lip and natural wet-shore/underwater detail;
WP-03 canopy leaf-card appearance and measured basepass/shadow cost; INT-03 close barrel
facets. Review the complete normal flight/offshore landing/arch taxi/jetty arrival and
obtain user visual feedback. This working revision does not complete the AAA goal.
'''
(A/'README.md').write_text(report,encoding='utf-8')
f=H/'AUTHORING.md';text=f.read_text();text+='''
Current playable delivery: new-island-water-polish-1. The current packaged eight-view
run and normal startup passed; complete source/cook/stage/archive recheck passed after
runtime exit. verify-cook.py includes the retained water parent and unchanged BuiltData.
Both existing PSVR2 launcher selectors changed only packaged_build, with exact prior
bytes in launcher-selection.json. The preceding reflections-1 archive remains intact.
retain-evidence.py preserves native attempts, both editors, ABAB CSVs, packaged views,
build receipts and raw logs with byte verification. See the linked audit for current
metrics and open defects. No flight/taxi/headset or final user approval is claimed.
''';f.write_text(text)
f=R/'docs/goals/GAME-STATE.md';text=f.read_text();a=text.index('**Live AAA-09 water review');b=text.index('**Current AAA-08 playable delivery',a)
gpu=[v['statistics']['GPUTime']['median'] for v in metrics['views']]
block=f'''**Current AAA-09 / WaterPolish02 — from verified36688116.** NI-AAA ACTIVE; PROGRESS.
[Current water and packaged review](../audits/new-island/2026-09-19-water-polish/README.md).
Resume canonical map`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`,584 actors/1,162 plants.
WaterPolish02 reduces the harsh water-colour shadow boundary and regular ripple bands;
one GEN_Sea material binding changed. All other actors/components and accepted
light/caustic/beach/HISM custom-data/LOD/velocity settings are exact. Physical water,
depth/refraction/foam, home, controls, cliffs and jetty behaviour are preserved.
No C++/Blueprint/Blender geometry changes. Current source remains cove-integration-v001/DriftwoodCove_CoveIntegration.blend.

Native authority: water-polish-v001/saved-manifest.json. Map SHA
349adbd489f377358d7f6e8b499e6d2ec996080ceb68f69cb67d53f54cfc6677;
BuiltData unchanged148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Same-path save, fresh editor25032 reopen and complete surface readback passed.
Before-map rollback JourneyBeforeWaterPolish.umap.rollback, SHA bd49d0d8... .
Four new versioned material assets saved/compiled; original parents remain intact.
Read water-polish-v001/AUTHORING.md for exact graph, native save and failure history.

Current verified archive and BOTH existing PSVR2 launcher selections:
**D:/SeaplaneVR-Builds/new-island-water-polish-1/archive/Windows**.
Package SHA`{receipt}`. Native build exit0; complete current source/cook/IoStore/stage/archive
verification repeated after runtime review. runtime-water-polish-review-1: eight paired
native camera views/eight600-frame CSVs, verified poses/resolution, native exit0 and
normal startup contract PASS. Monoscopic1600x900 D3D11/SM5 RTX3070 median GPU range
{min(gpu):.4f}–{max(gpu):.4f}ms; see audit for all values. No flown route/stereo/90Hz claim.
Prior reflections-1/integrated-1/lagoon-ripples1-1 archives retained. Selector prior bytes
and dry-runs retained; only packaged_build changed in both local configs.

Six candidate views, warm home pair and44 actual moving-editor frames reviewed. Motion
lossless pixel/timing proof retained; sparse monoscopic art review, not interactive taxi.
Initial high-resolution motion stalled at2 frames; lightweight capture corrected it.
Four alternating600-frame editor captures: baseline14.765/14.770ms, candidate14.776/14.746ms.
Paired+0.011/-0.025ms changes are not a speedup/equivalence or stereo acceptance.
First parser wrongly expected editor View/Pos CSV fields; second run adds native camera
readback at each start/end. Do not repeat that failed assumption. Existing engine debug
CustomDepthWorldUnits compiler warning retained; new water materials compiled with[]errors.
OPEN_SAVED's raw output inherited SAVE pid/mode, but fresh_pid25032 and subsequent native
surfaces receipt prove the actual fresh session. Manifest clarified; helper corrected.

All editors/build/game owners closed; no active callbacks or8000/9876 listeners.
Controls aaa09-water-polish-native-1/reopen-1/package-1; native evidence aaa09-water1-*.
261 protected files and seven unrelated tracked edits exact; two authorized local
launcher selectors changed. Raw evidence and hashes retained in the current audit ZIP.

**Exact next action:** review the current packaged result with the user, then address
WP-01 flat distant arch reflection/sea-to-lagoon transition and WP-02 the faceted shore lip and wet-shore/
underwater detail. Preserve accepted cliff geometry AND material. WP-03 leaf-card
appearance/basepass-shadow cost and INT-03 barrel facets remain. Measure affected costs
before lowering tree density or global quality. Then demonstrate normal flight, offshore
landing, arch taxi and close jetty arrival. The former v35 observer failed foreground
state; do not repeat unchanged offscreen and claim interactive proof. Do not restart
completed tree replacement/root work, reflection build or water-shadow isolation.
Read-only ownership: shoreline is beach slots1/3 of the shared CliffTopology11 mesh,\nIsland02_Continuous69_Diagnostic. Inspect source topology before changing it; preserve\naccepted cliff vertices/material0, grounding and route collision. Do not replace the\nwhole cliff to repair the beach.\nThe full NI-AAA goal and final user visual/stereo/played-route acceptance remain open.

'''
text=text[:a]+block+text[b:];text=text.replace('**Current AAA-08 playable delivery','**Parent AAA-08 playable delivery',1).replace('**Current native authority:** playable-delivery','**Parent native authority:** playable-delivery',1).replace('**Current verified archive and both existing PSVR2 launcher selections:**','**Previous verified archive and former launcher selections:**',1)
a=text.index('**Exact next action:** continue the saved current scene');b=text.index('**Latest committed AAA-07 checkpoint',a);text=text[:a]+'The former water-trial queue was progressed by AAA-09 above. Follow its exact next action.\n\n'+text[b:];f.write_text(text,encoding='utf-8')
f=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=f.read_text();a=text.index('584-actor scene is now');b=text.index('Follow AAA-01..AAA-08',a)
text=text[:a]+'''584-actor scene is the production Journey map. Current saved WaterPolish02 changes only
one water binding: softer teal shading and less regular ripples. Both existing PSVR2
launchers select new-island-water-polish-1 after fresh editor/native surface checks,
verified build/cook/archive, eight packaged views/600-frame CSVs and normal startup.
Prior archives remain intact. Current water-polish-v001/saved-manifest.json owns the map
and unchanged BuiltData hashes. Reflection repair, tree replacement/root integration and
the local water trial are completed working passes; do not restart them.44 actual native
moving-camera frames and a warm home comparison are retained. Read water-polish-v001/
AUTHORING.md and the single live GAME-STATE for receipts, failure history and limitations.

Next review the current packaged visuals with the user. Address WP-01 flat arch/distant
water reflection and sea-to-lagoon transition, WP-02 the steep faceted shore lip and wet-shore/underwater detail, WP-03
leaf-card appearance and measured basepass/shadow cost, and INT-03 close barrel facets.
Preserve accepted cliff geometry AND material, home and every gameplay actor. Then
demonstrate the normal flight, offshore landing, arch taxi and jetty arrival. Sparse
editor motion and diagnostic packaged cameras are not played-route or stereo acceptance.
No final AAA approval has been given. Do not repeat the foreground-failed v35 shore
observer unchanged offscreen or lower global quality/tree density without measurement.

'''+text[b:];f.write_text(text,encoding='utf-8')
print(json.dumps(dict(result='VERIFIED_PROGRESS_REPORT_WRITTEN',package_sha256=receipt,gpu_range_ms=[min(gpu),max(gpu)])))
