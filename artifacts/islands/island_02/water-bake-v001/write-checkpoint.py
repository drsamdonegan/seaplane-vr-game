"""Publish only completed native/runtime receipts into the durable goal handoff."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-water-bake';run=R/'gates/journey-package/runtime-water-bake-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');metrics=read(run/'metrics.json');evidence=read(A/'evidence-manifest.json');preservation=read(A/'preservation.json');motion=read(A/'motion.json');assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(run/'startup-contract.json')['result']=='PASS'
times={x['view']['name']:x['statistics']['GPUTime']['median'] for x in metrics['views']};timing=', '.join(f'{k} {v:.4f}ms' for k,v in times.items());viewed=sum(x['actual_viewed'] for x in evidence['images'])
block=f'''**Current AAA-18 / WaterBake01, from verified39d21ab1.**
NI-AAA ACTIVE; PROGRESS, local water reflection retained and playable archive delivered.
[Native and packaged water review](../audits/new-island/2026-09-19-water-bake/README.md).
One offline HDR cubemap (six1024px faces) of the current destination, with sea hidden, supplies
warm cliff/foliage reflections through a water-only local mask and approximate parallax.
No per-frame capture or global clip-plane override; capture actor removed before save.
110 old water nodes' enumerated fields and six outputs exact; only specular/emissive
wrapped by5new nodes. Scalar/vector/texture values, depth/refraction/normals/foam remain.
One GEN_Sea material binding changed;584actors/1,162plants and all root/light/beach extras
verified. Accepted cliffs and ShoreFinish/CrownLOD sources exact. BuiltData148e438f... exact.
Map{saved['map_sha256']}, save23960/fresh21716 verified.
Read water-bake-v001/AUTHORING.md, scope-proof.json and saved-manifest.json.
New WaterBake_V1Trial/M_WaterBake01, MI_WaterBake01 and T_LagoonReflection01 are current;
RT_LagoonBake01 is an unassigned authoring target. Previous map rollback retained.
Native paired600-frame GPU changes-.08095/+.03320ms,885draws throughout: no meaningful
added cost measured at that camera. This is editor mono evidence, not90Hz/stereo proof.
Settled home cliff/beach/aircraft static regions differ about.11–.12RGB levels; visually
consistent. Initial camera-jump detail differs and is not a valid isolated comparison.
Motion retains45baseline/41candidate native frames, about3fps; only6named samples
visually inspected, no obvious parallax jump in those samples. Not full-rate flicker proof.
Both launchers now select **D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows**.
Package SHA{package['package_sha256']}; full source/cook/archive reverified.
Four packaged camera pairs/600-frame CSVs and normal explorer/plane/lowered-ramp startup
pass. GPU medians: {timing}. Mono1600x900 D3D11/SM5 RTX3070 only.
{preservation['files_exact']}protected files exact;3declared changes are map+2archive selectors.
Seven unrelated edits byte-exact; prior CrownLOD archive retained. All owners and8000/9876
listeners closed. {len(evidence['entries'])}raw evidence entries and{viewed}viewed native/package images
retained with hashes; sampled motion exports preserve all original RGB pixels/timings.
Limitations: static environment reflection misses moving actors; approximate parallax;
smooth distant arch strip partly persists. Re-bake after substantial tree/light changes.
No C++/Blueprint/control/collision changes; no new played flight/taxi/headset/final acceptance.

'''
next_action='''**Exact next action:** WP-03 foliage card lighting/noise on the retained WaterBake01
scene. Inspect current near leaves and far bough materials/normals at matched close,
overhead and moving views before one scoped candidate. Compare warm sunlit and shaded
canopy readability to the references; preserve approved near geometry, all1,162 roots/
placements, .6665 mip coverage,21groups and CrownLOD01's resolved31-tree LOD/cost fix.
No oversized root bounds, whole-canopy reconstruction, tree removal or global quality cut.
Preserve accepted cliffs, ShoreFinish sand, depth atlas, contacts and routes. Re-bake a
new version of the local water cube if the retained foliage/light appearance changes.
INT-03 close barrel facets and natural beach/shore detail follow. Then demonstrate
ordinary flight, offshore landing, arch taxi and jetty arrival in the current package.
Do not repeat the foreground-failed v35 observer unchanged offscreen. NI-AAA and final
user/stereo acceptance remain open. Do not rerun resolved beach/normal/shelf/alpha studies.
WaterBake01 is implemented/saved/reopened/packaged; do not start its construction again.
AAA-17 live planar remains rejected for+4.46–5.01ms; AAA-16 no-parallax/shared recapture
and AAA-13 broad-normal trials remain rejected. Distant smooth arch strip is still open;
return only with a new specific hypothesis. Hold home cameras until detail settles.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 p=R/'docs/goals'/name;text=p.read_text()
 if '**Current AAA-18 /' in text:continue
 marker='**Current AAA-17 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-17 /',1);start=text.index('**Previous AAA-17 /');text=text[:start]+(block if name=='GAME-STATE.md' else block.replace('../audits/','docs/audits/'))+text[start:];a=text.index('**Exact next action:**') if name=='GAME-STATE.md' else text.index('Next: implement a water-only baked local reflection');b=text.index(end,a);text=text[:a]+next_action+text[b:];p.write_text(text)
readme=f'''# WaterBake01 — AAA-18 retained water pass

The lagoon now reflects its warm limestone walls and wooded rim with more detail.
Native close, beach, overhead and arch views improve; settled home views are consistent.
This is progress on NI-D09. The whole AAA goal remains active and unaccepted.

![Current packaged lagoon](packaged-water_detail.png)

## Evidence

- [Original water](baseline-water-water_detail.png) and [retained water](candidate-water-water_detail.png): same editor camera/settings, different wave time.
- [Original arch approach](arch-baseline-arch_passage.png) and [retained arch approach](arch-candidate-arch_passage.png).
- [Packaged beach](packaged-beach_to_water.png), [overhead](packaged-lagoon_overhead.png), [arch](packaged-arch_passage.png).
- [Baseline camera motion](water-baseline-motion.webp) and [candidate camera motion](water-candidate-motion.webp):45/41actual native frames, preserved pixels and sample intervals. Only6named samples inspected; no full-rate motion/flicker claim.
- [Preservation](preservation.json), [evidence manifest](evidence-manifest.json), [motion export verification](motion.json).

The ZIP contains{len(evidence['entries'])}raw native/control/package evidence files, including
original frames, full CSVs, executed helper snapshots, editor/build/runtime logs and receipts.
{viewed}native/package images were visually inspected. Most individual motion frames were
retained without visual inspection; the manifest records this distinction.

## Authored scope and delivery

One offline six-face1024HDR capture excludes the sea and uses current lighting. Its
BC6H texture drives a local, parallax-corrected environment term in the copied water
material. The temporary scene capture was removed; no per-frame capture, shared lighting
rebuild or global clip-plane change. Only GEN_Sea's water material binding changes.
All110old graph nodes' enumerated fields, six protected outputs and instance values
are exact. See `artifacts/islands/island_02/water-bake-v001/scope-proof.json` for reader limits.

Map `{saved['map_sha256']}`, saved23960, fresh21716. All584actors/1,162plants and
root/light/beach extra fields verified; accepted cliff/source geometry and BuiltData exact.
{preservation['files_exact']}prior protected files exact; map and two launcher paths are declared changes.
Seven unrelated edits preserved. See the versioned authoring directory for scripts,
rollback, asset hashes, native graph readback and package receipts.

Both launchers select `D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows`.
Full source/cook/archive verification passes after runtime review; package receipt
SHA `{package['package_sha256']}`. Previous CrownLOD archive remains intact.
Four native packaged camera pairs, four600-frame CSVs and normal startup contract pass.
Packaged GPU medians: {timing}.
These are1600x900 monoscopic D3D11/SM5 RTX3070 diagnostics, not a played arrival or VR90Hz pass.

## Comparison and remaining defects

The600-frame editor ABAB GPU medians are12.98280/12.90185/12.90690/12.94010ms;
paired changes-.08095/+.03320ms,885median draws throughout. No meaningful cost change
measured at that view. Native material compile returned no errors; the pre-existing
CustomDepthWorldUnits debug shader fallback in editor logs is unrelated. Cook produced
the new water shader for SM5/SM6; no new water compilation failure reported.

Held home cliff/beach/aircraft regions differ by about.11–.12levels on a0–255RGB scale,
visually consistent. Initial camera-jump frames have different loaded texture detail;
they cannot establish a home regression. Animated water is not pixel-equivalence tested.

Static reflections cannot follow moving aircraft/people or changed lighting. Ellipsoid
parallax is approximate and the smooth distant arch strip partly persists. References
remain the quality target. Foliage card lighting/noise and natural beach/jetty close detail
still need work. Re-bake the cube after significant retained foliage/light changes.
No final user, played flight/taxi, headset,90Hz or whole-goal acceptance is claimed.
'''
(A/'README.md').write_text(readme);print(json.dumps(dict(updated=True,package=package['archive'],timings=times,viewed=viewed)))
