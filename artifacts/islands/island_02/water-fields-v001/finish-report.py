from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-water-fields'
assert json.loads((A/'preservation.json').read_text())['protected_files_exact']==308
assert not json.loads((A/'final-owners.json').read_text(encoding='utf-8-sig'))['owners']
note='''**Current AAA-16 / water-field attribution, from verifiedde2c8214.**
NI-AAA ACTIVE; PROGRESS, no production art change retained.
[Native water diagnostic review](../audits/new-island/2026-09-19-water-fields/README.md).
Actual final-normal/effective-and-raw-depth fields rendered through unlit diagnostic
materials. Normal detail fades near the horizon; depth differs under the opening.
Positive show-flag controls establish capture/sky compositing contributes the arch patch;
the complete flat-band cause remains unresolved. No-parallax material does not fix it.
Temporarily Stationary Sun + native Build Reflection Captures + restored Movable Sun
brightens limestone reflections, but leaves the strip and changes home shading in a
direct fresh before/rebuild comparison. Two unsaved builds discarded. Initial home
comparison used globally disabled reflections and could not prove recapture regression;
that attribution was corrected before the direct fresh comparison. Do not repeat it.
Eight saved WaterFields_V1Trial diagnostic packages remain UNASSIGNED. All308protected
files exact, including seven unrelated edits, map1b549b61..., BuiltData148e438f...,
original materials/source and both launcher selections. All584actors/1,162plants/root
data/light-beach-HISM extras/original water graph and flags pass final fresh editor11584.
Editors17588/7696 discarded trials;11584 closed cleanly, final owners/listeners empty.
Controlsaaa16-water-fields-native-1/reopen-1/reopen-2; executed helpers, all viewed native
captures and logs archived with entry hashes. Read water-fields-v001/AUTHORING.md and
restoration.json. The pre-existing CustomDepthWorldUnits debug shader fallback remains;
all four diagnostic material compiles returned empty error arrays.
No source/C++/Blueprint/control/collision/build/launcher changes. Public playable build
remains new-island-crown-lod-1; no new performance/motion/played/stereo evidence this turn.

'''
state=R/'docs/goals/GAME-STATE.md';s=state.read_text();anchor='**Current AAA-15 / CrownLOD01, from verified4299b57f.**';assert s.count(anchor)==1;s=s.replace(anchor,note+anchor.replace('Current','Retained'),1)
old='''**Exact next action:** progress WP-01 water appearance from the retained CrownLOD/LeafPolish
world. Diagnose the unresolved flat arch band using actual rendered normal/depth fields
and a verified capture-contribution isolation before another parameter trial. AAA-13
already rejected broad ripples, variance roughness, no-refraction, black lit water,
capture exclusion/height/brightness and sun-specular controls; do not repeat them.'''
new='''**Exact next action:** progress WP-01 with a distinct bounded local planar-reflection
pilot from the retained CrownLOD/LeafPolish world. Inspect the required clip-plane shader
permutation and stereo/forward path first, then use versioned preview assets/config with
rollback, normal-rendering home controls and measured cost. Scope the reflection to the
destination water. Preserve the existing public build until a useful candidate passes
save/reopen/package. If cost/locality fails, use a water-only baked-reflection alternative.
AAA-16 completed normal/depth and positive capture/sky isolation; do not repeat it or
promote the rejected no-parallax/shared Stationary capture rebuild. AAA-13 negative
controls remain rejected. The smooth distant arch strip is unresolved.'''
assert s.count(old)==1;s=s.replace(old,new,1);state.write_text(s)
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text();old2=old.replace('**Exact next action:**','Next:');assert s.count(old2)==1;s=s.replace(old2,note.replace('../audits/','docs/audits/')+new.replace('**Exact next action:**','Next:'),1);p.write_text(s)
print('Updated current AAA-16 checkpoint and exact next action')
