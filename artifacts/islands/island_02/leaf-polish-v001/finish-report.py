"""Finalize durable NI-AAA delivery state only after the retained receipts pass."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-leaf-polish';C=R/'gates/mcp/aaa14-leaf-polish-package-2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');preserved=read(A/'preservation.json');evidence=read(A/'evidence-manifest.json');selection=read(H/'launcher-selection.json');run=R/'gates/journey-package/runtime-leaf-polish-review-1';metrics=read(run/'metrics.json')
assert saved['result']=='LEAF_POLISH1_FRESH_EDITOR_VERIFIED' and preserved['result']=='PROTECTED_SCOPE_VERIFIED'
assert package['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED' and evidence['result']=='LEAF_POLISH1_EVIDENCE_VERIFIED'
assert selection['result']=='CURRENT_REVIEW_BUILD_SELECTED' and metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
assert read(run/'startup-contract.json')['result']=='PASS' and read(H/'island-cook-verification.json')['result']=='CURRENT_COVE_COOK_DEPENDENCIES_PASS'
assert read(C/'owners-final.json')['owners']==[] and read(C/'owners-final.json')['listeners']==[]
proof=dict(result='LEAF_POLISH1_DELIVERED_FOR_REVIEW',map_sha256=saved['map_sha256'],source_sha256=saved['source_sha256'],built_data_sha256=saved['built_data_sha256'],package=package,selectors=selection['selectors'],preservation=preserved,evidence_archive_sha256=evidence['archive']['sha256'],metrics_sha256=sha(run/'metrics.json'),actors=584,plants=1162,whole_goal_accepted=False)
(A/'delivery.json').write_text(json.dumps(proof,indent=2)+'\n')
p=R/'docs/goals/GAME-STATE.md';text=p.read_text();start=text.index('**Current AAA-14');end=text.index('**Previous AAA-13',start)
text=text[:start]+'''**Current AAA-14 / LeafPolish01, from verifiedd0ca32f0.**
NI-AAA ACTIVE; PROGRESS. [Current foliage/package review](../audits/new-island/2026-09-19-leaf-polish/README.md).
Three island-specific texture copies preserve leaf mip coverage at .6665; ten copied
material graphs change only texture references, no added samples/nodes.38leafbindings
across21groups/all1,162plants updated. The .333 control thinned small plants and is rejected.
Fuller shrub/crown coverage is retained; leaf-card lighting/noise and LOD cost remain open.
Original foliage assets match HEAD. All tree meshes/placement/root/custom-data/LOD/shadows,
accepted cliff geometry/material, ShoreFinish beach, water/atlas, lighting, jetty/home/
controls preserved. Native584-actor comparison permits only the38leafbindings.

Source remains shore-finish-v001/DriftwoodCove_ShoreFinish01.blend SHA90f27c6c....
Mapbc3fa4f3cbf23c18de33a6372148931d16045e70f0880231c2f8e5dde6897cad saved25460,
verified after fresh reopen17916 with all extra fields and13newpackages.
BuiltData148e438f... exact. Read leaf-polish-v001/AUTHORING.md and saved-manifest.json.
Both launchers now select **D:/SeaplaneVR-Builds/new-island-leaf-polish-2/archive/Windows**.
Package receipt SHA2cd3a2997cef8f14f0f1bbb517635e2cfb27f68bb180882dd0e6a74a1ce48011;
full source/cook/archive reverified. Build exit0,247.34sec; four packaged camera pairs/
600-frame CSVs and normal startup contract pass. GPU medianscanopy11.2404/overhead11.3245/
beach11.3285/shore6.6826ms. Mono1600x900D3D11SM5RTX3070 only; no flight/taxi/stereo90Hz pass.
Shore diagnostic FrameTimep9533.609/max277.6231ms remains a pacing limitation.
Four600-frame native-editor ABAB runs show pairedGPUdelta-.00475/+.03720ms, same822draws;
21.72–21.84ms editor total is not a native90Hz pass. Two40-frame native camera sequences
retained at captured timings, lossless pixel/duration verification; sampled motion review.

Initial prepare API error recovered before scene edits. High-resolution motion hit50s
watchdog and restored scene; lightweight nativeCaptureViewport runs succeeded. Queued
fresh screenshot was lost on close; fresh verification passed, no screenshot claimed.
Build1 preflight refused an exiting editor before launching a child; build2 succeeded.
Transient generated-log lock cleared on bounded retry.280protectedfiles/sevenunrelated
edits exact; onlymap/twoselectors authorized. Previous ShoreFinish source/map/archive kept.
All editor/build/game owners and8000/9876listeners closed. Controlsaaa14-leaf-polish-
native-1/reopen-1/package-1/package-2. Raw executed helpers, controls, native frames,
package/runtime/CSV evidence retained and hash-verified. No final user visual approval.

'''+text[end:]
text=text.replace('**Exact next action:** finish the AAA-14 delivery receipts if still pending above, then\nadvance WP-03 canopy shading/LOD cost.','**Exact next action:** advance WP-03 canopy shading/LOD cost.')
p.write_text(text)
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text().replace('Current package/delivery status is\nin GAME-STATE; prior ShoreFinish archive remains.','Both launchers select new-island-leaf-polish-2 after full source/cook/archive,\nfour packaged views/CSVs and normal startup verification; prior ShoreFinish archive remains.');p.write_text(text)
p=A/'README.md';text=p.read_text().replace('Its source/cook/archive\nand launcher-delivery receipts are linked by `delivery.json` when final verification completes.','Its source/cook/archive\nand both launcher selections are verified in `delivery.json`. Both launchers select this build.');p.write_text(text)
print(json.dumps(dict(result=proof['result'],archive=package['archive'],goal='ACTIVE',actors=584,plants=1162)))
