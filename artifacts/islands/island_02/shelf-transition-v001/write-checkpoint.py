from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-shelf-transition'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');metrics=read(R/'gates/journey-package/runtime-shelf-transition-review-1/metrics.json');e=read(A/'evidence-manifest.json');protection=read(A/'preservation.json');motion=read(A/'final-motion.json');timings=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in metrics['views'])
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
block=f'''**Current AAA-33 / ShelfFairing01, from verified 32ff79ab.**
Previous AAA-32 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-shelf-transition/README.md).
The prominent central shelf stripe was traced to a ridge/depression in source geometry.
Section boundaries/normals and a rejected slope-mask control did not explain it.
Bounded source fairing changes 239 vertices / 572 faces, at most -32.37/+34.02 cm;
702 adjacent normal faces updated, all other normals/XY/topology/UV/contact colors exact.
71 of 599 stones reanchored vertically; every stone vertex checked, same maximum exposure.
Dependent optical depth atlas updates 468 raw / 392 encoded pixels; other water logic exact.
Accepted cliff/dry beach and complete protected route faces fixed; 7,909 other source objects exact.

H=shelf-transition-v001; native ShelfTransition_V1Trial; read AUTHORING.md.
Source ShelfFairing01 SHA31411975..., FBX4c2b6852..., separate CrownLOD01 tree source unchanged.
Save editor924 / fresh18012 verified and closed. Map {s['map_sha256']}.
BuiltData148e438f... exact. All 2,985,174 native triangles match source, normals<0.390degree,
UV exact, contact colors pass. 36 paired route/berth/dry-beach collision controls exact;
100 source shelf rays agree within0.000821cm. Full593actor scope proof passes.
Reef rotation/scale decomposition roundoff max2.78e-16 documented; source orientation exact.
Failed idempotent mesh-return assertion corrected; exact reload resolved restore-roundoff check.
Initial lifecycle guards caught editor startup/shutdown races; no overlapping GPU owners.

Close/wide comparisons and sampled native motion show a smoother central shelf transition.
42 before /43 after camera frames retained, only3 samples per sequence inspected;
candidate animation {motion['duration_ms']/1000:.3f}s has exact pixels/timing.
Packaged600-frame GPU: {timings}. No controlled editor ABAB timings this pass;
mono stationary captures do not establish90Hz/headset/flown-arrival acceptance.

Both launchers select **D:/SeaplaneVR-Builds/new-island-shelf-transition-1/archive/Windows**.
Prior ShoreIntegration archive preserved. Source/cook/archive/startup/launcher dry runs pass.
Package SHA {pkg['package_sha256']}.
{protection['asset_and_config_files_exact']} protected hashes and7unrelated edits exact.
Evidence {len(e['entries'])} raw entries /{len(e['images'])} images /
{sum(x['actual_viewed'] for x in e['images'])} actually inspected. No live GPU owners/listeners.
Scoped commit verification separate; do not mark the whole goal complete.
Next: source-based foliage twig/LOD continuity, preserving accepted canopy coverage and
current shelf. Reinspect current close/aerial foliage and separate CrownLOD01 source first.
Faint shelf variation outside the corrected patch, angular stones/gravel uniformity and
known arch water band remain open; integrated played/headset/user review still required.

'''
for a,b in [('SHA314','SHA 314'),('FBX4','FBX 4'),('editor924','editor 924'),('fresh18012','fresh 18012'),('BuiltData148','BuiltData 148'),('Full593','Full 593'),('within0','within 0'),('max2','max 2'),('/43','/ 43'),('only3','only 3'),('Packaged600','Packaged 600'),('establish90','establish 90'),('and7','and 7')]:block=block.replace(a,b)
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**Current AAA-33');b=t.index('**Previous AAA-32',a);state.write_text(t[:a]+block+t[b:])
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=prompt.read_text();a=t.index('Current continuation checkpoint:');b=t.index('```text',a)
prompt.write_text(t[:a]+'''Current continuation checkpoint: **AAA-33 ShelfFairing01**, layered over StoneDepth01,
FoliageNormals01 and the accepted cliffs. Read the first GAME-STATE block and
`artifacts/islands/island_02/shelf-transition-v001/AUTHORING.md` before historical notes.
Source geometry removes a narrow central ridge/depression; 71 reef stones and the local
optical-depth atlas follow it. Cliff/dry-beach/route geometry and separate tree source fixed.
Map41c2c58d... saved/reopened; package new-island-shelf-transition-1 verified and selected
in both launchers. Prior package preserved. Next source-based foliage twig/LOD continuity;
use CrownLOD01, not historical master-source tree proxies. Goal ACTIVE; no final AAA,
90 Hz/headset/flown-arrival acceptance. Known remaining defects are in GAME-STATE.

'''+t[b:])
(A/'README.md').write_text(f'''# Smoother lagoon shelf — working revision

The narrow central stripe beneath the shallow water came from a ridge and dip in the
seabed. A local geometry correction makes the sediment transition more continuous;
nearby stones and the water-depth texture now follow the corrected bed. The accepted
cliffs, dry beach, jetty, foliage and taxi corridor are preserved.

![Current packaged lagoon](packaged-reef_broad.png)

![Before](aaa33-fairing-before-reef-1-reef_close.png)

![After](aaa33-fairing-after-reef-1-reef_close.png)

Matched close and wide Unreal views show less of the central stripe. Actual triangle-edge
overlays and source profiles identified the fold; the section-boundary and slope-material
controls did not fix it. Their original settings were restored. Faint variation outside
the corrected area and angular stone silhouettes remain; this is progress, not AAA approval.

![Native camera sequence](shelf-motion.webp)

The animation retains 43 native camera frames and {motion['duration_ms']/1000:.3f} seconds with
exact pixels/timing. Only samples 3/21/40 were inspected, compared with 3/21/39 from the
42-frame original sequence. This is sparse mono camera evidence, not played/stereo footage.

239 source vertices and 572 faces change within a bounded submerged patch; no added
triangles or actors. 71 of 599 stones move only vertically, preserving their exposure.
All imported triangles match the saved source, with normal packing error below 0.390
degrees and the beach color mask preserved. 36 paired protected collision controls stay
exact, and 100 local collision rays agree with the authored bed. All 593 actor records
are checked against the declared changes; tiny instance decomposition roundoff is recorded.

Saved in editor 924 and independently reopened in editor 18012. Both launchers select
`D:/SeaplaneVR-Builds/new-island-shelf-transition-1/archive/Windows`; the previous archive
remains available. Full source/cook/archive, startup and launcher checks pass.
{protection['asset_and_config_files_exact']} protected file hashes and seven unrelated edits are exact.

Packaged 600-frame GPU medians: {timings}. These are stationary 1600×900 D3D11/SM5
RTX3070 mono observations. No editor ABAB timing was run; no 90 Hz/headset claim follows.
Map SHA `{s['map_sha256']}`. Package SHA `{pkg['package_sha256']}`.

Next: foliage twig/LOD continuity, then remaining shore/stone and arch-water details.
Final integrated played/headset and user visual review remain open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/shelf-transition-v001/AUTHORING.md).
''')
print('Shelf transition checkpoint and audit written')
