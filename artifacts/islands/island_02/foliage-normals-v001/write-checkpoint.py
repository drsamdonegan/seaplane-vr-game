from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-foliage-normals'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');runtime=R/'gates/journey-package/runtime-foliage-normals-review-1';metrics=read(runtime/'metrics.json');evidence=read(A/'evidence-manifest.json');protection=read(A/'preservation.json');motion=read(A/'final-motion.json')
timings=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in metrics['views'])
block=f'''**Current AAA-31 / FoliageNormals01, from verified c5700abc.**
Previous AAA-30 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-foliage-normals/README.md).
Ten copied leaf materials blend crown ellipsoid normals with the original leaf normals.
Coherent crown relief improves aerial and close canopy views; fine twigs/leaf edges remain open.
Only39leaf bindings across21groups/1,162plants and1dependent sea binding change in593actors.
All geometry/LODs/placements/roots, accepted cliffs, ShorePattern03,599reef stones,1,855pebbles,
4,889grass, jetty, home and controls intact. No C++/Blueprint/source-geometry changes.
Offline Reflection10 updated; temporary capture removed; water graph/parameters otherwise exact.

H=foliage-normals-v001; native FoliageNormals_V1Trial; read AUTHORING.md.
Source still ReefClusters01 SHA5a7d46a7...; tree CrownLOD01 SHA70cb1024...;
BuiltData148e438f... unchanged. Save23712/fresh19748 plus output-audit{s['pid']} verified and closed.
Map {s['map_sha256']}.
Prepared graph signatures and coordinate settings verified after fresh reopen. Initial invalid
Transform pin was inspected and the unreferenced partial recovered; final10copies compile.
Distinct crown field hypothesis, not repetition of the five rejected backface-only trials.
Matched aerial/leaf/canopy/bowl views and43frame before/after native motion retained;
only3/21/40 samples inspected per sequence. Lossless candidate export {motion['duration_ms']/1000:.3f}s.
Same-camera600frame editor ABAB GPU21.55365/22.21110/21.85560/22.27855ms
(before/new/before/new),825draws; mean cost+0.5402ms/+2.49percent. Retained for visual improvement;
optimization OPEN, not90Hz or headset acceptance. Packaged1600x900/600frame GPU: {timings}.
No flown arrival/headset/final AAA acceptance; sparse camera samples only inspected.

Both launchers select **D:/SeaplaneVR-Builds/new-island-foliage-normals-1/archive/Windows**.
Prior ReefClusters archive preserved; full source/cook/archive/startup/dry-run checks pass.
Package SHA {pkg['package_sha256']}.
{protection['asset_and_config_files_exact']} protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence {len(evidence['entries'])}raw entries /{len(evidence['images'])}images /
{sum(x['actual_viewed'] for x in evidence['images'])}actually inspected. Scope commit to be verified separately.
Next: shore integration, diagnose the visible shelf transition and overly bright stone tops
from waterline/jetty/moving views before a bounded copied source/material change. Preserve
taxi/turn depth and accepted dry beach/cliffs. Then diagnose twig/LOD continuity from source
and projected size; avoid tiny pigment cycles or rejected arch-water controls. Arch band
cause remains unproven. Integrated played/headset/user review remains for final acceptance.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();a=t.index('**Current AAA-31');b=t.index('**Previous AAA-30',a);p.write_text(t[:a]+block+t[b:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text();heading='Say: **Continue the new island AAA goal from GAME-STATE.**\n';assert heading in t
latest='''
Current continuation checkpoint: **AAA-31 FoliageNormals01**, layered over ReefClusters01,
ShorePattern03 and CrestWaves. Read the first GAME-STATE block and
`artifacts/islands/island_02/foliage-normals-v001/AUTHORING.md` before historical notes below.
Ten copied leaf materials improve coherent canopy lighting; Reflection10 is refreshed.
All593actors exact except39leaf and1sea material bindings; geometry and1,162plants unchanged.
Map4c5f6026... saved/reopened, package new-island-foliage-normals-1 verified/selected in both
launchers. Prior package retained. Editor ABAB cost+0.5402ms; optimization remains open.
Next shore shelf/stone integration, then source-based twig/LOD diagnosis. Never treat this
as final AAA,90Hz, headset or played-flight acceptance. Goal remains ACTIVE.

'''
p.write_text(t.replace(heading,heading+latest,1),encoding='utf-8')
(A/'README.md').write_text(f'''# Foliage crown lighting — working revision

The treetops now shade as more coherent crowns while preserving their individual leaf
outlines, colours and placements. Aerial and close views benefit most; the change is subtler
from inside the lagoon. Fine twig edges and some leaf noise remain. This advances the active
AAA environment goal; it does not complete it.

![Packaged aerial](packaged-whole_island.png)

![Packaged foliage](packaged-canopy_detail.png)

![Packaged lagoon](packaged-bowl_waterline.png)

![Native camera sequence](foliage-motion.webp)

The animation preserves43actual native frames and {motion['duration_ms']/1000:.3f}s timing.
Only samples3/21/40 from each before/after sequence were inspected. This is sparse mono
camera evidence, not full-rate gameplay, a flown arrival or a headset test.

Ten copied foliage materials blend60percent crown ellipsoid normal with the original leaf
normal. Per-instance inverse-transpose math handles nonuniform scaling. The original normal
contribution retains its two-sided sign; the radial field remains world-oriented. Original
nodes, non-normal outputs, opacity, textures, roughness and colours are unchanged. Geometry,
LODs and1,162placements remain exact. This is distinct from earlier rejected backface trials.

Only39leaf bindings and1sea binding change across593actor records. The dependent Reflection10
cube is baked offline and its capture actor removed. The copied water graph changes only
that texture pointer; all parameters exact. Accepted cliff/dry shore geometry,599submerged
stones, jetty, home and controls remain intact. Source ReefClusters01 and CrownLOD01 unchanged.
Native save23712/fresh19748 and additional output-audit{s['pid']} verify material graphs,
explicit alpha/AO/subsurface output bindings, all14new package hashes and world state.
The first preparation's invalid pin was inspected and its unreferenced partial recovered;
all ten final leaf materials compile without errors. No C++ or Blueprint changes.

Same-camera600frame editor ABAB GPU medians:21.55365/22.21110/21.85560/22.27855ms
(before/new/before/new),825draws. Mean+0.5402ms/+2.49percent. Retained as a visual improvement
with optimization OPEN; this editor view does not establish a90Hz or headset budget pass.
Packaged600frame GPU medians: {timings}. Runtime capture is1600x900 D3D11/SM5 RTX3070 mono.

Both launchers select `D:/SeaplaneVR-Builds/new-island-foliage-normals-1/archive/Windows`.
Previous ReefClusters archive remains. Source/cook/archive, startup and launcher dry runs
pass; {protection['asset_and_config_files_exact']}protected hashes and7unrelated edits exact.
Map SHA `{s['map_sha256']}`. Package SHA `{pkg['package_sha256']}`.

Next: integrate the shelf transition and bright submerged stone tops, then inspect twig/LOD
continuity. The known arch water band remains unresolved. Final integrated played/headset
and user visual review remains open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/foliage-normals-v001/AUTHORING.md).
''',encoding='utf-8')
print('Foliage normals delivery checkpoint written')
