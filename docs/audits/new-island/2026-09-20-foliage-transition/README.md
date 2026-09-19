# AAA-38 — foliage pilot review

**Diagnostic progress; current production trees retained. NI-AAA remains active.**
The first leaf reduction had invalid texture triangles. A corrected source passes
geometry checks, but adding intermediate models showed no sufficient visual or cost
benefit. Using the simplified leaves directly saved about0.20–0.25ms for the36-instance
test group but visibly sharpened leaf edges close up. These trials are unassigned.

![Original close leaves](aaa38-direct-baseline-close-1-pilot_close.png)
![Rejected simplified close leaves](aaa38-direct-pilot-close-1-pilot_close.png)

Five-level and four-level transition tests added9 draw calls, with paired GPU median
changes from+.046 to+.167ms. These are four finite600-frame-per-phase ABAB editor tests,
not package or headset performance. Exact metrics and settings restoration are retained
in the evidence archive. No automatic-transition visual improvement was established.

Three Blender source revisions were saved/reopened/exported. Native verification checks
every triangle/UV/normal; a fresh editor24756 rechecks all four unassigned meshes byte
for byte and loads the unchanged593-actor,1162-plant world. Map b13c0371..., original
source,18 tree derivatives,157 protected files,7 unrelated edits and launchers remain exact.
Current playable archive remains **new-island-sediment-mosaic-1**; no new package was
built for rejected previews. Accepted cliffs, beach, water, jetty and home are preserved.

![Restored current lagoon](aaa38-restored-bowl-1-bowl_waterline.png)

Twenty-one stills and3of41 baseline-motion frames were actually inspected. The whole
motion sequence is not certified. The manifest identifies the24 inspected images;
all other raw frames, failed attempts, source/native receipts and timing CSVs are retained.

Read [the authoring record](../../../../artifacts/islands/island_02/foliage-transition-v001/AUTHORING.md)
for algorithms, rejected variants, corrected claims and reproduction details.
Next: inspect current destination-tree materials and root data for a small, root-anchored
branch-and-leaf wind prototype. No wind has been authored yet. Current leaf detail stays.
