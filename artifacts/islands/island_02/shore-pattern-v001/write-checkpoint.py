from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-shore-pattern'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');metrics=read(R/'gates/journey-package/runtime-shore-pattern-review-1/metrics.json');evidence=read(A/'evidence-manifest.json');protection=read(A/'preservation.json')
timings=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in metrics['views'])
block=f'''**Current AAA-29 / ShorePattern03, from verified03270e3d.**
Previous AAA-28 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-shore-pattern/README.md).
Irregular pale fine-sand pockets interrupt the gravel shelf with matching smooth normals.
Three material slots onactor380 change; all 593 actors/geometry/placements otherwise exact.
Pattern01 green absorption and Pattern02 dull sand rejected/unassigned. Cliffs/dry shore,
water/Reflection09,1,162plants,1,855pebbles,124stones,jetty/home/controls retained.
This is a working shore refinement. Horizontal shelf band, isolated stones, foliage card
noise and arch water band remain OPEN. No new Blender geometry or texture assets.

H=shore-pattern-v001; nativeShorePattern_V1Trial; readAUTHORING.md.
Save11548/fresh21944 verified/closed. Map{s['map_sha256']}.
BuiltData148e438f..., masterReefShelf01f3b42177... and treeCrownLOD70cb1024... exact.
42native motion frames each variant;3/21/40inspected each.13.271s lossless export.
600frameABAB GPU8.18025/8.22375/8.22820/8.21480ms: similar in this mono beach view.
Three packaged views/600frameCSVs checked: {timings}.
No flown arrival, headset or final AAA acceptance; sparse motion samples only inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-pattern-1/archive/Windows**.
Prior CanopyVolume archive preserved; fullsource/cook/archive/startup checks pass.
Package SHA{pkg['package_sha256']}.
{protection['asset_and_config_files_exact']}protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence{len(evidence['entries'])}raw entries,
{len(evidence['images'])}images,{sum(x['actual_viewed'] for x in evidence['images'])}actually inspected.
20completed runtime evidence folders moved to D with hash-exact junctions; no deletion.
Next: authored stone grouping/integration or foliage readability against references.
Do not repeat tiny pigment cycles/rejected water controls; fullgoal remains active.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();a=t.index('**Current AAA-29');b=t.index('**Previous AAA-28',a);p.write_text(t[:a]+block+t[b:])
(A/'README.md').write_text(f'''# Shore sediment pattern — working revision

Pale sand pockets now break up the uniform gravel under the clear shallows. The same
irregular pattern blends the fine surface normals, so the pockets read as smoother sand.
This is a modest shore refinement; sparse isolated stones and a horizontal seabed band
still need work. The known water reflection band and fine foliage noise remain open.

![Packaged shoreline](packaged-reef_broad.png)

![Packaged shallow detail](packaged-reef_close.png)

![Native camera sequence](shore-motion.webp)

The 42-frame animation preserves native pixels and 13.271s timing. Samples 3/21/40 from
both variants were inspected, not the entire sequence or full-rate gameplay.
The accepted cliff material and dry beach remain exact. Only 3 material bindings on
one terrain component change; all 593 actor placements/geometry, 1,162 plants, jetty,
water material, home island and controls are preserved. No new geometry or texture.

Pattern01 exposed green legacy sand absorption and was rejected. Pattern02 was too dull.
Pattern03 uses the accepted sand brightness/tint with the same submerged attenuation as
the gravel. Copies preserve original assets and both rejected trials remain unassigned.
Original contact-cliff graph is unchanged; prepared graphs and instance values verified.

Saved map reopened in a fresh editor. {protection['asset_and_config_files_exact']}protected
asset/config/source hashes and 7 unrelated edits exact. Full source/cook/archive, startup,
three packaged camera pairs and 600-frame CSV checks pass. Current package:
`D:/SeaplaneVR-Builds/new-island-shore-pattern-1/archive/Windows`, selected by both launchers.
Prior CanopyVolume build preserved. Map SHA`{s['map_sha256']}`.

Native ABAB GPU medians 8.18025/8.22375/8.22820/8.21480ms show similar total cost in this
beach view. Packaged GPU medians: {timings}. RTX 3070, D3D11/SM5, monoscopic, 1600x900 packaged.
These timings are not a headset, 90 Hz, ordinary flight/taxi or final AAA acceptance.

[Evidence manifest](evidence-manifest.json), [preservation](preservation.json),
[authoring record](../../../../artifacts/islands/island_02/shore-pattern-v001/AUTHORING.md).
NI-AAA remains active. Next: improve stone grouping/integration or fine foliage readability
against the references, then further integrated visual, flight/taxi and headset review.
''')
print('Current shore revision and remaining work recorded')
