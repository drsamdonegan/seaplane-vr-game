"""Advance the existing live goal block; retain earlier checkpoints as history."""
from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
current='''**Current AAA-17 / bounded planar reflection, from verifiede601f392.**
NI-AAA ACTIVE; PROGRESS, no production art change retained.
[Native reflection/cost review](../audits/new-island/2026-09-19-water-planar/README.md).
Horizontal local planar reflection improves warm rippled limestone reflections but only
partly improves the smooth arch strip. Rejected for cost: paired600-frame editor GPU
deltas+5.014/+4.928ms at50%,+4.502/+4.457ms at25%; draws886–887→1204.
Clip-plane-only comparison across separate editors adds roughly.8ms, weaker evidence.
Launch-only Engine override used in15008; DefaultEngine.ini and renderer defaults exact.
Two saved WaterPlanar_V1Trial materials remain UNASSIGNED. Preview actor/map discarded.
Initial HiddenActors property rejection and tilted Rotator setup recovered; invalid
abab50 timing is failure evidence only. Use named Rotator arguments and hide_component.
Settled candidate/baseline/candidate home comparisons look consistent; initial camera-jump
frames differ in texture detail and cannot isolate a reflection effect. Read the home
comparison limitations before attributing home differences to captures, includingAAA-16.
Fresh7556 verifies original584actors/1,162plants/root/light/beach-HISM extra fields,
water graph, map1b549b61..., BuiltData148e438f..., clip0; restored image viewed, clean close.
All317protected files exact, including7unrelated edits/config/source/two selectors.
Editors24640/15008/7556 closed; final owners and8000/9876listeners empty.
Controlsaaa17-water-planar-baseline-1/native-1/reopen-1;128raw evidence entries,14viewed
native images, complete CSVs/logs archived with hashes. Read water-planar-v001/AUTHORING.md,
restoration.json and home-comparison.json. Existing CustomDepthWorldUnits shader fallback
persists; trial material compile returned empty errors. No new motion/played/stereo proof.
No C++/Blueprint/geometry/controls/collision/build/launcher changes. Public playable archive
remains new-island-crown-lod-1. Do not repeat this live planar pilot or promote its materials.

'''
old='''progress WP-01 with a distinct bounded local planar-reflection
pilot from the retained CrownLOD/LeafPolish world. Inspect the required clip-plane shader
permutation and stereo/forward path first, then use versioned preview assets/config with
rollback, normal-rendering home controls and measured cost. Scope the reflection to the
destination water. Preserve the existing public build until a useful candidate passes
save/reopen/package. If cost/locality fails, use a water-only baked-reflection alternative.
AAA-16 completed normal/depth and positive capture/sky isolation; do not repeat it or
promote the rejected no-parallax/shared Stationary capture rebuild. AAA-13 negative
controls remain rejected. The smooth distant arch strip is unresolved.'''
new='''implement a water-only baked local reflection from the retained
CrownLOD/LeafPolish world. Inspect SceneCaptureCube/TextureRenderTargetCube and the native
RenderingLibrary static-cube conversion API. Capture the destination with current Movable
lighting once, excluding the sea; save a versioned cubemap and use it only inside the
existing destination-water mask, with local parallax/Fresnel and unchanged depth/refraction/
shore behaviour. No per-frame scene capture or shared reflection rebuild. Compare held,
settled home views and native close/beach/overhead/motion, measure cost, then save/reopen/
package only if useful. The bake is not yet implemented. Keep the current public archive.
AAA-17 rejects live planar at50%and25%for+4.46–5.01ms editor cost; do not repeat it.
AAA-16 field/positive capture/sky controls are complete. No-parallax/shared recapture and
AAA-13 broad-normal controls remain rejected. Smooth distant arch strip remains unresolved.
Home camera-jump comparisons can contain texture-detail changes; hold the camera and
verify loaded detail before attributing any home difference to a new reflection method.'''
for name in ['GAME-STATE.md','NEW-ISLAND-PROMPT.md']:
 p=R/'docs/goals'/name;text=p.read_text(encoding='utf-8')
 anchor='**Current AAA-16 / water-field attribution, from verifiedde2c8214.**'
 assert text.count(anchor)==1 and text.count(old)==1
 block=current if name=='GAME-STATE.md' else current.replace('../audits/','docs/audits/')
 text=text.replace(anchor,block+anchor.replace('Current','Previous'),1).replace(old,new,1)
 p.write_text(text,encoding='utf-8',newline='\n')
print('Single live goal block and resume prompt advanced to AAA-17')
