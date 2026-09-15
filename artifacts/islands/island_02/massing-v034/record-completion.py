"""Publish the retained baseline and next art action after a clean native close."""
from pathlib import Path
import json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
DATA=Path('D:/SeaplaneVR-Authoring/new-island');OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-shape-retained'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
r=read(HERE/'retention.json');assert r['result']=='V34_C25_SAVED_REOPENED'
assert read(DATA/'art-native/aaa02-shape-retain-audit-1/result.json')['result']=='V34_C25_RETENTION_AUDIT_PASS'
assert read(DATA/'native/aaa02-shape-retain-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
closed=read(ROOT/'gates/mcp/aaa02-shape-retention-native-1/closed-readback.json');assert not closed['owners'] and not closed['listeners']
assert len(read(HERE/'integration-review.json')['images'])==5 and len(read(HERE/'reopened-review.json')['images'])==2
(OUT/'README.md').write_text(f'''# Asymmetric lagoon, fuller canopy and matching depth retained

The qualified connected island shape and fuller approved trees are now the canonical
V34/c25 scene. All822 plant instances use the approved natural prototypes;703poses change
with the terrain/crown composition,119stay exact. The589 small trees have1.28x crown
width and1.12x height. All21 prototype meshes/materials remain exact.

## Saved baseline

- Terrain V34: `{r['source_sha256']}`.
- Complete840-object canopy source c25: `{r['canopy_source_sha256']}`.
- Saved/reopened map: `{r['map_sha256']}`.
- Matching water: `LagoonShapeDepth_V1`, atlas86786dc3..., graph544aceff....
- Previous V33/c24 source and map8d20a618... preserved as rollback.

Blender saved/reopened both sources exactly:18closed meshes,1,981,118triangles,
9269shared positions,822supported roots,15clear passage rays,9arch contacts,19depths,
and the unchanged shore hinge. Fourteen FBXs exported with canonical names and four
copied after exact source comparison. All18 optical inputs equal the qualified complete
ShapeV2 arrays, so the already reviewed atlas is carried byte for byte.

Native import saved22new packages. All14changed meshes match the qualified native
oriented positions,normals,UV0,tangents and handedness bit for bit. Apply changes only
18mesh paths/tags,703plant poses and the shared water binding. Normalizing these names
gives the exact previously reviewed combined scene. Native roots/bounds,96terrain
contacts,7routes,16jetty contacts,6shore material bindings and water verification pass.
All529home actors and1697home packages remain protected.

Five actual production views plus reopened aerial/wide views were inspected. Explicit
SAVE/reopen preserves the complete world and packages. AUDIT passes. Blender11712 and
Unreal3916 close normally, with no remaining owner/listener. No Blueprint/C++ changes.
The first native LIST encountered startup before the listener; LIST2 succeeded. There
were no asset-authoring or native integration failures in this retention pass.

Intentional crown overlap is documented in
[C25 decisions](../../../../artifacts/islands/island_02/canopy-v025/DECISIONS.md).
86pairs fall below the old scatter heuristic; this is reported, not called a spacing
pass. Original root and protected-prism criteria remain unchanged. Moving/cost review
and any visible close-cluster defects remain part of subsequent AAA work.

## Actual views

![Reopened island](reopened-aerial.png)
![Reopened lagoon](reopened-wide.png)
![Arch passage](arch.png)
![Waterline detail](flank.png)

## Remaining work and next action

Retain this measurable improvement. The environment is still short of the reference:
pale exposed rim, broad bright beach/cliff-foot band, repetitive far wall and thin cliff
fragments, sparse canopy transitions, and thin vertical bright outer-coast streaks.
The streaks also appear in the prior qualified aerial, so they are existing defects.
The local reflection registry is retained from the earlier lighting setup; final
reflection coherence in motion remains unproven after terrain/canopy changes.

Next compare this saved baseline with compact references1,4,6 and originals4,6,7.
Diagnose the dominant pale rim/shore read using the actual source material assignments
and existing ground-feather/shore-transition history. Choose a bounded regional art
revision with matched aerial/waterline evidence, preserving the approved tree assets
and clear route. Do not repeat rejected narrow ledge/fracture studies or restart the
already completed tree replacement/construction loop. Geological structure,ground
transition,jetty/camp,lighting,motion/performance and package/user review remain open.

Public launcher still selects `lagoon-ripples1-1`; this pass did not deliver a new package.
Full NI-AAA remains active. No headset,performance,moving or final visual approval claim.
''')
state=ROOT/'docs/goals/GAME-STATE.md';s=state.read_text();a=s.index('**Current continuation /');b=s.index('**Previous continuation /',a)
s=s[:a]+f'''**Current continuation / qualified island shape, fuller canopy and matching depth retained.**
PROGRESS: previous18384024 qualified the composition; this continuation integrates it
as canonical terrainV34/canopyc25 after ten matching-depth and seven retention views.
Do not restart the already completed bulky-tree replacement. All822approved plant
instances/21prototype meshes/materials retained,703qualifiedpose changes,119exact;
589small-tree crowns widen1.28x/height1.12x. No new tree species/material edits.
Terrain source: massing-v034/DriftwoodCove_Massing.blend SHA
{r['source_sha256']}
Complete840-object source: canopy-v025/DriftwoodCove_Canopy.blend SHA
{r['canopy_source_sha256']}
Saved/reopened map SHA{r['map_sha256']}.
Canonical selectors now V34/c25; shared water LagoonShapeDepth_V1, matching
PNG86786dc3.../arrays4050fa39..., graph544aceff.... Old V33/c24/map8d20a618... preserved.
Sources saved/reopened exactly:18closed solids/1,981,118triangles,9269sharedpositions,
all822roots,15passagerays,9archcontacts,19depths/shorehinge. Canonical optical18mesh inputs
equal qualifiedV2. Native22newterrain packages saved; all14changed shading fingerprints
bit-exact to qualified meshes. Only18mesh paths/tags,703poses and depth binding change;
normalized whole world equals prior qualified combined preview. CHECK/SAVE/reopen/AUDIT
PASS:822roots/bounds,96contacts,7routes,16jettycontacts,6shorebindings,water chain,
529homeactors/1697homepackages. Full saved world/packages exact; reopened composition preserved.
86crown pairs below old scatter heuristic explicitly documented in c25/DECISIONS.md;
not reported as spacing PASS, original root/prism thresholds unchanged.
Blender11712 then Unreal3916 closed normally. Controllers aaa02-shape-retention-source-1,
aaa02-shape-retention-native-1; depth controller aaa04-shape-depth-native-1. Native close
receipts precede expected HTTP disconnects; fresh owners/listeners empty. No pending
preview/call. No Blueprint/C++ edits. Public launcher stays lagoon-ripples1-1.
[Retained baseline and seven views](../audits/new-island/2026-09-16-lagoon-shape-retained/README.md).
[Ten matching-depth views](../audits/new-island/2026-09-16-lagoon-shape-depth/README.md).
**Next art action:** inspect savedV34/c25 against compactrefs1,4,6 and original4,6,7;
diagnose the dominant pale rim/shore read with actual source material assignments and
prior ground-feather/shore-transition history. Make a bounded regional improvement with
matched aerial/waterline views, preserving all approved trees and clear arch/taxi/jetty.
Pale ground/bright shore band,regular far wall,thin fragments,canopy transitions and
existing vertical outer-coast streaks remain open. Later integrated reflection/lighting,
jetty/camp,moving/performance,current package and user visual review remain. No final
AAA,artifact-free,moving,performance,package or headset claim. Full goal stays active.

'''+s[b:];state.write_text(s)
print('V34_C25_COMPLETION_AND_NEXT_ART_ACTION_RECORDED')
