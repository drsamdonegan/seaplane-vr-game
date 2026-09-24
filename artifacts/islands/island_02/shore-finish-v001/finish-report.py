"""Publish the verified current shoreline delivery and resumable next action."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-shore-finish';run=R/'gates/journey-package/runtime-shore-finish-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
m=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');metrics=read(run/'metrics.json');archive=read(A/'evidence-manifest.json');preserve=read(A/'preservation.json');select=read(H/'launcher-selection.json')
assert m['result']=='SHORE_FINISH1_FRESH_EDITOR_REOPEN_VERIFIED' and preserve['result']=='PROTECTED_SCOPE_VERIFIED'
assert preserve['authorized_launcher_selectors']==2 and archive['result']=='ALL_RETAINED_EVIDENCE_BYTES_VERIFIED'
timings='; '.join(x['view']['name']+' '+format(x['statistics']['GPUTime']['median'],'.2f')+' ms' for x in metrics['views'])
text=f'''# Shoreline finish — 2026-09-19

NI-AAA ACTIVE. This is an environment-art improvement, not final AAA acceptance.

Two rock-material faces in the beach caused the isolated pale triangles. They are now
sand, with all mesh positions, normals, UVs and topology preserved. Their combined
area is 0.061681 m². All 6,447 other source objects are unchanged. The native mesh
comparison covers every triangle and confirms the corresponding two material transfers.

The retained MI_ShoreFinish03 adds a restrained damp fringe and keeps fine sand on
the beach slope, removing the scalloped dark material band. The original cliff
materials, trees, water-depth atlas, lighting, camp, jetty and controls are preserved.
Normal/flat/cavity tests are retained as diagnostics; none is selected in the map.

![Packaged camp and beach](packaged-camp_arrival.png)
![Packaged shoreline detail](packaged-shore_detail.png)

Source: shore-finish-v001/DriftwoodCove_ShoreFinish01.blend,
SHA `{m['source_sha256']}`. Current map SHA `{m['map_sha256']}`.
Saved by native PID15116, reopened in PID4508: all584 actors plus lighting and
canopy extras verified. Seven static route sweeps clear; six patch rays have identical
hit positions. BuiltData and all previously protected art remain unchanged.

Both PSVR2 launchers select `{package['archive']}`. Build/runtime exit0, five paired
camera captures and five600-frame CSVs verified. Complete source/cook/stage/archive
verification passed after runtime. Package receipt SHA `{package['package_sha256']}`.
GPU medians: {timings}. Measurements are 1600×900 monoscopic D3D11/SM5 RTX3070;
diagnostic commands/logging affect timing. They do not establish native90Hz VR performance.
Shore-detail frame pacing remains irregular (p95 33.95 ms, maximum161.03 ms);
retain the complete CSV and do not infer smooth play from GPU medians.
Normal initial explorer/aircraft/ramp state passed; no played flight/taxi/stereo claim.

{preserve['unchanged_protected_files']} protected files and seven unrelated edits are exact;
the map and two launcher selections are the authorized changes. The prior package,
source and map rollback remain. The evidence ZIP contains {len(archive['entries'])}
entries ({archive['bytes']:,} bytes), and every retained byte was hash-verified.

Next: refine distant water/arch reflection and foliage appearance/cost while retaining
this shore, accepted cliffs and routes. Close barrel facets and final reference-match,
played arrival and headset review remain open. See GAME-STATE and AUTHORING.md.

Attempt history: uniform-normal and uniform-sand tests isolated the two incorrectly
assigned faces; cavity suppression did not remove the dark band and was discarded.
The initial viewport tool call omitted two optional arguments and was rejected before
mutation; explicit null arguments worked. A local summary print rejected a numpy float;
the already-written diagnosis was intact. The fresh-reopen receipt's inherited mode
label is documented in AUTHORING.md; native result/PIDs/world checks prove the reopen.
'''
(A/'README.md').write_text(text,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**Live AAA-12');end=s.index('**Current AAA-11',start)
block=f'''**Current AAA-12 / ShoreFinish01 source + ShoreFinish03 material — from c5640a4b.**
NI-AAA ACTIVE; PROGRESS. [Current shore/package review](../audits/new-island/2026-09-19-shore-finish/README.md).
Two stray rock-material beach faces708149/708150 (0.061681m²) corrected to sand.
All source/native positions, normals, UVs/topology and6,447 other source objects exact.
The material's four wet-edge parameters and sand-slope blend remove the scalloped
shaded-sand band. Actual camp/detail/shore/wide and fresh-reopen views inspected.
Diagnostic flat/normal/cavity materials NOT selected. Accepted cliff material/geometry,
all1,162 plants, lighting, water/atlas, camp, jetty motion and controls preserved.

Source shore-finish-v001/DriftwoodCove_ShoreFinish01.blend SHA
{m['source_sha256']}. Read AUTHORING.md and saved-manifest.json.
Native mesh SM_Island02_ShoreFinish01, MI_ShoreFinish03/M_ShoreFinish03 in ShoreFinish_V1Trial.
Map SHA{m['map_sha256']}; BuiltData148e438f... unchanged.
Saved PID15116/fresh PID4508 full584-actor/extras verification passed. Seven native
route sweeps clear; six patch contact positions exact. All authoring/build/game owners closed.
Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-finish-1/archive/Windows**.
Package receipt SHA{package['package_sha256']}; full source/cook/archive reverified
after five packaged camera pairs/600-frame CSVs and normal initial spawn/ramp proof.
GPU medians: {timings}. Mono1600x900 D3D11/SM5 RTX3070 only;
not played flight/taxi/stereo/native90Hz acceptance. Shore-detail frame p95 33.95 ms,
max161.03 ms remains a diagnostic pacing limitation. {preserve['unchanged_protected_files']} protected files and seven unrelated
edits exact; authorized map/two selectors changed. Prior sources/maps/builds retained.
Controls aaa12-shore-finish-native-1/source-1/native-2/reopen-1/package-1. Raw executed
helpers, diagnostics, native arrays, build/runtime evidence retained and byte-verified.

'''
s=s[:start]+block+s[end:];s=s.replace('**Current AAA-11 / BeachProfile02','**Parent AAA-11 / BeachProfile02')
start=s.index('**Exact next action:**');end=s.index('**Parent AAA-10',start)
s=s[:start]+'''**Exact next action:** advance WP-01 distant water/arch reflection and WP-03 foliage
appearance/cost from current ShoreFinish source/map/package. Preserve accepted cliffs,
the clean sand transition, water-depth atlas, plants/camp/jetty contacts and routes.
Do not repeat the resolved pale-triangle, scalloped-band, beach-normal or shelf studies.
Historical water-arch-v001 studied a different close arch boundary; its result does not
prove the cause of the current distant reflection. Inspect fresh current views first.
INT-03 close barrel facets and natural shore detail remain secondary. Then demonstrate
normal flight, offshore landing, arch taxi and jetty arrival in the current package;
no repeated offscreen v35 observer. Full NI-AAA and user/stereo acceptance remain open.

'''+s[end:];p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('584-actor scene is the production Journey map.');end=s.index('Follow AAA-01..AAA-08',start)
s=s[:start]+'''584-actor scene is the production Journey map. Current ShoreFinish01 source corrects two
stray rock-material beach faces without changing geometry or normals. ShoreFinish03
material refines wet sand and removes the scalloped beach-slope band. It retains the
BeachProfile02 submerged shelf/depth atlas, WaterPolish02 logic, all plants and accepted
cliffs. Read shore-finish-v001/AUTHORING.md and saved-manifest.json. Blender source:
DriftwoodCove_ShoreFinish01.blend. Both launchers select new-island-shore-finish-1
after fresh reopen, full source/cook/archive verification and five packaged camera
pairs/CSVs. Previous sources/builds remain. No final visual/headset/played approval.

Next develop WP-01 distant water/arch reflection and WP-03 foliage appearance/cost;
INT-03 close barrel facets remains. Preserve the current shore, atlas and contacts.
Do not repeat the resolved pale-triangle, scalloped-band, beach-normal or shelf studies.
The old water-arch-v001 close-boundary diagnostics do not establish the cause of the
current distant reflection. Inspect fresh views of the current world before editing.
Then demonstrate ordinary flight, offshore landing, arch taxi and jetty arrival.
Do not repeat the foreground-failed v35 observer unchanged offscreen. Keep NI-AAA active.

'''+s[end:];p.write_text(s,encoding='utf-8')
print('Verified shoreline delivery and next art action recorded; NI-AAA active.')
