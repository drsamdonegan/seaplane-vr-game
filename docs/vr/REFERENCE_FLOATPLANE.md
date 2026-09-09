# Weathered reference floatplane

The September 9 aircraft replaces the old high-wing flying-boat exterior with an original red, low-wing, twin-float aircraft based on the user's five supplied views. It has a nose-mounted wooden two-blade propeller, rounded wings and tail, cream float panels, a small windscreen, diagonal float struts and an open cockpit. The finish includes faded paint, chipped access edges, panel seams and rivets, repair patches, exhaust soot, worn wing walks and salt staining. It is an interpretation of the references, not a reproduction of a certified aircraft.

The working cockpit remains the existing physical cockpit: stick, throttle, dedicated rudder lever, switches and seat adjustment. Its local seat/eye/grip anchors and inner collision shell are preserved. This change does not restore any tutorial, hint panel or controller thumbstick flight input.

The subsequent straight-nose revision removes the rising forward centre line and aligns the cowling and propeller with the main body. Longer float supports preserve full propeller clearance without reducing its diameter. The original weathering atlas, wing/tail geometry and local cockpit anchors remain exact. See [straight-nose evidence](../audits/2026-09-09-straight-nose/README.md). Its 19 focused control/journey tests pass, and the revised production physics completes takeoff, climb, a 360-degree circuit and engine-off water landing at 162.76 s. The earlier validation timings below describe the previous nose revision.

## Source and integration

`scripts/game/reference_aircraft.json` defines the geometry and explicit fictional component mass estimates. The authoring, finishing, contact and native integration scripts beside it are the reproducible pipeline. Blender MCP owns mesh/material authoring and export; Unreal MCP owns imports, material compilation, DataAsset changes and map binding.

The source bundle is `artifacts/aircraft/reference-v1`. `ReferenceFloatplane-finished.blend` is the baked visual source; `ReferenceFloatplane-contact.blend` also contains the hidden convex contacts. The FBX parts and three 4096² Base/ORM/Normal textures import into `/Game/SeaplaneVR/Aircraft/Reference_V1`. One shared opaque material covers the airframe; the windscreen glass has a separate material. The new exterior has 39,695 triangles, 19 independently movable parts and no Nanite. The traversal/physics shape has 38 convex hulls, each bounded to 64 vertices.

All new vertices use the existing physics datum in centimetres. Imported parts use explicit persisted instance pivots; the old source's 15 cm correction does not apply. Existing cockpit meshes and controller mappings remain unchanged. Binding inspects the current loaded production map and alters only its aircraft. An older isolated map must never replace the current environment map.

The closed twin-float volumes provide buoyancy; keel strips provide water contact forces. Mass totals 1,400 kg and the inertia tensor comes from the documented component estimates. Engine design, aerodynamic coefficients, control response and continuous engine audio are retained. The floats' aft bottom rises behind their step, allowing the rear surface to clear the water during planing.

## Validation status

The corrected aircraft passes the full native Chaos flight test: target reached at45.69s, maximum altitude123.01m and speed53.05m/s, 360.004° circuit, then stable engine-off water landing at165.39s. Native asset/anchor checks and the berth overlap test pass. See `docs/audits/2026-09-09-reference-aircraft`. Main-map integration is saved and passes a fresh-process native audit:375 actors and1344 packages, with26 new aircraft packages and only the aircraft altered in the existing map. All19 focused tests also pass in the combined project. The final paint revision changes only baked texture/source material data; geometry and the passing flight DataAsset are unchanged. The Development archive also builds, cooks and passes its file-provenance check. A fresh packaged desktop process loads the production island, its independent aircraft and physical cockpit successfully, then exits normally on the startup marker. This is a startup smoke test, not a new packaged flight or headset test. Both local PSVR2 launcher profiles now select this archive; see `docs/audits/2026-09-09-reference-aircraft/playable-build.json`.

The first native revision passed 19 focused journey/cockpit/prompt tests but failed the full takeoff test. It is not a playable release. That test exposed a reversed underside step on the new floats; the source, contact geometry and buoyancy boundary are corrected together. The flight test continues to require takeoff, climb, a full airborne circuit and engine-off water landing, using normal production input commands and the actual Chaos physics body.

Automated tests and desktop captures do not constitute a new physical PSVR2 test or a measured stereo frame-rate acceptance.
