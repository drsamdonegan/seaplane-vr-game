# CrestWaves — lagoon water review

2026-09-19 · NI-AAA working revision · accepted cliffs preserved.

Six crossing wave packets give the lagoon more curved ripple crests, replacing long
straight reflection strokes in the reviewed views. Only the local water-normal formula
changes. Trees, sand, submerged stones, jetty, lighting, physical water and controls retain
the previous ReefShelf01 state. The distant smooth reflection beneath the arch remains.
This is progress toward the reference environment, not final AAA approval.

## Native comparison

Original:

![Original lagoon](aaa27-filter-original-bowl-2-bowl_waterline.png)

Retained working revision:

![Crossing ripple crests](aaa27-filter-crestwaves-bowl-1-bowl_waterline.png)

![Native moving camera](water-motion.webp)

The animation preserves42 native frames and13.239seconds at actual capture intervals.
Samples3/21/40 were inspected alongside the equivalent baseline samples. Sparse editor
camera evidence does not establish full-rate flicker, flight/taxi or headset performance.

## Scope and rejected trials

Save17712 and fresh editor3400 verify593 observed actors, all placements and the one
declared water binding. The normalized material graph differs only in Custom14's local
wave block; texture-object pointers, normal-space transform and instance parameters are
checked separately. BuiltData, Reflection08, master ReefShelf01 and CrownLOD source remain.

Reflection filtering, atlas-depth rewiring and reduced emission did not provide a clear
visual improvement. They remain unassigned. NoManual disables the manual cube contribution
but retains lit fallback specular; it is not proof that the remaining rectangle is solely
an optical-depth issue. Read water-filter-v001/AUTHORING.md and visual-review.json.

The first home baseline had incomplete texture residency and is excluded. Settled home
views agree in aircraft/tree appearance; animated water phases differ.

Native fixed-camera ABAB,600frames each: GPU medians11.7404,11.6843,11.68005,11.70995ms.
Paired changes-.05610/+.02990ms show no consistent large total increase in this view.
Last-phase named subpass counters include zeros and are not usable as zero-cost evidence.
These are monoscopic editor timings, not90Hz stereo acceptance.

## Delivery

Both launchers now select `D:/SeaplaneVR-Builds/new-island-crest-waves-2/archive/Windows`.
Saved assets, fresh reopen, full source/cook/archive checks, normal packaged startup and
launcher dry runs pass. The prior ReefShelf01 archive remains available.

![Packaged lagoon](packaged-bowl_waterline.png)

![Packaged clear shallows](packaged-reef_close.png)

Packaged600-frame GPU medians: lagoon8.71065ms, arch9.17350ms, shelf5.53885ms.
1600×900 D3D11/SM5 RTX3070 mono; these are not comparative or headset timings.
All66 protected file hashes and7 unrelated edits remain exact. No GPU owners remain.
The first package attempt stopped before launch during editor exit; attempt2 passed.

## Remaining work

Canopy leaf-card lighting and edge noise, the distant arch reflection band, and integrated
close beach/jetty/camp review remain open. Final played arrival and headset evidence are
not supplied by these captures. Preserve the accepted compact island, arch, cliffs and
flight/taxi clearances during further art work.
