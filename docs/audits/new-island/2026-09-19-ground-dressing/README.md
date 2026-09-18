# Coastal grass and beach detail — 19 September 2026

Working art progress; the complete NI-AAA goal is still active.

The retained pass adds patchy coastal grass beneath the existing trees and along the
back beach, plus small limestone pebbles. Open sand and the central jetty approach
remain clear. All accepted cliffs, original trees, water/beach materials and original
scene actors are unchanged. Source and Unreal save/reopen checks passed.

Before:

![Original bare beach](before-sand.png)

Saved revision:

![Saved beach dressing](saved-sand.png)

![Saved understorey](saved-understorey.png)

Near-field grass and pebbles:

![Retained grass scale](scaled-grass.png)

[Actual moving beach view](saved-motion.webp). 44 captures, 43 encoded frames after
coalescing an identical hold frame, with exact decoded pixels and recorded durations.
Approximately 3 captures/second. This is an editor art review, not played flight or VR.

The initial grass was too small to read and the initial pebbles were too bright.
Final grass uses reviewed scales and a local foliage material; stones use the retained
subdued surface. Existing grass assets and home-island materials remain untouched.

Same-camera canopy A/B: median GPU 14.095ms before, 14.267ms with dressing (+0.172ms).
671/662 measured frames; draw calls 683/705. This limited desktop editor test does not
establish packaged or headset performance. See the two CSV files and source performance
report for full counters.

Still open: some abrupt soil/rock boundaries, shaded back-beach presentation, more
convincing close stone surfaces, weathered jetty/camp composition and a current playable
package. This pass is saved progress, not a claim that the references or AAA goal are met.

Source recipe: artifacts/islands/island_02/ground-dressing-v001/AUTHORING.md.
Evidence archive contains serial tool receipts, source sync, native world snapshots,
save-reopen explanation and protected-file checks. Existing public launchers still
point to lagoon-ripples1-1.
