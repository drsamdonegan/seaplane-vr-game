# Aircraft exterior — 8 September 2026

**A modest saved surface improvement, verified after reopening Unreal. The aircraft and environment remain below the AAA target.** One of three visual cycles used.

Blender MCP prepared shared UVs and three 4K textures for the nine red exterior parts: hull, wing, nacelle, fin, rudder, stabiliser, elevator and both ailerons. The painted finish adds restrained panel seams, flush fasteners and roughness variation. Unreal MCP imported nine render meshes, compiled the opaque material and assigned the finish to the existing production aircraft instance.

Before:

![Previous uniform paint](before-boarding-close.png)

Saved and reopened:

![Saved panelled exterior](boarding-close.png)

The construction lines are clearer at boarding, wing and pier distance; changes are subtle in wider views. The basic nacelle, white struts/floats/propeller, windscreen and overall aircraft silhouette still look simplified. This pass does not establish AAA quality, stereo appearance or headset performance.

## What was verified

- All nine parts retain their original vertex positions, bounds and component pivots. Six parts have different triangulation from the old native meshes: exact old topology identity remains a recorded FAIL. Separate surface sampling at 28 points per changed triangle in both directions gives a maximum conservative sampled distance of 0.017339 cm. This is not a continuous surface bound. See [decisions](DECISIONS.md).
- Prepared source to native oriented topology, UVs and render normals pass the existing correspondence limits. The source contains 25,688 triangles in total; no triangles are added. Source FBX vertices, indices, UVs and normals match exactly. Serialized units match Blender's float32 representation of centimetres.
- Native textures are 4096×4096: sRGB BC7 colour, linear BC7 packed surface data and BC5 tangent normal with green inversion. The material compiles without errors. Its shader statistics are construction evidence, not a GPU timing result. Tangent-vector correspondence and moving stereo remain unverified.
- Only nine visual mesh/material assignments change in the complete 335-actor observation. Collision stays disabled with explicit component overrides; physical body, flight data, control pivots, cockpit, traversal and gangway observations remain unchanged. No Blueprint or C++ implementation changes, engine build or unchanged runtime test suite were needed.
- Fresh editor 45624 reproduces all saved scene and asset facts with zero dirty packages. There are 1,234 Content packages: 13 new assets and the changed map; all 1,220 previous non-map bytes are unchanged. Map SHA256: `e0087e166818f35cfa41911bf6d58fa717785edb45be3c584a7f9f6eb25f31b7`. Six unrelated tracked edits are preserved.

Six matched held-camera views and two final fresh views are retained. Each capture holds and warms the camera before the saved image. Camera and Game View are restored. Current packaging, actual Sense operation, full flight/return, native90Hz and the whole environment visual gate remain open.

## Corrections retained

Seven tiny nonzero hull faces initially received collapsed UVs. A reserved atlas strip repairs their texture coordinates without removing geometry or relaxing the UV-area guard. The original Blender source stays unchanged.

The first host unit check incorrectly expected an exactly represented 1.0 rather than Blender's float32 0.01 multiplied by 100. The verifier now checks that precise source value. Two early MCP connection attempts occurred before Unreal's server was ready; no operation reached the editor on those attempts.

The first original-topology identity comparison failed. Diagnostic comparison separates existing tessellation from prepared-source fidelity. An initial adjacency-only surface query gives loose bounds on different cap fans; the corrected measurement searches all target triangles when needed. These failures and the executed helper versions remain in the evidence archive.

Next: inspect the unpainted aircraft fittings, floats, propeller and windscreen for a coherent construction/material pass. Preserve this finish, physics and boarding contracts. Keep existing canopy/cliff caps parked; the larger forest, cliff-join and water/shore gaps remain in the [environment overview](../2026-09-07-environment-status.md). Do not repeat successful source/import/readback/fresh campaigns unchanged.

The hash-verified evidence archive contains 180 payloads / 103,563,604 bytes. It retains the source bundle, raw MCP receipts, executed helpers, failed controls, 14 native images and process exits. Both owned Unreal editors exited normally; Blender was stopped only after its saved source reopened cleanly. The final Unreal close finished just after the initial 20-second observation expired.
