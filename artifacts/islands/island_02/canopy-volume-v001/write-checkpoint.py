from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-canopy-volume'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');pkg=read(H/'package-reverified.json');metrics=read(R/'gates/journey-package/runtime-canopy-volume-review-1/metrics.json');evidence=read(A/'evidence-manifest.json');protection=read(A/'preservation.json')
block=f'''**Current AAA-28 / CanopyVolume01, from verified d7b9ee1e.**
Previous AAA-27 classified PROGRESS; full NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-canopy-volume/README.md).
Ten copied leaf materials add vertex-evaluated instance-local crown interior shading to
base/subsurface colour. All original leaf nodes/alpha/normals remain.39leaf bindings
on21groups/1,162plants plus1sea binding change; all593actor placements/geometry exact.
Reflection09 refreshed offline; capture actor removed. This is artistic crown shading,
not physical AO or corrected normals. Fine card noise and arch water band remain OPEN.
Matched3still pairs and3/22/42of44motion frames per variant inspected. ABAB600frames
original21.0872/21.18945ms vs candidate21.43335/21.47790ms GPU,839draws both;
approx0.32ms/1.5% higher average in dense mono editor view, not a VR performance pass.

H=canopy-volume-v001; native CanopyVolume_V1Trial; read AUTHORING.md.
Saved9176/fresh22340 verified and closed. Map{s['map_sha256']}.
BuiltData148e438f..., masterReefShelf01f3b42177... and treeCrownLOD70cb1024... exact.
First prepare pin-name error cleaned; VS input used. Early screenshots delayed, no crash.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-volume-1/archive/Windows**.
Previous CrestWaves archive preserved. Full source/cook/archive and packaged startup
checks pass; three packaged camera pairs/600frameCSVs visually inspected at1600x900
D3D11SM5RTX3070mono. No flown arrival, headset or final user visual acceptance.
Package SHA{pkg['package_sha256']}.
{protection['asset_and_config_files_exact']}protected file hashes and seven unrelated edits exact. No GPU owners/listeners.
Evidence: {len(evidence['entries'])}raw entries,{len(evidence['images'])}images,
{sum(x['actual_viewed'] for x in evidence['images'])}actually inspected;13.305s lossless native camera animation.
Next: fresh beach/shore composition against later1/6references; pursue substantial
natural sand/pebble/underwater variation while preserving cliffs/layout/taxi room.
Do not repeat tiny pigment cycles or rejected water reflection controls.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text();start=text.index('**Current AAA-28');end=text.index('**Previous AAA-27',start);p.write_text(text[:start]+block+text[end:])
review=f'''# Canopy crown shading — working revision

CanopyVolume01 adds softer, darker interiors to the individual tree crowns, keeping
the brighter peripheral leaves. The improvement is subtle. The close foliage still
has visible card noise, and the distant water reflection band remains unresolved.

![Current packaged canopy](packaged-canopy_detail.png)

![Current packaged shoreline and lagoon](packaged-bowl_waterline.png)

![Actual native camera sequence](canopy-motion.webp)

The44-frame animation retains original pixels and13.305s timing. Samples3/22/42
were inspected in both before and candidate sequences; this is sparse mono camera
evidence, not full-rate gameplay or headset footage.

Ten leaf materials use a smooth instance-local crown gradient. The original textures,
mask coverage, normals, roughness, silhouettes and all1,162plant placements remain.
The lagoon's cached reflection was updated to match the canopy. The accepted cliffs,
beach, jetty, home island and controls are preserved.

The saved map reopened correctly in a fresh editor. Full native scope checks verify
593actors with only39leaf material bindings and1water material binding changed.
All{protection['asset_and_config_files_exact']}protected asset/config/source hashes and seven unrelated edits remain exact.

Dense canopy fixed-camera ABAB GPU medians were21.0872/21.43335/21.18945/21.47790ms.
This is approximately0.32ms/1.5% extra GPU cost;839draw calls unchanged. RTX3070,
D3D11SM5mono editor. Packaged camera/CSV/startup and source/cook/archive checks pass.
These are not90HzVR, flown arrival, or final AAA acceptance.

Both launchers now select `D:/SeaplaneVR-Builds/new-island-canopy-volume-1/archive/Windows`.
The previous CrestWaves archive remains available. Production map SHA`{s['map_sha256']}`.

See [evidence manifest](evidence-manifest.json), [preservation](preservation.json),
and [authoring record](../../../../artifacts/islands/island_02/canopy-volume-v001/AUTHORING.md).
NI-AAA remains active. Next: beach/shore variation against the references, followed by
further water and foliage refinement and ordinary flight/taxi/headset validation.
'''
(A/'README.md').write_text(review)
print('Current state and review written')
