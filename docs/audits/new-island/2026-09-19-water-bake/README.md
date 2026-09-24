# WaterBake01 — AAA-18 retained water pass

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

The ZIP contains302raw native/control/package evidence files, including
original frames, full CSVs, executed helper snapshots, editor/build/runtime logs and receipts.
25native/package images were visually inspected. Most individual motion frames were
retained without visual inspection; the manifest records this distinction.

## Authored scope and delivery

One offline six-face1024HDR capture excludes the sea and uses current lighting. Its
BC6H texture drives a local, parallax-corrected environment term in the copied water
material. The temporary scene capture was removed; no per-frame capture, shared lighting
rebuild or global clip-plane change. Only GEN_Sea's water material binding changes.
All110old graph nodes' enumerated fields, six protected outputs and instance values
are exact. See `artifacts/islands/island_02/water-bake-v001/scope-proof.json` for reader limits.

Map `a447734bbef468992cacd903a331ac0ae4dc6e7b76113c03f7017e23102e2c2a`, saved23960, fresh21716. All584actors/1,162plants and
root/light/beach extra fields verified; accepted cliff/source geometry and BuiltData exact.
316prior protected files exact; map and two launcher paths are declared changes.
Seven unrelated edits preserved. See the versioned authoring directory for scripts,
rollback, asset hashes, native graph readback and package receipts.

Both launchers select `D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows`.
Full source/cook/archive verification passes after runtime review; package receipt
SHA `763d122fe844e36a51336efae2e5d43693ddf1b4187ffde2c695696006970285`. Previous CrownLOD archive remains intact.
Four native packaged camera pairs, four600-frame CSVs and normal startup contract pass.
Packaged GPU medians: water_detail 9.1776ms, arch_passage 9.3583ms, beach_to_water 10.6957ms, lagoon_overhead 9.9103ms.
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
