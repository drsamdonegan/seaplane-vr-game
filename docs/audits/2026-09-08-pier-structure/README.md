# Pier structure — 8 September 2026

**Saved visual improvement, verified after reopening Unreal. The environment remains below the AAA target.** This is cycle two of the existing three-cycle EF6 pier allowance.

Blender MCP authored eight substantial timber posts around the existing supports, four cross-beams, segmented longitudinal beams, knee braces and metal fasteners. Unreal MCP imported one render mesh with three LODs (2,672 / 1,456 / 624 triangles), reused the existing licensed wood/metal materials, and placed one actor beneath the fixed pier neck.

Before:

![Previous pier supports](before-shore-side.png)

Saved and reopened:

![Saved timber pier structure](shore-side.png)

The braces and connected beams improve the pier's construction in shore and water views and remain readable at distance. The deck still looks very straight and uniform; this pass does not finish the pier or surrounding scene. Six matched held-camera views were reviewed, followed by two fresh-editor views. These monoscopic static samples do not prove moving LOD smoothness, stereo quality or PSVR2 performance.

## Preservation and verification

- The added render geometry stays within the fixed deck's horizontal footprint and below 114 cm, at least 6 cm beneath its 120 cm walking plane. Original deck surfaces, physical/query components, aircraft and all moving gangway bindings remain unchanged. This is preservation evidence, not a new boarding or flight test. The wider timber cladding is visual; original support collision remains unchanged.
- All three native LODs match source positions and UVs exactly. Oriented topology/material roles match; render normal component error is at most 0.003935, within the established 0.02 limit. Vertex colours match serialized FBX sRGB values with at most 0.003916 error from native 8-bit storage. This does not claim equality with Blender's original linear colour floats. Native tangents and stereo appearance remain unverified.
- Fresh editor41264 verifies the entire saved world:335actors, including all334previous actor observations, and zero dirty packages. Every saved package hash matches the corrected save. Camera and Game View are restored; all three owned Unreal editors exit normally. The clean saved Blender background process was stopped after exact process/source inspection because the addon has no supported quit API.
- Content has1,221packages: one new understructure mesh and the changed map; all1,219previous non-map bytes remain unchanged. Six unrelated tracked edits are preserved. Final map SHA256:`65755ca518497f7a0beef9c929f9c0b0e0027d1e7895b7f539c362992c05932e`. Mesh SHA256:`1153b510adbe7fd20219677518d26efe352d3e59aa3fbce9f71e8ec94f1967ce`.

## Corrections retained

The first FBX export recalculated normals after scaling world-space coordinates to centimetres; its largest component error was0.007010 against the required1e-6 source-export tolerance. Explicit custom corner normals on temporary export copies produce exact normals, while preserving source geometry, UVs, colours and the saved blend. All three first exports and their numeric diagnostic are retained.

The first native preflight requested an unavailable MeshDescription colour getter and stopped before mutation. Public Geometry Script transient copies supplied source/render vertex colours instead. No C++ changes or new engine build were needed.

The first fresh-editor audit caught the new component reloading `QUERY_AND_PHYSICS` despite the earlier `set_collision_enabled(NO_COLLISION)`. Its `use_default_collision` flag was still true. The installed `UStaticMeshComponent::SetCollisionProfileName` explicitly disables that inheritance. The repair sets Unreal's existing `NoCollision` profile. Its first two verification attempts stopped because the comparison still expected the old `Custom` name and empty response overrides. The final comparison accounts explicitly for the installed profile's two ignore responses and preserves every other observed field; the same inspected correction then saves. Fresh41264 verifies `NoCollision`, default inheritance disabled, complete scene observations and all saved bytes. This persistence repair adds no visual cycle.

No unchanged runtime test/build suite was repeated for this asset-only change. Current integrated packaging, actual Sense interaction, full flight/return and native90Hz remain open.

Source: `artifacts/environment/pier-structure-v1/PierStructure.blend`. Texture provenance remains [Poly Haven Wood Planks Grey](https://polyhaven.com/a/wood_planks_grey), already retained in `artifacts/materials/polyhaven-wood-planks-grey-4k-v1`. [Native correspondence](native-correspondence.json), [preservation](preservation.json) and [inventory](index.json) retain the exact facts. The hash-verified archive contains166payloads /93,134,593bytes, including source, failed controls, executed helper snapshots,14native images, corrected saves and process exits. Two earlier helper snapshots were reconstructed from retained versions and matched their native execution hashes exactly.

Next: inspect the visible S21 aircraft exterior and its Blender source, preserving physics, anchors, control pivots and boarding clearance. Keep this saved pier checkpoint and all parked canopy/cliff caps. Do not repeat successful source/import/readback/persistence campaigns unchanged.
