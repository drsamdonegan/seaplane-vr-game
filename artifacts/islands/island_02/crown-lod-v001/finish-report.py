"""Write the durable continuation checkpoint only after verified playable delivery."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-crown-lod';C=R/'gates/mcp/aaa15-crown-lod-package-1';run=R/'gates/journey-package/runtime-crown-lod-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');preserved=read(A/'preservation.json');evidence=read(A/'evidence-manifest.json');selection=read(H/'launcher-selection.json');metrics=read(run/'metrics.json');owners=read(C/'owners-final.json')
assert saved['result']=='CROWN_LOD1_FRESH_EDITOR_VERIFIED' and preserved['result']=='CROWN_LOD1_PROTECTED_SCOPE_VERIFIED'
assert package['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED' and evidence['result']=='CROWN_LOD1_EVIDENCE_VERIFIED'
assert selection['result']=='CURRENT_REVIEW_BUILD_SELECTED' and metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
assert read(run/'startup-contract.json')['result']=='PASS' and read(H/'island-cook-verification.json')['result']=='CURRENT_COVE_COOK_DEPENDENCIES_PASS'
assert owners['owners']==[] and owners['listeners']==[] and read(H/'unrelated-preservation.json')['result']=='SEVEN_UNRELATED_EDITS_EXACT'
timings={x['view']['name']:x['statistics']['GPUTime']['median'] for x in metrics['views']};proof=dict(result='CROWN_LOD1_DELIVERED_FOR_REVIEW',saved=saved,package=package,selectors=selection['selectors'],preservation=preserved,evidence_archive_sha256=evidence['archive']['sha256'],runtime_gpu_medians_ms=timings,actors=584,plants=1162,whole_goal_accepted=False);(A/'delivery.json').write_text(json.dumps(proof,indent=2)+'\n')
checkpoint=f'''**Current AAA-15 / CrownLOD01, from verified4299b57f.**
NI-AAA ACTIVE; PROGRESS. [Current crown/package review](../audits/new-island/2026-09-19-crown-lod/README.md).
First31-tree Crown_A group now uses source-derived bough LODs10122/8347/8347 triangles
instead of130013/67088/29328, preserving its258676-triangle near mesh exactly.
Native near positions/normals/UV/material membership/collision arrays are byte-identical;
far source/FBX/native correspondence passes (zero position error,<.367deg normal error).
One group mesh binding plus one far-leaf material slot changed. All1,162plant placement
hashes/custom root data, existing materials/LOD scales/shadows, accepted cliffs,
ShoreFinish beach, water/atlas, lighting, jetty/home/controls remain exact.
Sourcecrown-lod-v001/DriftwoodCove_CrownLOD01.blend SHA70cb1024... augments unchanged
masterShoreFinish01 SHA90f27c6c.... NewmeshCrownLOD_V1Trial/SM_Island02_CrownLOD01
SHA60837e7b.... Read crown-lod-v001/AUTHORING.md and saved-manifest.json.
Map{saved['map_sha256']} savedPID14496,
fresh verified21984; BuiltData148e438f... exact. Native fresh image inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-crown-lod-1/archive/Windows**.
Package receipt SHA{package['package_sha256']};
source/cook/archive reverified. Three packaged camera pairs/600-frame CSVs and normal
startup contract pass. GPU mediansms: canopy{timings['canopy_detail']:.4f},
overhead{timings['lagoon_overhead']:.4f},whole{timings['whole_island']:.4f}.
Mono1600x900D3D11SM5RTX3070 only; not flight/taxi/stereo/native90Hz acceptance.
Four600-frame native-editor ABAB captures show pairedGPUdelta-.5213/-.6879ms,822draws.
Two40-frame native camera sequences retained at captured timings with exact lossless
pixels/durations; sampled motion review. Leaf-card lighting/noise remains unresolved.

Initial restricted collector rejected unknown prototype before edits. Initial same-pose
HISM refresh changed only1.3e-15 numeric roundtrip; preview discarded. First profiling
cleanup failed on same-mesh returnFalse; corrected and preview discarded. Fresh14496
baseline verified exact; final binding rewrites no transforms. Second ABAB restored all
scene/camera/settings. Source inspection polygon label corrected; executed source kept.
{preserved['unchanged_protected_files']}protectedfiles/sevenunrelatededits exact; onlymap/twoselectors authorized.
Previous LeafPolish source/map/archive retained. All editor/build/game owners and8000/
9876listeners closed. Controlsaaa15-crown-lod-native-1/source-1/native-2/native-3/
reopen-1/package-1; raw source/native/perf/build/runtime evidence retained and hash-verified.
No final user visual approval. Original CrownPrototype and LeafPolish assets match parent.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text();start=text.index('**Current AAA-15');end=text.index('**Previous AAA-14',start);text=text[:start]+checkpoint+text[end:]
start=text.index('**Exact next action:**');end=text.index('**Parent AAA-10',start)
queue='''**Exact next action:** progress WP-01 water appearance from the retained CrownLOD/LeafPolish
world. Diagnose the unresolved flat arch band using actual rendered normal/depth fields
and a verified capture-contribution isolation before another parameter trial. AAA-13
already rejected broad ripples, variance roughness, no-refraction, black lit water,
capture exclusion/height/brightness and sun-specular controls; do not repeat them.
Then WP-03 leaf-card lighting/noise: compare the accepted near leaves with far bough
shading at matched close/aerial/moving views. The first31-tree geometry/cost outlier is
now resolved; do not redo its construction or remove trees. Preserve .6665 alpha coverage,
all root data and accepted near geometry; no oversized root bounds/global quality cuts.
Preserve approved cliffs, ShoreFinish sand, water-depth atlas, contacts and routes.
INT-03 close barrel facets and natural shore detail remain secondary. Then demonstrate
ordinary flight, offshore landing, arch taxi and jetty arrival in the current package.
Do not repeat the foreground-failed v35 observer unchanged offscreen. NI-AAA and final
user/stereo acceptance remain open. Do not repeat resolved pale-triangle, scalloped-band,
beach-normal, shelf or alpha-filtering studies.

''';text=text[:start]+queue+text[end:];p.write_text(text)
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text().replace('AAA-14 retains LeafPolish01','AAA-14 retained LeafPolish01').replace('saved-manifest.json. Current map\nbc3fa4f3','saved-manifest.json. Previous map\nbc3fa4f3').replace('Both launchers select new-island-leaf-polish-2','At that checkpoint both launchers selected new-island-leaf-polish-2');start=text.index('Next advance WP-03');end=text.index('Follow AAA-01',start);text=text[:start]+'''AAA-15 retains CrownLOD01 for the remaining31-tree Crown_A group. Near258676-triangle
geometry/render attributes are exact; far LODs10122/8347/8347 use the existing source-derived
bough method. All1,162placement hashes/root data and accepted world features are exact.
Read crown-lod-v001/AUTHORING.md and saved-manifest.json. Current map1b549b61...,
tree source70cb1024..., masterShoreFinish01 still90f27c6c..., BuiltData148e438f....
Save14496/fresh21984 verified. Both launchers select new-island-crown-lod-1 after full
source/cook/archive, three packaged views/CSVs and initial startup checks. Prior archive
retained. Editor ABAB paired GPU savings.5213/.6879ms; no headset90Hz/played acceptance.
Two40-frame native motion sequences retained. Preview refresh roundoff and first profiler
cleanup error were discarded; final exact transform hashes and second cleanup passed.

'''+queue.replace('**Exact next action:**','Next:')+text[end:];p.write_text(text)
readme=f'''# Distant trees with the close-up crown preserved

The last31-tree group now uses the same source-derived bough LOD approach as the
surrounding forest. Its close-up mesh remains exactly intact. This improves rendering
cost and keeps fuller branch clusters at distance. Foliage lighting/noise remains open.

![Current packaged canopy](packaged-canopy_detail.png)

The verified playable archive is `D:/SeaplaneVR-Builds/new-island-crown-lod-1/archive/Windows`.
Both launchers select it. The previous LeafPolish archive is preserved. Save/reopen,
complete source/cook/archive verification, three packaged camera pairs and normal
initial player/aircraft/ramp state passed. No played flight/taxi or stereo approval.

| View | GPU median, ms |
| --- | ---: |
| Canopy | {timings['canopy_detail']:.4f} |
| Overhead lagoon | {timings['lagoon_overhead']:.4f} |
| Whole island | {timings['whole_island']:.4f} |

These are600-frame monoscopic1600x900D3D11/SM5RTX3070 diagnostic measurements.
Matched editor ABAB captures saved.5213 and.6879ms, with822draws. They are not90Hz headset evidence.

[Before motion](crown-baseline-motion.webp) · [After motion](crown-candidate-motion.webp)

The animations preserve40native frames each and their captured timing (roughly3fps),
with pixel/duration verification. Motion review was sampled. Aerial and close stills
are included beside this document; no generated render is used as acceptance evidence.

LOD1/2/3 triangles fall from130013/67088/29328 to10122/8347/8347. LOD0's258676triangles,
render attributes, materials and collision are exact. All1,162placement hashes, roots,
accepted cliff/beach/water materials, lights, jetty and home environment remain unchanged.

`delivery.json`, `preservation.json`, `motion.json` and `evidence-manifest.json` bind the
saved source/map/assets, package, launchers, measurements and native-evidence.zip.
Recovery details and reproducible source/native entry points are in
[AUTHORING.md](../../../../artifacts/islands/island_02/crown-lod-v001/AUTHORING.md).
NI-AAA remains active. Next: diagnose the flat arch/water band, then foliage shading.
''';(A/'README.md').write_text(readme);print(json.dumps(dict(result=proof['result'],archive=package['archive'],goal='ACTIVE')))
