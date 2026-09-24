from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-shore-integration'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def readable(text):
 for old,new in {'verified835ee84e':'verified 835ee84e','copied18-node':'copied 18-node','gives599submerged':'gives 599 submerged','Only4reef':'Only 4 reef','across593actor':'across 593 actor','across593actors':'across 593 actors','Save25336/fresh25060':'Save 25336 / fresh 25060','nativeShoreIntegration':'native ShoreIntegration','BuiltData148e':'BuiltData 148e','sourceReefClusters':'source ReefClusters','treeCrownLOD':'tree CrownLOD','SHA5a':'SHA 5a','SHA70':'SHA 70','42native':'42 native','42after':'42 after','only3/20/39':'only samples 3/20/39','Packaged600frame':'Packaged 600-frame','not90Hz':'not 90 Hz','refraction0':'refraction 0','visible/refraction2':'visible / refraction 2','and7unrelated':'and 7 unrelated','}raw entries':'} raw entries','}images':'} images','}actually inspected':'} actually inspected','same1280x900':'same 1280x900','at1600x900':'at 1600x900','retains42native':'retains 42 native','samples3/20/39':'samples 3/20/39','and599stones':'and 599 stones','save25336/fresh editor25060':'save 25336 / fresh editor 25060','Packaged600-frame':'Packaged 600-frame','are1600x900':'are 1600x900','establish90Hz':'establish 90 Hz','}protected hashes':'} protected hashes','599submerged':'599 submerged','Only4material':'Only 4 material','Map4ef6':'Map 4ef6','90Hz':'90 Hz'}.items():text=text.replace(old,new)
 return text
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');runtime=R/'gates/journey-package/runtime-shore-integration-review-1';metrics=read(runtime/'metrics.json');evidence=read(A/'evidence-manifest.json');protection=read(A/'preservation.json');motion=read(A/'final-motion.json')
timings=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in metrics['views'])
block=f'''**Current AAA-32 / StoneDepth01, from verified835ee84e.**
Previous AAA-31 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-shore-integration/README.md).
One copied18-node material gives599submerged stones the surrounding seabed's depth
attenuation and wet specular reduction. Close/broad/moving samples show fewer chalky,
disconnected stone tops. Only4reef HISM material bindings change across593actor records.
All geometry/collision/placements, trees, water/Reflection10, accepted cliffs/beach, jetty,
home and controls exact. No source geometry, C++ or Blueprint changes.

H=shore-integration-v001; nativeShoreIntegration_V1Trial; read AUTHORING.md.
Save25336/fresh25060 verified and closed. Map {s['map_sha256']}.
BuiltData148e438f..., sourceReefClusters01 SHA5a7d46a7..., treeCrownLOD01 SHA70cb1024... unchanged.
Original material and every unpatched node/setting/output exact; saved copy compiles.
42native frames before/42after; only3/20/39 samples inspected per sequence; candidate export
{motion['duration_ms']/1000:.3f}s preserves pixels/timing. Packaged600frame GPU: {timings}.
No editor ABAB timing this revision; packaged mono observations are not90Hz/headset acceptance.
Water-hidden/refraction0 diagnostics did not establish the shelf line cause. Restored
water visible/refraction2 before save. Shelf line/angular stone outlines, twig/LOD continuity
and known arch water band remain OPEN. Do not claim those fixed or repeat unchanged controls.

Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-integration-1/archive/Windows**.
Prior FoliageNormals archive preserved. Full source/cook/archive/startup/dry-run checks pass.
Package SHA {pkg['package_sha256']}.
{protection['asset_and_config_files_exact']} protected hashes and7unrelated edits exact.
No live GPU owners/listeners. Evidence {len(evidence['entries'])}raw entries /{len(evidence['images'])}images /
{sum(x['actual_viewed'] for x in evidence['images'])}actually inspected. Scoped commit verification separate.
Next: locate the shelf line against actual triangles/material boundaries in a bounded native
diagnostic, compare current terrain source, then change geometry/material only with a proven
cause. Preserve taxi/turn depth and accepted dry shore/cliffs. Then source-based twig/LOD
continuity. Integrated played/headset/user review remains for final acceptance.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();a=t.index('**Current AAA-32');b=t.index('**Previous AAA-31',a);p.write_text(t[:a]+readable(block)+t[b:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text();a=t.index('Current continuation checkpoint:');b=t.index('```text',a)
latest='''Current continuation checkpoint: **AAA-32 StoneDepth01**, layered over FoliageNormals01,
ReefClusters01, ShorePattern03 and CrestWaves. Read the first GAME-STATE block and
`artifacts/islands/island_02/shore-integration-v001/AUTHORING.md` before historical notes.
599submerged stones share surrounding seabed attenuation/wet specular, reducing chalky tops.
Only4material bindings change; geometry, water, foliage, beach, cliffs and jetty unchanged.
Map4ef6a5f5... saved/reopened, package new-island-shore-integration-1 verified/selected in both
launchers. Prior package retained. Shelf-line cause remains unproven; visibility/refraction
controls restored. Next inspect actual triangles/material boundaries before a bounded fix,
then source-based twig/LOD continuity. Goal ACTIVE; no final AAA,90Hz or played acceptance.

'''
p.write_text(t[:a]+readable(latest)+t[b:],encoding='utf-8')
(A/'README.md').write_text(readable(f'''# Underwater stone integration — working revision

The submerged limestone pieces now share the surrounding seabed's depth-dependent colour
attenuation and wet reflection strength. This removes the chalky pale tops that made the
stones look disconnected. It advances the active environment goal, without changing the
accepted cliffs, foliage, beach geometry, jetty or water system.

![Current packaged shoreline](packaged-reef_broad.png)

![Before](aaa32-before-reef-1-reef_close.png)

![After](aaa32-stonedepth-reef-1-reef_close.png)

The before/after images use the same1280x900 editor camera and settings. The packaged
hero image above verifies delivery at1600x900. Raw evidence retains both sets.

![Native camera sequence](shore-motion.webp)

The animation retains42native frames and {motion['duration_ms']/1000:.3f}s timing losslessly.
Only samples3/20/39 from each before/after sequence were inspected. This is sparse mono
camera evidence, not full-rate gameplay or a headset test.

One copied18-node material changes two properties: albedo now starts from varied warm
limestone and receives the seabed's depth attenuation; wet specular is reduced by the same
factor as that seabed. Existing world position feeds the added depth input. Four reef HISM
material slots change across593actors and599stones. Every other observed scene field,
unpatched graph node, setting and output binding remains exact. Original material retained.
Author save25336/fresh editor25060 verify persistence, graph signature and package hash.
No geometry, collision, source, C++, Blueprint, water/reflection or foliage edits this pass.

Packaged600-frame GPU medians: {timings}. These are1600x900 D3D11/SM5 RTX3070 mono
stationary diagnostic cameras; no controlled editor timing comparison was run for this
small material change. They do not establish90Hz, stereo or played-arrival acceptance.

Both launchers select `D:/SeaplaneVR-Builds/new-island-shore-integration-1/archive/Windows`.
The FoliageNormals archive remains available. Full source/cook/archive, startup and launcher
dry runs pass. {protection['asset_and_config_files_exact']}protected hashes and7unrelated edits exact.
Map SHA `{s['map_sha256']}`. Package SHA `{pkg['package_sha256']}`.

The thin shelf line, some angular stone outlines, fine foliage edges and the known arch
water band remain open. Hiding water and disabling refraction did not establish the shelf
line's cause; all diagnostic settings were restored before saving. Next inspect that line
against actual mesh triangles/material boundaries. Final integrated played/headset and
user visual review remain open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/shore-integration-v001/AUTHORING.md).
'''),encoding='utf-8')
print('Shore integration delivery checkpoint written')
