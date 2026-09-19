# StoneDepth01 — submerged stone integration

Working revision under the active NI-AAA environment goal. This is layered over
FoliageNormals01, ReefClusters01, ShorePattern03 and CrestWaves; it does not replace them.

One copied 18-node material replaces the material in four reef HISM groups containing
599 submerged limestone fragments. Geometry, collision, placement, terrain, foliage,
water/reflection, cliffs, beach, jetty and home island remain exact in the native observer.
No source geometry, C++, Blueprints, textures or new external assets are involved.

The original stones used a constant green tint and relatively strong wet specular while
the seabed used depth attenuation. StoneDepth01 applies a warm limestone palette followed
by the surrounding seabed's `.38 * exp(-depth / float3(280,850,1250))` attenuation in cm.
The existing specular scalar is multiplied by `.12`. The existing WorldPosition output
feeds one added custom input. All other nodes, settings and output bindings remain exact.

`StoneDepth01-config.json` is the exact two-property patch. `prepare.py` duplicates,
compiles and explicitly saves the material through Unreal MCP; it never edits the original.
`native-pilot.py` is dispatched serially by
`ART_ROCK_PATCH_SHORE_INTEGRATION1_<MODE>` through NewIslandTools. Read current GAME-STATE
and process inventory before issuing any mode. Do not replay preparation or saving against
existing receipts. A fresh editor uses LOAD_SAVED, not INSPECT.

Author save PID25336 and fresh verify PID25060 succeeded. The map is
`4ef6a5f552699c44461997704b1f2cff1d43c14e11dc4649715c9043b7a8184e`.
Source remains DriftwoodCove_ReefClusters01.blend; tree source remains CrownLOD01.
`saved-manifest.json`, `scope-proof.json` and `material-proof.json` record native proof.
`JourneyBeforeShoreIntegration.umap.rollback` preserves the previous map bytes.

The review retained less chalky, more integrated stone tops in close/broad views and
samples3/20/39 of each 42-frame native camera sequence. The full candidate sequence is
exported losslessly in the audit; only those three samples were visually inspected.
The material still has angular outlines and does not resolve the narrow shelf line.
Water visibility and refraction-quality diagnostic controls did not establish its cause.
They were restored before saving (visible=true, refraction=2). Do not promote those
temporary controls into a production fix or repeat them unchanged.

Delivery helpers prepare three packaged camera views and 600-frame timings per view,
verify current source/cook/archive and startup, select both launchers, preserve unrelated
edits and retain evidence. The audit README is the final delivery record. Timing and
camera evidence are monoscopic; no played arrival, stereo budget or final AAA acceptance.

Next: inspect the shelf line against actual mesh triangles/material boundaries in a bounded
native diagnostic and compare the current terrain source. Use that evidence before any
geometry change; preserve the taxi strip, turn ellipse and accepted dry shore/cliffs.
Then investigate fine twig silhouettes/LOD continuity, not more tiny colour adjustments.
