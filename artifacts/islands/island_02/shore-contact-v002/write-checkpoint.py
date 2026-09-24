from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-beach-stones'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');e=read(A/'evidence-manifest.json');m=read(R/'gates/journey-package/runtime-beach-stones-review-1/metrics.json');p=read(H/'package-reverified.json');assert read(A/'preservation.json')['result']=='BEACH_STONES_PRESERVATION_VERIFIED'
metrics=[]
for row in m.get('views',[]):
 metrics.append((row['view']['name'],round(row['statistics']['GPUTime']['median'],4)))
timing='; '.join(str(a)+' '+str(b)+'ms' for a,b in metrics)
text=f'''# BeachStones01 — AAA40 retained art progress

Four dry limestone prototypes now have softly abraded outlines, keeping their irregular
shapes and the existing beach scatter. This is a restrained close-view improvement.
The source already had smooth normals; the main change is geometry,168 to672triangles
per prototype.1855placements stay exact. Every stone intersects the sand;626990source
vertices checked. All6654other master objects, including599submerged stones, exact.

Original source and18TwigContinuity derivatives remain available. Current master:
DriftwoodCove_BeachStones01.blend, SHA{s['source_sha256']}.
Four native meshes match source positions/topology; max packed-normal error0.36705degrees.
Only four HISM mesh references differ across593actors. Materials, placement, all1162plants,
current breeze, accepted cliffs/jetty/home, water and collision remain exact.
Saved8836/fresh5676 verify map{s['map_sha256']}; BuiltData148e438f... exact.

## Review and delivery
See visual-review.json for actually inspected images and remaining defects.
42frames captured in a17second native camera pass; only3/21/40 inspected.
Matched original/candidate close pebble, contact and beach stills inspected.
No whole-clip, normal played arrival, headset or final AAA acceptance.
Three600frame packaged mono captures checked: {timing}.
These are current measurements, not a controlled A/B cost claim or90Hz evidence.
Both existing launchers now select D:/SeaplaneVR-Builds/new-island-beach-stones-2/archive/Windows.
Package SHA{p['package_sha256']}. TreeBreeze02 archive retained. Full source/cook/archive,
runtime startup and camera/CSV checks passed. All GPU owners closed at checkpoint.
195protectedfiles and7unrelated edits exact. {len(e['entries'])}raw evidence entries and
{len(e['viewed_images'])}actually viewed images retained in the linked audit.

## Attempts and continuation
Initial diagnostics in editor23984 found continuous beach contact in inspected views.
Its original helper/material inventory survives as shore-diagnostic-helper.py,
terrain-groups.json and materials.json. Close pebble silhouettes motivated this bounded pass.
Blender18180 authored/exported/reopened the versioned current-master derivative.
Author8836/fresh5676 closed before packaging. Native capture client emitted a session
termination202 warning after42frames and exact camera/world restoration; retained receipts pass.
Package1 failed BEFORE cook because WindowsPowerShell5 lacks Path.IsPathFullyQualified.
Empty attempt/receipts preserved. Package2 ran under hostPowerShell7.6.5 successfully.

Next inspect integrated beach/lagoon/wooded-rim composition against the references.
NI-V40-01: close pebble-ground shading looks weak despite verified geometric contact.
NI-V40-02: beach grass looks thin. Inspect destination-only material/lighting contribution
before one bounded correction; preserve the accepted cliff geometry AND materials.
Arch reflection, close foliage GPU cost and integrated played/user review remain open.
Do not repeat bulky trees, twig pruning, leaf-collapse/extraLOD pilots, wind setup,
dry-stone subdivision or rejected AAA35water controls. NI-AAA remains ACTIVE.
Scoped commit proof: gates/mcp/aaa40-beach-stones-checkpoint/checkpoint-head-verified.json.
'''
(H/'AUTHORING.md').write_text(text)
block=f'''**Current AAA-40 / BeachStones01, from verified ac48489c.**
Previous AAA39 and this pass classified retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-beach-stones/README.md).
Four dry pebble prototypes gain softly abraded outlines,168->672triangles each.
All1855placements exact;626990source vertices checked and every stone intersects sand.
Other6654source objects,599submerged stones, current18tree derivatives/wind exact.
Only four native mesh bindings change across593actors. All materials/collision,1162plants,
accepted cliffs AND materials, jetty/home, water and gameplay fields remain exact.
Native source positions/topology exact; max normal error0.36705degrees.
Read shore-contact-v002/AUTHORING.md and saved-manifest.json before resuming.
MasterBeachStones01 SHA{s['source_sha256']}.
Save8836/fresh5676 verify map{s['map_sha256']}.
BuiltData148e438f... exact.195protectedfiles and7unrelated edits exact; all owners closed.
42motionframes retained; only3/21/40 viewed. Three packaged600frame mono GPU views:
{timing}. No A/B, played, headset or final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-stones-2/archive/Windows**.
Package SHA{p['package_sha256']}; previous TreeBreeze02 archive retained.
Source/cook/archive/startup checks pass. {len(e['entries'])}raw entries and{len(e['viewed_images'])}viewed images retained.
Attempt1 failed before cook due to WindowsPowerShell5; attempt2 used hostPS7 successfully.
Scoped commit proof: gates/mcp/aaa40-beach-stones-checkpoint/checkpoint-head-verified.json.

**Next:** integrated beach/lagoon/wooded-rim comparison against the references. Close pebble
ground shading remains weak despite verified geometry contact(NI-V40-01), and beachgrass
looks thin(NI-V40-02). Inspect current destination-only materials/lighting and make one
bounded correction supported by actual views. Preserve accepted cliffs AND materials,
current trees/wind, Sediment03, rounded dry/submerged stones, water depth and navigation.
Arch reflection, close foliage cost and integrated user/played review remain open.
Do not repeat bulky trees, twig pruning, leaf-collapse/extraLOD pilots, wind setup,
dry-stone subdivision or rejected AAA35water controls. No structural seam fix claimed.

'''
path=R/'docs/goals/GAME-STATE.md';old=path.read_text();start=old.index('**Current AAA-40');end=old.index('**Delivered AAA-39',start);path.write_text(old[:start]+block+old[end:])
path=R/'docs/goals/NEW-ISLAND-PROMPT.md';old=path.read_text();start=old.index('Current delivered checkpoint:');end=old.index('```text',start)
path.write_text(old[:start]+'''Current delivered checkpoint: **AAA-40 BeachStones01**, over TreeBreeze02,
Sediment03, WeatheredStones01, TwigContinuity01, ShelfFairing01 and FoliageNormals01.
Read GAME-STATE and artifacts/islands/island_02/shore-contact-v002/AUTHORING.md.
All1855dry pebble placements remain; four prototypes have softer abraded outlines.
Only four mesh bindings change. Current trees/wind, cliffs AND materials, jetty,
water, collision and home exact. Source/map/fresh reopen/package verified.
Both launchers select new-island-beach-stones-2; all owners closed.

Next: integrated beach/lagoon/wooded-rim reference comparison. Investigate weak
pebble-ground shading and thin beachgrass with one bounded destination-only change.
Arch reflection, close foliage cost and integrated user/played review remain open.
Preserve accepted cliffs, current full trees/wind, Sediment03 and all route clearances.
Do not repeat bulky trees, twig pruning, rejected leaf-collapse/extraLOD controls,
wind setup, dry-stone subdivision or AAA35water controls. NI-AAA ACTIVE.

'''+old[end:])
(A/'README.md').write_text(text+'\n![Close beach stones](aaa40-candidate-contact-1-contact_close.png)\n\n![Packaged beach](packaged-beach_detail.png)\n\n![Packaged lagoon](packaged-bowl_waterline.png)\n')
print('Wrote authoritative checkpoint and audit')
