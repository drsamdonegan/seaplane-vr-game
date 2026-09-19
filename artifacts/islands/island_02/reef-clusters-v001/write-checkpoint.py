from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-reef-clusters'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');metrics=read(R/'gates/journey-package/runtime-reef-clusters-review-1/metrics.json');evidence=read(A/'evidence-manifest.json');protection=read(A/'preservation.json')
timings=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in metrics['views'])
block=f'''**Current AAA-30 / ReefClusters01, from verified 1e6e7ef2.**
Previous AAA-29 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-reef-clusters/README.md).
599 fractured submerged limestone pieces in 20 irregular clusters replace 124 rounded proxies:
18 large / 41 medium / 540 small; 4 new meshes of 288 vertices / 572 triangles. Four existing HISM groups change
mesh/populations only; all other observed fields across 593 actors exact. Cliffs/dry shore/water,
Reflection09, 1,162 plants, 1,855 pebbles, 4,889 grass, jetty/home/controls retained.
Flat fractured pieces and associated fragments improve shallows. Bright stone tops and
the horizontal shelf band remain OPEN, as do foliage card noise and arch water band.

H=reef-clusters-v001; native ReefClusters_V1Trial; read AUTHORING.md. Source saved/reopened:
DriftwoodCove_ReefClusters01.blend SHA 5a7d46a7136320b0d5d1319ca182d4227b8ac17cfdaecc31db58a595dc091d75.
Parent ReefShelf01 f3b42177... and tree CrownLOD 70cb1024... preserved. 7,910 other source objects exact.
All 172,512 vertices outside the 19 m half-route / 34 x 31 m turn ellipse; minimum strip margin 0.321423 m,
ellipse minimum 1.59559. Highest -0.682304 m, maximum exposure 0.306607 m; NoCollision/no shadows.
Import vertices/topology exact. Initial 293-stone source attempt discarded unsaved, density
increased; first native unexpected asset name recovered by exact geometry proof then rename.
Save 8540 / fresh 11376 verified/closed. Map {s['map_sha256']}.
BuiltData 148e438f... unchanged. No C++/Blueprint, no new reflection bake.
40 before / 42 candidate native motion frames; samples 3/20/38 before and 3/20/39 candidate inspected;
13.373 s lossless candidate export. Two 600-frame samples per arrangement in the same editor/camera:
before GPU 13.3289/13.3120 ms, candidate 13.3335/13.6453 ms; draws 529/516. Not ABAB or VR.
Three packaged views/600-frame CSVs checked: {timings}.
No flown arrival, headset or final AAA acceptance; sparse motion samples only inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-reef-clusters-1/archive/Windows**.
Prior ShorePattern archive preserved; full source/cook/archive/startup checks and dry runs pass.
Package SHA {pkg['package_sha256']}.
{protection['asset_and_config_files_exact']} protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence: {len(evidence['entries'])} raw entries,
{len(evidence['images'])} images, {sum(x['actual_viewed'] for x in evidence['images'])} actually inspected.
Next: reference-led foliage readability from aerial/rim/waterline, with a distinct source/material
hypothesis and matched moving views. Read next-foliage-review.json: inspect leaf normals and
per-LOD twig continuity before changing a copied prototype. Preserve accepted silhouettes/roots/placements. Then shore
integration. Do not repeat tiny pigment cycles/rejected water controls; full goal remains active.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();a=t.index('**Current AAA-30');b=t.index('**Previous AAA-29',a);p.write_text(t[:a]+block+t[b:])
(A/'README.md').write_text(f'''# Submerged limestone clusters — working revision

The lagoon shallows now contain flatter broken limestone grouped with smaller fragments,
replacing isolated rounded stones. This improves the submerged shore detail, though some
bright stone tops and the horizontal shelf transition still stand out. Fine foliage noise
and the known arch water band also remain open. The AAA environment goal remains active.

![Packaged lagoon](packaged-reef_broad.png)

![Packaged shallow detail](packaged-reef_close.png)

![Native camera sequence](reef-motion.webp)

The 42-frame animation preserves actual native pixels and 13.373 s timing. Samples 3/20/39
were inspected; before samples 3/20/38 were inspected from 40 frames. This is sparse mono
camera evidence, not full-rate gameplay or a played taxi test.

The versioned Blender source contains 599 fractured stones in 20 groups, using 4 meshes of 572
triangles each. All 7,910 other source objects remain exact. All 172,512 transformed vertices
avoid the protected taxi strip and turn ellipse. Highest vertex -0.682304 m; no stone rises
above water. The four native mesh surfaces match source vertices and topology exactly.
Four existing HISM mesh/populations change; all 593 actor records match otherwise. Accepted
cliffs, trees, beach geometry, water/reflection, jetty, home and controls remain intact.

Source attempt 1 produced 293 stones and failed the count sanity gate; it was discarded
unsaved. A denser attempt produced 599. Interchange initially used an unexpected source
object name; the single unreferenced partial was verified and renamed without deletion.
No gate was weakened. Source and native save/reopen checks pass; no C++ or Blueprint edit.

Both launchers select `D:/SeaplaneVR-Builds/new-island-reef-clusters-1/archive/Windows`.
The previous ShorePattern build remains available. Full source/cook/archive and packaged
startup checks pass; {protection['asset_and_config_files_exact']} protected hashes and 7 unrelated edits exact.
Map SHA `{s['map_sha256']}`. Source SHA `{s['source_sha256']}`.

Editor fixed-camera GPU medians: before 13.3289/13.3120 ms; candidate 13.3335/13.6453 ms.
Two 600-frame samples per arrangement, separate before/after runs, not ABAB. Basepass median
rises about 0.06 ms; total varies. Packaged GPU medians: {timings}.
Packaged captures are 1600 x 900 D3D11/SM5 RTX 3070 mono. No VR 90 Hz, ordinary flight/taxi or final
visual acceptance is claimed. Next: foliage readability, followed by shore integration
and eventual integrated played/headset/user review.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/reef-clusters-v001/AUTHORING.md).
''')
print('Current reef clusters and remaining work recorded')
